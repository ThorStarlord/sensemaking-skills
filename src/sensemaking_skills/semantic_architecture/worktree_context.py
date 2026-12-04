"""Read-only local worktree metadata beside a committed semantic snapshot.

The checked-out source overlay is never part of the indexed knowledge result.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path


class GitReadError(ValueError):
    """A guarded Git read failed. str(error) is the existing caller-visible text, unchanged.

    `detail` carries Git's own stderr (or the OS error), so a caller that already reported it can
    keep its own wording without losing the reason.
    """

    def __init__(
        self, message: str, detail: str = "", *, returncode: int | None = None,
    ) -> None:
        super().__init__(message)
        self.detail = detail
        self.returncode = returncode


def _git(
    root: Path, *args: str, disable_filters: tuple[str, ...] = (),
    no_match_ok: bool = False, timeout: float = 30,
) -> bytes:
    overrides = [part for name in disable_filters for part in ("-c", f"{name}=")]
    try:
        result = subprocess.run(
            # core.hooksPath: a diff against the worktree writes the index, which runs the
            # repository's post-index-change hook even with GIT_OPTIONAL_LOCKS=0.
            ["git", "-c", "core.fsmonitor=false", "-c", f"core.hooksPath={os.devnull}",
             *overrides, "-C", str(root), *args],
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"},
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
        )
        if result.returncode and not (no_match_ok and result.returncode == 1):
            detail = result.stderr.decode("utf-8", "replace").strip()
            raise GitReadError(
                "cannot inspect local Git repository worktree", detail=detail,
                returncode=result.returncode,
            )
        return result.stdout
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise GitReadError("cannot inspect local Git repository worktree", detail=str(exc)) from exc


def _configured_external_filters(root: Path) -> tuple[str, ...]:
    """Find custom filter commands so read operations can disable each one."""
    names = _git(
        root, "config", "--null", "--name-only", "--get-regexp",
        r"^filter\..*\.(clean|smudge|process)$", no_match_ok=True,
    )
    keys = tuple(sorted(set(
        item.decode("utf-8", "surrogateescape")
        for item in names.split(b"\x00") if item
    )))
    # `-c name=` is split at its first '=', so a name containing '=' or a line break would
    # disable the wrong key. Refuse such configuration instead of inspecting it unguarded.
    if any("=" in key or "\n" in key or "\r" in key for key in keys):
        raise ValueError("repository configuration names a Git filter containing '=' or a line break; "
                         "the guard cannot disable it safely")
    if len(keys) > 128:
        raise ValueError("too many configured Git external filters for safe inspection")
    return keys


def guarded_git_text(root: Path, *args: str, disable_filters: bool = True,
                     encoding: str = "utf-8", errors: str = "surrogateescape",
                     timeout: float = 30) -> str:
    """Return Git output with fsmonitor, configured external filters and repository hooks disabled.

    Read-only in intent, with one exception: a diff against the worktree may still refresh the
    index file. That is not suppressed, and no hook runs as a result.

    Use for any command that reads the index or the worktree (status, ls-files, diff against
    the worktree, rev-parse of a checkout). Git may run core.fsmonitor, or clean, smudge and
    process filters named by the repository's own configuration, while it reads those. Diff-like
    callers must still pass --no-textconv and --no-ext-diff.

    Known behaviour, not a bypass: for a file whose stored form comes from a transforming filter
    (git-lfs pattern), the raw comparison reports it modified. A driver marked required makes
    status fail, and Git's reason is included in the error. Callers fail closed on both.
    """
    # disable_filters=False keeps the repository's configured clean and smudge filters running, as
    # those callers did before. It still disables fsmonitor and repository hooks, which change no output.
    disabled = _configured_external_filters(root) if disable_filters else ()
    return _git(root, *args, disable_filters=disabled, timeout=timeout).decode(encoding, errors)


def _status_changes(
    top: Path, disabled: tuple[str, ...], *, untracked: str = "normal",
    path_filter: tuple[str, ...] | None = None,
) -> tuple[frozenset[str], frozenset[str], frozenset[str], frozenset[str]]:
    """Return (tracked, staged, unstaged, untracked) names from one guarded status read.

    `untracked` selects Git's untracked mode. `normal` collapses a wholly
    untracked directory into one entry and matches the dirtiness Git itself
    reports; `all` expands every untracked file. Porcelain -z appends the
    original path for a rename or copy, so that field is skipped. An optional
    `path_filter` restricts the read to literal repository paths.
    """
    if untracked not in ("normal", "all"):
        raise ValueError("untracked must be 'normal' or 'all'")
    args = ["status", "--porcelain=v1", "--ignore-submodules=all",
            f"--untracked-files={untracked}", "-z"]
    if path_filter:
        args = ["--literal-pathspecs", *args, "--", *path_filter]
    status = _git(top, *args, disable_filters=disabled)
    tracked: set[str] = set()
    staged: set[str] = set()
    unstaged: set[str] = set()
    untracked_paths: set[str] = set()
    fields = status.split(b"\x00")
    index = 0
    while index < len(fields):
        entry = fields[index]
        index += 1
        if not entry:
            continue
        if len(entry) < 4:
            # A short entry is unexpected; count it as a tracked change rather
            # than claim the worktree is clean.
            tracked.add(entry.decode("utf-8", "surrogateescape"))
            continue
        path = entry[3:].decode("utf-8", "surrogateescape")
        x_status, y_status = entry[0:1], entry[1:2]
        if x_status == b"?" and y_status == b"?":
            untracked_paths.add(path)
            continue
        tracked.add(path)
        if x_status not in (b" ", b"?"):
            staged.add(path)
        if y_status not in (b" ", b"?"):
            unstaged.add(path)
        if x_status in (b"R", b"C") or y_status in (b"R", b"C"):
            index += 1
    return frozenset(tracked), frozenset(staged), frozenset(unstaged), frozenset(untracked_paths)


def hidden_index_flag_paths(top: Path) -> frozenset[str]:
    """Tracked paths whose index entry hides working-tree changes from status and diff.

    An `assume-unchanged` entry (`ls-files -v` tag `h`) and a `skip-worktree`
    entry (tag `S`) are not compared with the working tree by `git status` or
    `git diff`, so a clean-state predicate cannot see their bytes. Sparse-checkout
    exclusions are skip-worktree entries too, and are reported the same way: the
    active tree is then not the committed tree. Reads the index only; no worktree
    bytes, filters or hooks are involved. The pathspec `:/` makes the result cover
    the whole repository even when `top` is a subdirectory.
    """
    raw = _git(top, "ls-files", "-v", "-z", "--full-name", "--", ":/")
    hidden: set[str] = set()
    for entry in raw.split(b"\x00"):
        if len(entry) < 3:
            continue
        tag = entry[:1].decode("ascii", "replace")
        if tag == "S" or tag.islower():
            hidden.add(entry[2:].decode("utf-8", "surrogateescape"))
    return frozenset(hidden)


def inspect_worktree_context(
    repo_root: Path, indexed_ref: str, *, known_top: Path | None = None,
) -> dict[str, object]:
    """Inspect HEAD and dirtiness without indexing or running source filters.

    Untracked paths are counted in Git's normal mode: a wholly untracked
    directory is one entry, not one entry per file inside it. Expanding every
    untracked file can cost tens of seconds on a checkout with a large
    unignored artifact directory, and the exact file count is not
    decision-relevant here. Callers that need individual untracked file names
    use the separate path listing API.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", indexed_ref):
        raise ValueError("indexed_ref must be an exact 40-character Git SHA")
    root = Path(repo_root).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("target must be a Git repository directory")
    if known_top is not None:
        # The caller already resolved the checkout top (workspace_checkout_root), so skip one process.
        top = Path(known_top).resolve()
    else:
        top = Path(_git(root, "rev-parse", "--show-toplevel").decode("utf-8").strip()).resolve()
    disabled = _configured_external_filters(top)
    head = _git(top, "rev-parse", "HEAD", disable_filters=disabled).decode("ascii").strip()
    tracked, _, _, untracked = _status_changes(top, disabled)
    # Hidden index entries are unverified, not clean: Git status cannot show their edits.
    hidden = hidden_index_flag_paths(top)
    dirty = bool(tracked or untracked or hidden)
    return {
        "current_head": head,
        "indexed_ref": indexed_ref,
        "head_matches_indexed_ref": head == indexed_ref,
        "worktree_clean": not dirty,
        "modified_tracked_count": len(tracked),
        "untracked_count": len(untracked),
        "hidden_index_flag_count": len(hidden),
        "untracked_count_scope": "normal_mode_entries",
        "uncommitted_changes_not_indexed": dirty,
        "source_alignment_not_semantic_truth": True,
        "external_filter_commands_disabled_count": len(disabled),
        "submodule_worktrees_not_assessed": True,
    }


def changed_paths_since_indexed_ref(
    repo_root: Path, indexed_ref: str, *, untracked_expansion: str = "file_paths",
    path_filter: tuple[str, ...] | None = None,
) -> dict[str, object]:
    """List paths whose working-tree state differs from the indexed commit.

    Covers commits made after indexing plus staged/unstaged/untracked edits.
    Return path names only: `paths` is the union, and `staged`, `unstaged` and
    `untracked` report the Git change classes so a caller can prioritize
    review context. Classes are not exclusive. Git diff may inspect
    working-tree bytes internally; those bytes are not stored in the semantic
    index or treated as indexed evidence.

    `untracked_expansion="file_paths"` (default) returns every untracked file
    name. `"entry_paths"` uses Git's normal untracked view instead: a wholly
    untracked directory is one entry ending in "/", which avoids walking every
    file inside it. `untracked_directory_entries` lists those entries so a
    caller can still match a specific path under one exactly. Ignored-only
    directories are not entries in either mode. In both modes the tracked
    diffs compare the worktree and index to `indexed_ref`, so commits made
    after a historical indexed revision remain included.

    `path_filter` restricts every read to the supplied literal repository
    paths. Callers validate them; it is used by explicit-scope review so an
    unrelated untracked tree is never walked.
    """
    if untracked_expansion not in ("file_paths", "entry_paths"):
        raise ValueError("untracked_expansion must be 'file_paths' or 'entry_paths'")
    if path_filter is not None and not path_filter:
        raise ValueError("path_filter must be non-empty when supplied")
    if not re.fullmatch(r"[0-9a-f]{40}", indexed_ref):
        raise ValueError("indexed_ref must be an exact 40-character Git SHA")
    root = Path(repo_root).expanduser().resolve()
    if not root.is_dir():
        raise ValueError("target must be a Git repository directory")
    top = Path(_git(root, "rev-parse", "--show-toplevel").decode("utf-8").strip()).resolve()
    disabled = _configured_external_filters(top)
    try:
        _git(top, "cat-file", "-e", f"{indexed_ref}^{{commit}}", disable_filters=disabled)
    except ValueError as exc:
        raise ValueError("indexed revision is not available in the local Git repository; NOT ASSESSED") from exc
    literal = ["--literal-pathspecs"] if path_filter else []

    def _diff(*revision_args: str) -> list[bytes]:
        args = [*literal, "diff", *revision_args, "--no-ext-diff", "--no-textconv",
                "--no-renames", "--ignore-submodules=all", "--name-only", "-z"]
        if path_filter:
            args += ["--", *path_filter]
        return _git(top, *args, disable_filters=disabled).split(b"\x00")

    tracked = _diff(indexed_ref)
    # A staged index entry can differ from the cited revision even when the
    # working file has been restored to identical bytes. Query both trees.
    staged = _diff("--cached", indexed_ref)
    # Worktree vs index, so a partially staged file stays distinguishable from
    # a file whose only change is already in the index.
    unstaged = _diff()

    def _names(raw: list[bytes]) -> frozenset[str]:
        return frozenset(item.decode("utf-8", "surrogateescape") for item in raw if item)

    tracked_paths = _names(tracked)
    staged_paths = _names(staged)
    unstaged_paths = _names(unstaged)
    if untracked_expansion == "entry_paths":
        # Only untracked discovery changes. Tracked diffs stay relative to the
        # cited revision, so a historical index still sees later commits.
        _, _, _, untracked_paths = _status_changes(
            top, disabled, untracked="normal", path_filter=path_filter)
        directory_entries = frozenset(path for path in untracked_paths if path.endswith("/"))
    else:
        untracked_args = [*literal, "ls-files", "--others", "--exclude-standard", "-z"]
        if path_filter:
            untracked_args += ["--", *path_filter]
        untracked = _git(top, *untracked_args, disable_filters=disabled).split(b"\x00")
        untracked_paths = _names(untracked)
        directory_entries = frozenset()
    # Hidden entries may differ from the cited revision without any status or diff
    # signal. Report them as unverified changes (conservative), not as clean.
    hidden = hidden_index_flag_paths(top)
    if path_filter is not None:
        wanted = set(path_filter)
        hidden = frozenset(path for path in hidden if path in wanted)
    paths = tracked_paths | staged_paths | untracked_paths | hidden
    return {
        "paths": paths,
        "unverified_hidden_index_paths": hidden,
        # Change classes for callers that must decide which paths deserve
        # review context first. A partially staged file appears in both
        # "staged" and "unstaged"; membership is not exclusive.
        "staged": staged_paths,
        "unstaged": unstaged_paths,
        "untracked": untracked_paths,
        "untracked_expansion": untracked_expansion,
        "untracked_directory_entries": directory_entries,
        "external_filter_commands_disabled_count": len(disabled),
    }
