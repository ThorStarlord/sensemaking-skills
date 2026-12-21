"""Shared exact-commit source access and local evidence-path normalization.

This boundary provides materialization, Git source identity and contained
tracked-file access. Semantic snapshot construction, claims and retrieval
belong to the consumers. The existing checkout and source-safety contracts
are preserved; a temporary worktree is not a security sandbox.
"""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
import warnings
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from urllib.parse import urlsplit

from .committed_source import (
    CommittedConfigurationUnsupported, CommittedSourceUnsupported, CommittedSourceView,
    _conversion_config, check_conditional_includes,
)

from .worktree_context import (
    GitReadError, _configured_external_filters, guarded_git_text, hidden_index_flag_paths, inspect_worktree_context,
)


def _git(root: Path, *args: str, timeout: int = 30) -> str:
    try:
        proc = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", *args], cwd=root, text=True, capture_output=True,
            timeout=timeout, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"Git snapshot inspection unavailable: {exc}") from exc
    if proc.returncode:
        raise ValueError(f"Git snapshot inspection failed: {proc.stderr.strip()}")
    return proc.stdout.strip()


# Workspace callers rely on return codes and their own diagnostic wording.
# Keep this adapter distinct from the exact-snapshot and guarded-worktree Git
# contracts; moving it does not change their behavior or source authority.
_WORKSPACE_GIT_TIMEOUT = 60
_WORKSPACE_SHA = re.compile(r"[0-9a-f]{40}")


def require_unredirected_git_environment(operation: str) -> None:
    """Refuse inherited path routing for an explicitly selected checkout/index."""
    overrides = (
        "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_COMMON_DIR",
        "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES",
        "GIT_NAMESPACE", "GIT_SHALLOW_FILE",
    )
    present = [name for name in overrides if name in os.environ]
    if present:
        raise ValueError(f"{operation} require unset Git path overrides: " + ", ".join(present))


def workspace_git(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    """Read Git with the existing workspace return-code and diagnostic contract."""
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"}
    try:
        return subprocess.run(
            ["git", "-c", "core.fsmonitor=false", *args], cwd=str(cwd), env=env,
            stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=_WORKSPACE_GIT_TIMEOUT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("Git is unavailable or did not respond in time") from exc


def workspace_git_text(cwd: Path, *args: str, message: str) -> str:
    proc = workspace_git(cwd, *args)
    if proc.returncode:
        raise ValueError(message)
    return proc.stdout.strip()


def workspace_checkout_root(repo: Path) -> Path:
    top = workspace_git_text(repo, "rev-parse", "--show-toplevel",
                    message=f"not inside a Git working tree: {repo}")
    return Path(top).resolve()


def validate_workspace_ref(ref: str) -> None:
    if not ref or ref.startswith("-") or any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in ref):
        raise ValueError("--ref must be a non-empty revision without a leading '-', whitespace or control characters")


def resolve_workspace_commit(root: Path, ref: str, *, literal_objects: bool = False) -> str:
    options = ("--no-replace-objects",) if literal_objects else ()
    proc = workspace_git(root, *options, "rev-parse", "--verify", "--quiet", "--end-of-options", f"{ref}^{{commit}}")
    sha = proc.stdout.strip()
    if proc.returncode or not _WORKSPACE_SHA.fullmatch(sha):
        raise ValueError(f"--ref {ascii(ref)} does not resolve to a commit in this repository")
    return sha


def unique_workspace_merge_base(root: Path, base_tip_sha: str, sha: str) -> str:
    """Return a unique common ancestor or reject ambiguous/incomplete PR history."""
    merge = workspace_git(root, "merge-base", "--all", base_tip_sha, sha)
    ancestors = [line for line in merge.stdout.splitlines() if line]
    if merge.returncode or len(ancestors) != 1 or not _WORKSPACE_SHA.fullmatch(ancestors[0]):
        raise ValueError(
            "cannot establish a unique PR merge base for the supplied commits; "
            "fetch sufficient Git history or use an explicit --base-ref "
            "without --pr-merge-base"
        )
    return ancestors[0]


_DRIVE = re.compile(r"[A-Za-z]:(?:[\\/]|$)")


def _remote_path(url: str) -> str:
    if _DRIVE.match(url):
        return url
    if "://" in url:
        return urlsplit(url).path
    head, sep, rest = url.partition(":")
    if sep and "/" not in head and "\\" not in head:
        return rest
    return url


def _origin_label(root: Path) -> str | None:
    proc = workspace_git(root, "config", "--get", "remote.origin.url")
    if proc.returncode == 1:
        return None
    if proc.returncode:
        raise ValueError("cannot read Git remote configuration")
    url = proc.stdout.strip()
    if not url:
        return None
    try:
        path = _remote_path(url)
    except ValueError:
        return None
    segments = [part for part in re.split(r"[\\/]", path) if part]
    if segments and segments[-1].endswith(".git"):
        stem = segments[-1][:-4]
        if stem:
            segments[-1] = stem
        else:
            segments.pop()
    kept = segments[-2:]
    if any("@" in part or ":" in part for part in kept):
        return None
    label = "/".join(kept)
    return label if 1 <= len(label) <= 255 else None


def _repository_label(root: Path, explicit: str | None) -> tuple[str, str]:
    if explicit is not None:
        label = explicit.strip()
        if not 1 <= len(label) <= 255:
            raise ValueError("--repository must be 1..255 characters")
        return label, "explicit"
    label = _origin_label(root)
    if label is not None:
        return label, "origin_remote"
    if not 1 <= len(root.name) <= 255:
        raise ValueError("cannot derive a repository label from the checkout; pass --repository")
    return root.name, "local_path"


def contained_producer_path(root: Path, raw: str, *, existing: bool) -> tuple[Path, str]:
    if (not isinstance(raw, str) or not raw or "\\" in raw or
            raw.startswith(("/", "-")) or ":" in raw or
            any(part in ("", ".", "..") for part in raw.split("/"))):
        raise ValueError("paths must be safe repository-relative paths without traversal")
    target = root.joinpath(*raw.split("/"))
    current = root
    for part in raw.split("/"):
        current = current / part
        if current.is_symlink():
            raise ValueError("symlink paths are not permitted")
    if not target.resolve().is_relative_to(root):
        raise ValueError("path escapes repository checkout")
    if existing and not target.is_file():
        raise ValueError(f"source file not found: {raw}")
    return target, raw

def producer_git_text(root: Path, *args: str) -> str:
    try:
        return guarded_git_text(root, *args).strip()
    except (ValueError, OSError) as exc:
        raise ValueError(f"safe Git source check failed: {exc}") from exc


def history_has_graft_override(root: Path) -> bool:
    """Conservatively identify Git's legacy alternate ancestry mechanism."""
    if "GIT_GRAFT_FILE" in os.environ:
        return True
    graft = Path(producer_git_text(root, "rev-parse", "--git-path", "info/grafts"))
    if not graft.is_absolute():
        graft = root / graft
    return graft.exists() or graft.is_symlink()


def commit_ancestry_status(
    root: Path, ancestor: str, descendant: str, *, literal_objects: bool = False,
) -> str:
    """Distinguish a witnessed ancestry path, a qualified negative, and uncertainty.

    Both endpoint objects can exist in a shallow checkout while the path
    connecting them is unavailable. A positive path still suffices, but
    a negative in shallow history is not evidence of non-ancestry.
    """
    options = ("--no-replace-objects",) if literal_objects else ()
    if literal_objects:
        try:
            require_unredirected_git_environment("literal ancestry inspection")
            if history_has_graft_override(root):
                return "UNAVAILABLE"
        except (ValueError, OSError):
            return "UNAVAILABLE"
    for revision in (ancestor, descendant):
        if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
            return "UNAVAILABLE"
        try:
            producer_git_text(root, *options, "cat-file", "-e", f"{revision}^{{commit}}")
        except ValueError:
            return "UNAVAILABLE"
    try:
        guarded_git_text(root, *options, "merge-base", "--is-ancestor", ancestor, descendant)
    except GitReadError as exc:
        if exc.returncode != 1:
            return "UNAVAILABLE"
        try:
            shallow = producer_git_text(root, "rev-parse", "--is-shallow-repository")
        except ValueError:
            return "UNAVAILABLE"
        # Conservatively withhold every negative in shallow history; the
        # shallow boundary might not affect this particular relationship.
        return "NOT_ANCESTOR" if shallow == "false" else "UNAVAILABLE"
    except (ValueError, OSError):
        return "UNAVAILABLE"
    return "ANCESTOR"



def verified_tracked_sources(
    repo_root: str | Path, target_ref: str, *, representation: bool = False,
) -> tuple[Path, set[str]]:
    """Fail closed unless target is exactly clean committed Git source bytes."""
    root = Path(repo_root).resolve()
    if not re.fullmatch(r"[0-9a-f]{40}", target_ref):
        raise ValueError("target_ref must be a full 40-character Git SHA")
    if Path(_git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("repo_root must be the exact Git checkout root")
    # Use the same filter-safe, non-mutating source-state inspection as query
    # context. A bare git status can invoke configured external clean/process
    # filters while checking worktree bytes.
    context = inspect_worktree_context(root, target_ref)
    if not context["head_matches_indexed_ref"]:
        raise ValueError("target_ref does not equal the checked-out Git HEAD")
    if context["hidden_index_flag_count"]:
        raise ValueError(
            "assume-unchanged or skip-worktree index entries (sparse-checkout exclusions included) "
            "are not compared with the working tree: source bytes cannot be pinned; "
            "use a temporary committed checkout"
        )
    if not context["worktree_clean"]:
        raise ValueError("dirty or untracked worktree: source bytes cannot be pinned")
    tracked = set(_git(root, "ls-files", "-z").split("\0"))
    tracked.discard("")
    if representation:
        refuse_representation_mismatch(root)
    return root, tracked


_CONVERSION_CHECK_ATTRIBUTES = ("text", "eol", "ident", "crlf", "working-tree-encoding", "filter")
_EOL_RECORD = re.compile(r"i/(\S*)\s+w/(\S*)\s+attr/[^\t]*\t(.*)\Z", re.DOTALL)


def _witness_git(root: Path, args: list[str], stdin: bytes | None = None) -> bytes:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"}
    try:
        proc = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", *args], cwd=str(root), env=env, input=stdin,
            capture_output=True, timeout=_WORKSPACE_GIT_TIMEOUT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"representation check unavailable: {ascii(str(exc))}") from exc
    if proc.returncode:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise ValueError(f"representation check failed: {ascii(detail)}")
    return proc.stdout


def _git_bool(value: str) -> bool | None:
    """Git's reading of a boolean config value; ``None`` when this check does not read it."""
    lowered = value.strip().lower()
    if lowered in {"", "false", "no", "off"}:
        return False
    if lowered in {"true", "yes", "on"}:
        return True
    # Decimal integers only; hex and k/m/g suffixes give None. The non-zero test avoids int(),
    # which raises above CPython's default digit limit.
    if re.fullmatch(r"[+-]?[0-9]+", lowered):
        return lowered.lstrip("+-").strip("0") != ""
    return None


def _unscoped_conversion_config(root: Path) -> dict[str, str]:
    """Checkout settings from an unscoped read, for Git versions that cannot report scope.

    ``config --show-scope`` needs Git 2.26 or later. Without it, an unscoped read is exact only
    when no worktree-scoped value can exist, which is when ``extensions.worktreeConfig`` is off;
    otherwise this raises, so the caller refuses rather than read the wrong value.
    """
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"}
    try:
        proc = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "config", "--get-regexp",
             r"^(core\.(autocrlf|eol)|extensions\.worktreeconfig)$"],
            cwd=str(root), env=env, capture_output=True, timeout=_WORKSPACE_GIT_TIMEOUT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"representation check unavailable: {ascii(str(exc))}") from exc
    if proc.returncode not in (0, 1):  # 1 means no matching keys
        raise ValueError("representation check unavailable: Git configuration could not be read")
    values: dict[str, str] = {}
    for line in proc.stdout.decode("utf-8", "replace").splitlines():
        key, sep, value = line.partition(" ")
        values[key.lower()] = value if sep else "true"  # a bare key means boolean true
    worktree_flag = values.get("extensions.worktreeconfig")
    if worktree_flag is not None and _git_bool(worktree_flag) is not False:
        # Worktree-scoped values may apply and cannot be excluded without scope reporting.
        raise ValueError(
            "representation check unavailable: worktree-scoped configuration may apply and cannot "
            "be excluded without scope reporting"
        )
    return {key: value for key, value in values.items() if key != "extensions.worktreeconfig"}


def _witness_conversion_values(root: Path) -> dict[str, str]:
    """Checkout settings for the witness: the exact scoped read, or the unscoped fallback.

    The fallback is used only when scope reporting is unavailable (Git before 2.26). It reads
    this worktree's context, so it is exact only without conditional includes that could differ
    in the reference checkout. A configuration the scoped read refuses as unsupported is never
    answered by that less informative fallback; it raises ``CommittedConfigurationUnsupported``.
    """
    try:
        return _conversion_config(root)
    except CommittedConfigurationUnsupported:
        raise
    except CommittedSourceUnsupported:
        pass  # scope reporting unavailable or unreadable: the fallback decides below
    try:
        check_conditional_includes(root)
    except CommittedConfigurationUnsupported:
        raise
    except CommittedSourceUnsupported as exc:
        raise ValueError(f"representation check unavailable: {ascii(str(exc))}") from exc
    return _unscoped_conversion_config(root)


def representation_witness(root: Path) -> dict[str, object]:
    """Whether each tracked file's working bytes are the representation this configuration checks out.

    Applies only to the plain configuration: no ``core.eol``, and no tracked path with an
    ``eol``, ``ident``, ``crlf``, ``working-tree-encoding`` or ``filter`` attribute or a ``text``
    attribute other than unset. Under it, a checkout writes a text blob whose index line endings
    are all LF as CRLF when ``core.autocrlf`` is true, and writes every other class unchanged; the
    classes were observed for LF, CRLF, mixed, no-newline and binary content. Index entries and
    attribute metadata come from Git's index, and the working-tree line-ending classes come from
    ``ls-files --eol``, which reads the working bytes. A clean status cannot show a difference
    from this rule, because status normalises line endings; this is the check that can.

    Returns ``status`` ``canonical`` or ``mismatch`` with counts and sample paths, or
    ``not_applicable`` with a reason (no claim is made, and the caller keeps its behaviour), or
    ``unsupported`` with a reason when the configuration itself is outside the exact claim
    (worktree-scoped or conditionally included conversion settings): no canonical verdict is
    given, and the caller must not publish from the working bytes.
    Raises ``ValueError`` when Git cannot answer; the caller must refuse then.
    """
    try:
        values = _witness_conversion_values(root)
    except CommittedConfigurationUnsupported as exc:
        return {"status": "unsupported", "reason": str(exc)}
    if "core.eol" in values:
        return {"status": "not_applicable", "reason": "core.eol is set"}
    autocrlf = values.get("core.autocrlf")
    if autocrlf is None or autocrlf.strip().lower() == "input":
        converts = False  # input converts CRLF to LF on commit and writes LF on checkout
    else:
        parsed = _git_bool(autocrlf)
        if parsed is None:
            return {"status": "not_applicable", "reason": "core.autocrlf has a value this check does not read"}
        converts = parsed
    # Regular files only, as the source reader accepts: symbolic links and submodules have no
    # line-ending representation to witness.
    regular: list[bytes] = []
    for record in _witness_git(root, ["ls-files", "-s", "-z"]).split(b"\0"):
        meta, _, path = record.partition(b"\t")
        if path and meta.split(b" ", 1)[0] in (b"100644", b"100755"):
            regular.append(path)
    if not regular:
        return {"status": "canonical", "checked_count": 0, "mismatch_count": 0, "mismatched_paths": []}
    regular_set = {path.decode("utf-8", "surrogateescape") for path in regular}
    attrs_raw = _witness_git(
        root, ["check-attr", "-z", "--stdin", *_CONVERSION_CHECK_ATTRIBUTES],
        stdin=b"\0".join(regular) + b"\0",
    )
    fields = attrs_raw.split(b"\0")
    attributes: dict[str, dict[str, str]] = {}
    for position in range(0, len(fields) - 2, 3):
        path = fields[position].decode("utf-8", "surrogateescape")
        attributes.setdefault(path, {})[fields[position + 1].decode("ascii", "replace")] = (
            fields[position + 2].decode("utf-8", "surrogateescape")
        )
    for path, found in attributes.items():
        text = found.get("text", "unspecified")
        if text not in ("unspecified", "unset") or any(
            found.get(name, "unspecified") != "unspecified"
            for name in ("eol", "ident", "crlf", "working-tree-encoding", "filter")
        ):
            return {"status": "not_applicable", "reason": "conversion attributes are set on a tracked path",
                    "example_path": ascii(path)}
    mismatched: set[str] = set()
    covered: set[str] = set()
    for record in _witness_git(root, ["ls-files", "--eol", "-z"]).split(b"\0"):
        if not record:
            continue
        match = _EOL_RECORD.match(record.decode("utf-8", "surrogateescape"))
        if match is None:
            raise ValueError("representation check unavailable: unexpected ls-files --eol output")
        index_class, worktree_class, path = match.group(1), match.group(2), match.group(3)
        if path not in regular_set:
            continue
        covered.add(path)
        text_unset = attributes.get(path, {}).get("text") == "unset"
        expected = "crlf" if converts and not text_unset and index_class == "lf" else index_class
        if worktree_class != expected:
            mismatched.add(path)
    if covered != regular_set:
        # A regular path without a line-ending record would be silently unwitnessed: refuse instead.
        raise ValueError(
            f"representation check unavailable: {len(regular_set - covered)} regular paths had no "
            "line-ending record"
        )
    checked = len(covered)
    return {
        "status": "mismatch" if mismatched else "canonical",
        "checked_count": checked,
        "mismatch_count": len(mismatched),
        "mismatched_paths": sorted(mismatched)[:20],
    }


def refuse_representation_mismatch(root: Path, *, after_snapshot_read: bool = False) -> None:
    """Apply the existing plain-configuration witness without changing its scope.

    A positive mismatch is a refusal; an unsupported configuration is refused too, because no
    claim can be made from the working bytes; not_applicable remains no claim. The
    post-read use detects a mismatch still present at that boundary, not a
    transient edit restored during the read or an atomic byte guarantee.
    """
    witness = representation_witness(root)
    suffix = "; snapshot was not published; retry the operation" if after_snapshot_read else ""
    if witness["status"] == "unsupported":
        raise ValueError(
            f"working bytes cannot be witnessed under this configuration ({witness['reason']}); "
            "use a temporary committed checkout" + suffix
        )
    if witness["status"] != "mismatch":
        return
    raise ValueError(
        "working bytes are not in the representation this configuration would check out "
        f"({witness['mismatch_count']} tracked files, first {ascii(witness['mismatched_paths'][:3])}); "
        "the same commit would be indexed under a different digest" + suffix
    )


def _filtered_paths(checkout: Path) -> list[str]:
    """Tracked paths whose committed attributes name a filter; check-attr runs no filter."""
    try:
        listed = subprocess.run(["git", "-c", "core.fsmonitor=false", "ls-files", "-z"], cwd=checkout, text=True,
                                capture_output=True, timeout=60, check=False)
        proc = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "check-attr", "-z", "--stdin", "filter"], cwd=checkout, input=listed.stdout,
            text=True, capture_output=True, timeout=60, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"Git attribute inspection unavailable: {exc}") from exc
    if listed.returncode or proc.returncode:
        raise ValueError(f"Git attribute inspection failed: {(listed.stderr or proc.stderr).strip()}")
    fields = proc.stdout.split("\0")
    return [fields[i] for i in range(0, len(fields) - 2, 3)
            if fields[i + 2] not in ("unspecified", "unset")]


@contextmanager
def temporary_commit_checkout(
    repo_root: str | Path, target_ref: str, *, disposable_paths: set[str] | None = None,
) -> Iterator[Path]:
    """Yield a clean detached worktree of target_ref outside repo_root, then remove it.

    Exclusive scratch writers may declare their exact repository-relative outputs
    before writing. Unexpected changes or failed inspection preserve the checkout.
    The worktree shares the repository's object store, so any local commit can be
    indexed while the active checkout is dirty or at another revision. Only the
    committed tree is checked out; the active working tree is never read. The
    checkout step disables hooks, the filesystem monitor and configured external
    clean/smudge/process filters; the clean-source checks that follow run as in an
    ordinary build. A commit whose attributes assign a filter to a tracked path is
    refused, because its unfiltered bytes would differ from an ordinary checkout.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", target_ref):
        raise ValueError("target_ref must be a full 40-character Git SHA")
    root = Path(repo_root).resolve()
    if Path(_git(root, "rev-parse", "--show-toplevel")).resolve() != root:
        raise ValueError("repo_root must be the exact Git checkout root")
    disabled = [part for name in _configured_external_filters(root) for part in ("-c", f"{name}=")]
    try:
        _git(root, "cat-file", "-e", f"{target_ref}^{{commit}}")
    except ValueError as exc:
        raise ValueError("target_ref is not a local commit; a shallow clone may need more history") from exc
    parent = Path(tempfile.mkdtemp(prefix="sensemaking-index-")).resolve()
    if parent.is_relative_to(root):
        shutil.rmtree(parent, ignore_errors=True)
        raise ValueError("temporary checkout would fall inside the repository checkout")
    no_hooks = parent / "no-hooks"
    no_hooks.mkdir()
    checkout = parent / "checkout"
    try:
        # core.sparseCheckout=false: a sparse setting would leave excluded paths absent, so the
        # temporary tree would not be the committed tree. The checkout must hold every path.
        _git(root, "-c", f"core.hooksPath={no_hooks}", "-c", "core.fsmonitor=false",
             "-c", "core.sparseCheckout=false", *disabled,
             "worktree", "add", "--quiet", "--detach", str(checkout), target_ref, timeout=300)
        if _filtered_paths(checkout):
            raise ValueError("temporary checkout refused: target_ref assigns Git filters to tracked paths")
        yield checkout
    except BaseException as exc:
        # The operation's own failure is never replaced by a cleanup failure; the cleanup
        # failure is attached to it as a note. A failed add may still have left a registration
        # and a directory, so removal is always attempted.
        residue = _release_temporary_checkout(root, checkout, parent, target_ref, disposable_paths)
        if residue is not None:
            exc.add_note(f"temporary checkout cleanup also failed: {residue}")
        raise
    residue = _release_temporary_checkout(root, checkout, parent, target_ref, disposable_paths)
    if residue is not None:
        warnings.warn(f"temporary checkout cleanup failed: {residue}", RuntimeWarning, stacklevel=2)


def _release_temporary_checkout(
    root: Path, checkout: Path, parent: Path, target_ref: str, disposable_paths: set[str] | None,
) -> str | None:
    """Retire our private checkout only. Never bypass Git refusal by deleting its parent."""
    try:
        if checkout.exists() or _listed_as_worktree(root, checkout):
            if checkout.is_symlink() or checkout.resolve() != checkout:
                return f"changed checkout path preserved at {checkout}"
            if hidden_index_flag_paths(checkout):
                return f"hidden index entries preserved at {checkout}"
            head = guarded_git_text(checkout, "rev-parse", "--abbrev-ref", "HEAD").strip()
            if head != "HEAD" or guarded_git_text(checkout, "rev-parse", "HEAD").strip() != target_ref:
                return f"changed revision or branch preserved at {checkout}"
            # Include ignored files. Disable rename detection so each record owns one path.
            status = guarded_git_text(
                checkout, "status", "--porcelain=v1", "-z", "--no-renames",
                "--ignored=matching", "--untracked-files=all", "--ignore-submodules=none",
            )
            changed = {entry[3:] for entry in status.split("\0") if entry}
            if changed - (disposable_paths or set()):
                return f"unexpected changes preserved at {checkout}"
            # Only declared patch overlays require force. Git still refuses locked trees.
            force = ["--force"] if changed else []
            guarded_git_text(root, "worktree", "remove", *force, str(checkout))
        (parent / "no-hooks").rmdir()
        parent.rmdir()
    except (ValueError, OSError) as exc:
        reason = exc.detail if isinstance(exc, GitReadError) and exc.detail else str(exc)
        return f"inspect {checkout} and its parent before retrying cleanup: {reason}"
    return None


def _listed_as_worktree(root: Path, checkout: Path) -> bool:
    """Whether Git still lists `checkout` as a worktree; True when that cannot be established.

    Compared as bytes: Git writes each worktree path as its raw bytes, and os.fsencode gives the
    checkout path the same bytes. No decoding step can therefore hide a registration, whatever
    the temporary directory's name or its platform encoding.
    """
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"}
    try:
        proc = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "worktree", "list", "--porcelain"],
            cwd=str(root), env=env, stdin=subprocess.DEVNULL, capture_output=True,
            timeout=_WORKSPACE_GIT_TIMEOUT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return True
    if proc.returncode:
        return True
    wanted = os.path.normcase(os.path.normpath(os.fsencode(str(checkout))))
    return any(
        os.path.normcase(os.path.normpath(line[len(b"worktree "):])) == wanted
        for line in proc.stdout.split(b"\n") if line.startswith(b"worktree ")
    )


def committed_tree_paths(root: Path, ref: str) -> set[str]:
    """Inventory literal committed leaf names, not file contents or workspace state."""
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("committed tree inventory requires an exact Git SHA")
    if workspace_checkout_root(root) != root:
        raise ValueError("repo_root must be the exact Git checkout root")
    # Object metadata reads do not run working-tree filters; avoid discovering
    # unrelated filter configuration. Hooks and fsmonitor stay disabled.
    if guarded_git_text(root, "--no-replace-objects", "cat-file", "-t", ref,
                        disable_filters=False).strip() != "commit":
        raise ValueError("committed tree inventory requires a local commit object")
    raw = guarded_git_text(
        root, "--no-replace-objects", "ls-tree", "-r", "-z", "--name-only", "--full-tree", ref,
        disable_filters=False,
    )
    if raw and not raw.endswith("\0"):
        raise ValueError("incomplete committed tree path inventory")
    paths = raw.split("\0")[:-1] if raw else []
    if any(not path for path in paths) or len(paths) != len(set(paths)):
        raise ValueError("cannot establish unique committed tree paths")
    return set(paths)


def committed_file_entries(
    root: Path, ref: str, paths: tuple[str, ...], *, literal_objects: bool = False,
) -> dict[str, dict[str, str | None]]:
    """Read exact literal regular-file identities in one committed tree.

    No file contents or working-tree state are read. A missing entry in a
    successfully inspected tree is distinct from an unreadable tree. Nonregular
    entries (including directory, symlink and submodule) remain explicit.
    Literal-object consumers disable Git replacement objects for tree lookup;
    existing callers retain their source-acquisition contract by default.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("committed entry comparison requires an exact Git SHA")
    if len(paths) > 250 or len(set(paths)) != len(paths):
        raise ValueError("select at most 250 distinct literal source paths")
    for path in paths:
        if (not isinstance(path, str) or not path or len(path) > 1024
                or path.startswith(("/", "~")) or "\\" in path or ":" in path
                or any(part in ("", ".", "..") for part in path.split("/"))
                or any(ord(ch) < 32 or 0xD800 <= ord(ch) <= 0xDFFF for ch in path)):
            raise ValueError("committed entry comparison requires literal repository-relative paths")
    options = ("--no-replace-objects",) if literal_objects else ()
    if guarded_git_text(root, *options, "cat-file", "-t", ref).strip() != "commit":
        raise ValueError("committed entry comparison requires a local commit object")
    result: dict[str, dict[str, str | None]] = {
        path: {"status": "ABSENT_FROM_TREE", "mode": None, "git_object": None}
        for path in paths
    }
    if not paths:
        return result
    raw = guarded_git_text(
        # When a directory and its descendant are both nominated, Git may
        # descend without emitting the directory itself. Retain tree entries
        # and filter the result to the exact requested names below.
        root, *options, "--literal-pathspecs", "ls-tree", "-t", "-z", "--full-tree", ref, "--", *paths,
    )
    seen: set[str] = set()
    for entry in filter(None, raw.split("\0")):
        metadata, sep, path = entry.partition("\t")
        fields = metadata.split()
        if not sep or len(fields) != 3:
            raise ValueError("cannot establish committed source entry identity")
        if path not in result:
            # A directory pathspec can include descendants. Only exact named
            # paths are eligible; never turn this into a recursive inventory.
            continue
        mode, kind, oid = fields
        if path in seen or not re.fullmatch(r"[0-9a-f]{40}", oid):
            raise ValueError("cannot establish unique committed source entry identity")
        seen.add(path)
        result[path] = {
            "status": "REGULAR_FILE" if kind == "blob" and mode in {"100644", "100755"}
                      else "NOT_REGULAR_FILE",
            "mode": mode,
            "git_object": oid,
        }
    return result


def committed_file_bytes(root: Path | CommittedSourceView, ref: str, path: str) -> bytes:
    """Read literal bytes of one regular tracked file at an exact commit.

    This verifies tree membership and regular-file identity before reading the
    blob, so a tree pin cannot silently resolve to a directory, symlink or
    submodule. The caller still decides whether the pinned excerpt identity and
    content digest match.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("committed file read requires an exact Git SHA")
    require_unredirected_git_environment("committed file source inspection")
    repo = root.root if isinstance(root, CommittedSourceView) else root
    entries = committed_file_entries(repo, ref, (path,), literal_objects=True)
    if entries[path]["status"] != "REGULAR_FILE":
        raise ValueError(f"continuity source must be one regular tracked file: {path}")
    raw = guarded_git_text(
        repo, "--no-replace-objects", "--literal-pathspecs", "cat-file", "blob",
        f"{ref}:{path}", disable_filters=False, errors="surrogateescape",
    )
    return raw.encode("utf-8", "surrogateescape")


COMMITTED_PYTHON_MAX_SOURCE_BYTES = 512 * 1024


def read_committed_blob(root: Path, oid: str, *, max_bytes: int) -> bytes:
    """Read a bounded literal Git blob, verifying its object identity.

    Callers first establish regular-file tree membership. This function reads
    an object, not a path; no checkout, filter, or filesystem source is used.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", oid) or max_bytes < 0:
        raise ValueError("committed blob requires an exact SHA-1 and nonnegative byte bound")
    size = int(guarded_git_text(root, "--no-replace-objects", "cat-file", "-s", oid).strip())
    if not 0 <= size <= max_bytes:
        raise ValueError(f"committed source exceeds the {max_bytes}-byte bound")
    # The guard decodes without newline conversion; surrogateescape is
    # reversible, including invalid UTF-8. The consumer chooses its parser.
    raw = guarded_git_text(
        root, "--no-replace-objects", "cat-file", "blob", oid,
        errors="surrogateescape",
    ).encode("utf-8", "surrogateescape")
    header = f"blob {len(raw)}".encode("ascii") + b"\0"
    if (len(raw) != size
            or hashlib.sha1(header + raw, usedforsecurity=False).hexdigest() != oid):
        raise ValueError("committed blob bytes disagree with tree identity")
    return raw


def committed_python_entries(root: Path, ref: str) -> dict[str, dict[str, str | None]]:
    """Inventory Python-named entries in a literal commit, not source bytes.

    Retain nonregular entries, including directories, for endpoint and
    ambiguity classification. Route traversal decides which blobs to read.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("committed Python inventory requires an exact Git SHA")
    if Path(guarded_git_text(root, "rev-parse", "--show-toplevel").strip()).resolve() != root:
        raise ValueError("repo_root must be the exact Git checkout root")
    if guarded_git_text(root, "--no-replace-objects", "cat-file", "-t", ref).strip() != "commit":
        raise ValueError("committed Python inventory requires a local commit object")
    raw = guarded_git_text(
        root, "--no-replace-objects", "ls-tree", "-r", "-t", "-z", "--full-tree", ref,
    )
    entries: dict[str, dict[str, str | None]] = {}
    for item in filter(None, raw.split("\0")):
        metadata, sep, path = item.partition("\t")
        fields = metadata.split()
        if not sep or len(fields) != 3:
            raise ValueError("cannot establish committed Python entry identity")
        if not path.endswith(".py"):
            continue
        mode, kind, oid = fields
        if path in entries or not re.fullmatch(r"[0-9a-f]{40}", oid):
            raise ValueError("cannot establish unique committed Python entry identity")
        entries[path] = {
            "status": "REGULAR_FILE" if kind == "blob" and mode in {"100644", "100755"}
                      else "NOT_REGULAR_FILE",
            "mode": mode,
            "git_object": oid,
        }
    return entries


def committed_regular_file_status(root: Path, ref: str, path: str) -> str:
    """Single-path projection of the shared exact committed entry acquisition.

    Absence and nonregular entries remain distinct from an unavailable tree.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", ref):
        raise ValueError("committed file status requires a full 40-character Git SHA")
    return str(committed_file_entries(root, ref, (path,))[path]["status"])


_VALIDATED_SOURCES: ContextVar[dict | None] = ContextVar("_VALIDATED_SOURCES", default=None)


@contextmanager
def validated_source_memo() -> Iterator[None]:
    """Reuse containment/symlink validation of one clean checkout inside one build.

    The checkout is fixed for the duration of a build, so a path validated once
    validates identically on every later read in that build. The memo lives only
    in this context and is discarded afterwards; it never persists across builds.
    Tracked-file membership is still checked on every call.
    """
    token = _VALIDATED_SOURCES.set({})
    try:
        yield
    finally:
        _VALIDATED_SOURCES.reset(token)


def checkout_tracked_paths(root: Path) -> set[str]:
    """Tracked paths of a checkout the caller has already observed clean at its HEAD."""
    tracked = set(_git(root, "ls-files", "-z").split("\0"))
    tracked.discard("")
    return tracked


def _source(root: Path, tracked: set[str], relative: str) -> Path:
    if isinstance(root, CommittedSourceView):
        # A committed view applies the same tracked/regular-file checks without a checkout.
        return root.source(relative)
    if relative not in tracked:
        raise ValueError(f"source not tracked at target Git revision: {relative}")
    memo = _VALIDATED_SOURCES.get()
    if memo is None:
        return _validated_checkout_path(root, relative)
    key = (root, relative)
    cached = memo.get(key)
    if cached is None:
        cached = _validated_checkout_path(root, relative)
        memo[key] = cached
    return cached


def _validated_checkout_path(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValueError(f"source escaped repository root: {relative}") from exc
    if not candidate.is_file():
        raise ValueError(f"source missing: {relative}")
    part = root
    for name in Path(relative).parts:
        part = part / name
        if part.is_symlink():
            raise ValueError(f"symlink source refused: {relative}")
    return candidate


def _source_fingerprint(
    validated_path: Path, *, memo: dict[Path, str] | None = None,
) -> str:
    """Hash already-validated source bytes, optionally once in a single build.

    Callers must perform their own tracked-file, containment, symlink and any
    size checks before calling, including on a memo hit. A memo belongs to one
    exact clean-source build only; it is not a persistent or cross-revision
    cache, a substitute for source validation, or concurrent-edit isolation.
    Only the digest is retained, never source bytes or semantic records.
    """
    if memo is not None and validated_path in memo:
        return memo[validated_path]
    digest = hashlib.sha256(validated_path.read_bytes()).hexdigest()
    if memo is not None:
        memo[validated_path] = digest
    return digest


def _local_evidence_path(reference: str) -> str | None:
    if not reference.startswith("file:"):
        return None
    path = reference[5:].split("#", 1)[0]
    return re.sub(r":line:\d+$", "", path)
