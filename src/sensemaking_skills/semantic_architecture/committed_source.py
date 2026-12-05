"""Exact committed-source view for building one snapshot without a worktree.

The default workspace snapshot used to materialize every tracked file of an
off-checkout commit (``git worktree add``) only to read a few hundred of them
and then delete the tree again. This module reads the same committed source
through Git object access instead:

* the tracked inventory comes from ``ls-tree`` of the exact commit;
* filter refusal and conversion attributes come from ``check-attr
  --attr-source=<commit>``, so the active working tree's ``.gitattributes``
  never participates;
* blob bytes come from one persistent ``cat-file --batch`` process whose
  every request has a deadline;
* the bytes a checkout would have written (its end-of-line conversion) are
  reproduced exactly for the plain configuration (no explicit conversion
  attributes, ``core.autocrlf`` true, false, input or unset, no ``core.eol``).

That is checkout-byte equivalence for the paths served. It is not physical
checkout representability: whether a checkout of the commit can be materialized
on this machine (for example, Windows path length with ``core.longpaths`` off) is
not checked here. No consumer of this view requires that a checkout succeeded;
a consumer that does must take the checkout path itself.

Anything this view cannot establish exactly, including any file that needs
Git's checkout conversion, raises ``CommittedSourceUnsupported`` so the caller
keeps the original checkout path. Serving those files per file would cost one
Git process each, which is slower than the single checkout it replaces.

A Git filter attribute is refused with ``ValueError`` rather than
``CommittedSourceUnsupported``, so the caller does not take the checkout
fallback. The checkout path refuses the same commit with the same message
(``source_access``), so the outcome is unchanged.
"""

from __future__ import annotations

import io
import os
import re
import subprocess
import threading
import time
from pathlib import Path

_GIT_TIMEOUT = 120
_BATCH_READ_TIMEOUT = 60
_REGULAR_MODES = frozenset({"100644", "100755"})
_GITLINK_MODE = "160000"
_SYMLINK_MODE = "120000"
_ATTRIBUTES = ("filter", "ident", "text", "eol", "working-tree-encoding", "crlf")
_CONVERSION_ATTRIBUTES = ("ident", "eol", "working-tree-encoding", "crlf")
_UNSET = frozenset({"unspecified", "unset"})
_AUTOCRLF_TRUE = frozenset({"true", "yes", "on", "1"})
_AUTOCRLF_OFF = frozenset({"false", "no", "off", "0", "input"})
# Bytes that make Git's text/binary heuristic depend on counts, or that Git may
# treat specially. Any of them, or a CR, routes the file to Git's own conversion.
_AMBIGUOUS = re.compile(rb"[\x00-\x08\x0b-\x1f\x7f\r]")
# Names a Windows checkout cannot represent faithfully. Routing these to the
# checkout path keeps behaviour identical to the established build.
_PLATFORM_INVALID = (
    re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])(\.|$)", re.IGNORECASE),
    re.compile(r'[<>:"|?*\x00-\x1f]'),
    re.compile(r"[. ]$"),
)


class CommittedSourceUnsupported(Exception):
    """The commit or configuration needs the exact temporary-checkout path."""


class CommittedConfigurationUnsupported(CommittedSourceUnsupported):
    """This worktree's configuration is outside the exact claim; the reader itself worked.

    Distinct from a plain ``CommittedSourceUnsupported``, which means an unavailable or
    unreadable reader. A caller must not answer such a configuration with a less informative
    reading of the same keys (for example, an unscoped read that ignores its conditional includes).
    """


def _git(root: Path, *args: str, stdin: bytes | None = None) -> bytes:
    """Run one read-only Git command; raise ValueError on any failure."""
    try:
        proc = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-C", str(root), *args],
            input=stdin, capture_output=True, timeout=_GIT_TIMEOUT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"Git committed-source inspection unavailable: {exc}") from exc
    if proc.returncode:
        detail = proc.stderr.decode("utf-8", "replace").strip()
        raise ValueError(f"Git committed-source inspection failed: {detail}")
    return proc.stdout


_CONVERSION_KEYS_OR_INCLUDES = r"^(core\.(autocrlf|eol)|include\.path|includeif\.)"


def _conversion_config(root: Path) -> dict[str, str]:
    """Checkout-relevant ``core.autocrlf``/``core.eol`` that a fresh worktree also reads.

    Two configurations cannot be reproduced exactly from this worktree's scopes and are
    refused as ``CommittedConfigurationUnsupported``, so the exact checkout path decides:

    * ``config.worktree`` entries (``extensions.worktreeConfig``): ``git worktree
      add`` copies them into the new worktree's administrative directory (observed
      on Git 2.51.0), so a reference checkout reads values this listing omits.
    * conditional includes that may set these keys in the reference checkout, whether
      or not they set them here (see ``check_conditional_includes``).

    Last value wins. Any failure to read configuration means the exact checkout path
    must decide.
    """
    try:
        proc = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-C", str(root), "config", "--show-scope",
             "--get-regexp", r"^core\.(autocrlf|eol)$"],
            capture_output=True, timeout=_GIT_TIMEOUT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CommittedSourceUnsupported(f"Git configuration unavailable: {exc}") from exc
    if proc.returncode not in (0, 1):  # 1 means no matching keys
        raise CommittedSourceUnsupported("Git configuration unreadable or too old for scope inspection")
    values: dict[str, str] = {}
    for line in proc.stdout.decode("utf-8", "replace").splitlines():
        scope, _, entry = line.partition("\t")
        if scope == "worktree":
            raise CommittedConfigurationUnsupported(
                "worktree-scoped core.autocrlf or core.eol needs the exact checkout path")
        key, sep, value = entry.partition(" ")
        values[key.lower()] = value if sep else "true"  # a bare key means boolean true
    # Checked even when this worktree shows no conversion key: a conditional include can be
    # active only in the temporary checkout, whose gitdir differs.
    check_conditional_includes(root)
    return values


def _includeif_targets(root: Path) -> list[Path]:
    """Files named by ``includeIf`` sections visible to this worktree, as Git resolves them.

    Git lists an ``includeIf`` section whatever its condition, so this sees conditions that are
    inactive here. Entries are NUL-separated ``origin`` and ``key<LF>value`` records.
    """
    try:
        proc = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-C", str(root), "config", "-z", "--show-origin",
             "--get-regexp", r"^includeif\..*\.path$"],
            capture_output=True, timeout=_GIT_TIMEOUT, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise CommittedSourceUnsupported(f"Git configuration unavailable: {exc}") from exc
    if proc.returncode == 1:
        return []  # no conditional include
    if proc.returncode:
        raise CommittedSourceUnsupported("Git configuration unreadable for include inspection")
    fields = proc.stdout.decode("utf-8", "surrogateescape").split("\0")
    targets: list[Path] = []
    for origin, entry in zip(fields[0::2], fields[1::2]):
        if not origin.startswith("file:"):
            raise CommittedConfigurationUnsupported(
                "a conditional include is not defined in a file; the exact checkout path decides")
        _, sep, value = entry.partition("\n")
        if not sep:
            raise CommittedSourceUnsupported("unparseable include entry")
        # Git prints a repository file relative to the directory it ran in (here, ``root``).
        location = Path(origin[len("file:"):])
        if not location.is_absolute():
            location = root / location
        target = Path(os.path.expanduser(value))
        if not target.is_absolute():
            target = location.parent / target
        targets.append(target)
    return targets


def check_conditional_includes(root: Path) -> None:
    """Refuse when a conditional include might give the reference checkout different conversion keys.

    A temporary checkout has its own gitdir and a detached HEAD, so an ``includeIf`` condition can
    be true there and false here, or the reverse, and the root's listing cannot show which. Each
    visible ``includeIf`` target is therefore inspected: one that sets ``core.autocrlf`` or
    ``core.eol``, or that includes further files or conditions, is refused. A missing target is
    ignored, as Git ignores it. Raises ``CommittedSourceUnsupported`` when the files cannot be read.
    """
    for target in _includeif_targets(root):
        if not target.is_file():
            continue
        try:
            proc = subprocess.run(
                ["git", "config", "--file", str(target), "--get-regexp", _CONVERSION_KEYS_OR_INCLUDES],
                capture_output=True, timeout=_GIT_TIMEOUT, check=False,
            )
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise CommittedSourceUnsupported(f"Git configuration unavailable: {exc}") from exc
        if proc.returncode == 1:
            continue
        if proc.returncode:
            raise CommittedSourceUnsupported("included configuration unreadable")
        raise CommittedConfigurationUnsupported(
            "a conditional include sets core.autocrlf or core.eol, includes further files, or has "
            "nested conditions; the exact checkout path decides")


class CommittedFile:
    """A tracked regular file of one committed source view."""

    __slots__ = ("_view", "relative")

    def __init__(self, view: "CommittedSourceView", relative: str) -> None:
        self._view = view
        self.relative = relative

    def __eq__(self, other: object) -> bool:
        return (isinstance(other, CommittedFile) and other._view is self._view
                and other.relative == self.relative)

    def __hash__(self) -> int:
        return hash((id(self._view), self.relative))

    def __repr__(self) -> str:
        return f"CommittedFile({self.relative!r})"

    def read_bytes(self) -> bytes:
        """Bytes a checkout of this commit would present on disk."""
        return self._view.checkout_bytes(self.relative)

    def read_text(self, encoding: str = "utf-8", errors: str | None = None) -> str:
        """Same universal-newline decoding as ``Path.read_text`` on that file."""
        return io.TextIOWrapper(
            io.BytesIO(self.read_bytes()), encoding=encoding, errors=errors, newline=None,
        ).read()


class CommittedSourceView:
    """Exact, read-only source access to one committed revision."""

    def __init__(self, root: Path, sha: str) -> None:
        self.root = root
        self.sha = sha
        self.tracked: set[str] = set()
        self._modes: dict[str, str] = {}
        self._oids: dict[str, str] = {}
        self._attrs: dict[str, dict[str, str]] = {}
        self._memo: dict[str, bytes] = {}
        self._batch: subprocess.Popen | None = None
        self._autocrlf: str | None = None
        self._core_eol_set = False
        self._watchdog: threading.Thread | None = None
        self._watch_stop = threading.Event()
        self._request_deadline: float | None = None

    # -- acquisition -------------------------------------------------------

    def _load(self) -> None:
        raw = _git(self.root, "ls-tree", "-r", "-z", "--full-tree", self.sha)
        for record in filter(None, raw.split(b"\0")):
            meta, sep, path_bytes = record.partition(b"\t")
            fields = meta.split()
            if not sep or len(fields) != 3:
                raise CommittedSourceUnsupported("unparseable committed tree entry")
            mode, kind, oid = (item.decode("ascii", "replace") for item in fields)
            path = path_bytes.decode("utf-8", "surrogateescape")
            if mode == _SYMLINK_MODE:
                raise CommittedSourceUnsupported("committed symlink entries need checkout semantics")
            if mode == _GITLINK_MODE:
                # Submodules are tracked (ls-files lists them) but are never regular files.
                self.tracked.add(path)
                self._modes[path] = mode
                continue
            if kind != "blob" or mode not in _REGULAR_MODES:
                raise CommittedSourceUnsupported("unexpected committed tree entry type")
            self.tracked.add(path)
            self._modes[path] = mode
            self._oids[path] = oid
        self._check_checkout_representable()
        if not self.tracked:
            return
        # Attributes are read from the commit itself; the working tree never participates.
        listed = b"".join(name.encode("utf-8", "surrogateescape") + b"\0" for name in sorted(self.tracked))
        try:
            raw_attrs = _git(
                self.root, f"--attr-source={self.sha}", "check-attr", "-z", "--stdin", *_ATTRIBUTES,
                stdin=listed,
            )
        except ValueError as exc:
            raise CommittedSourceUnsupported(str(exc)) from exc  # e.g. Git older than --attr-source
        fields = raw_attrs.split(b"\0")
        for index in range(0, len(fields) - 2, 3):
            path = fields[index].decode("utf-8", "surrogateescape")
            attribute = fields[index + 1].decode("ascii", "replace")
            value = fields[index + 2].decode("utf-8", "surrogateescape")
            self._attrs.setdefault(path, {})[attribute] = value

    def _check_checkout_representable(self) -> None:
        """Route inventories a checkout could collapse or misname to the checkout path.

        Case-colliding names are indistinguishable on case-insensitive filesystems,
        and some names are invalid on Windows. The established build's outcome for
        them is whatever the checkout produces, so this view does not guess it.
        """
        folded: dict[str, str] = {}
        for path in self.tracked:
            if folded.setdefault(path.casefold(), path) != path:
                raise CommittedSourceUnsupported("case-colliding tracked paths need checkout semantics")
            for part in path.split("/"):
                if any(pattern.search(part) for pattern in _PLATFORM_INVALID):
                    raise CommittedSourceUnsupported("platform-invalid tracked path needs checkout semantics")

    def _check_refusals(self) -> None:
        # Guarantees no tracked path has a filter attribute, so no external filter can run.
        for attrs in self._attrs.values():
            if attrs.get("filter", "unspecified") not in _UNSET:
                raise ValueError("temporary checkout refused: target_ref assigns Git filters to tracked paths")

    def _check_conversion_config(self) -> None:
        values = _conversion_config(self.root)
        self._core_eol_set = "core.eol" in values
        value = values.get("core.autocrlf")
        self._autocrlf = None if value is None else value.lower()

    # -- byte semantics ----------------------------------------------------

    def _batch_process(self) -> subprocess.Popen:
        if self._batch is None:
            try:
                self._batch = subprocess.Popen(
                    ["git", "-c", "core.fsmonitor=false", "-C", str(self.root), "cat-file", "--batch"],
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                    env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
                )
            except OSError as exc:
                raise CommittedSourceUnsupported(f"Git committed-blob reader unavailable: {exc}") from exc
        return self._batch

    def _abandon_batch(self) -> None:
        """Deadline handler: stop a silent git process so the blocked read returns EOF."""
        process = self._batch
        if process is not None:
            process.kill()

    def _watch_deadlines(self) -> None:
        """One watchdog per view: kill git if a single request outlives its deadline."""
        while not self._watch_stop.wait(0.5):
            deadline = self._request_deadline
            if deadline is not None and time.monotonic() > deadline:
                self._abandon_batch()
                return

    def _raw_blob(self, relative: str) -> bytes:
        process = self._batch_process()
        oid = self._oids[relative]
        assert process.stdin is not None and process.stdout is not None
        if self._watchdog is None:
            self._watchdog = threading.Thread(target=self._watch_deadlines, daemon=True)
            self._watchdog.start()
        self._request_deadline = time.monotonic() + _BATCH_READ_TIMEOUT
        try:
            process.stdin.write(oid.encode("ascii") + b"\n")
            process.stdin.flush()
            header = process.stdout.readline().decode("ascii", "replace").rstrip("\n").split(" ")
            if len(header) != 3 or header[0] != oid or header[1] != "blob":
                raise CommittedSourceUnsupported(f"committed blob unavailable: {relative}")
            size = int(header[2])
            data = process.stdout.read(size)
            if len(data) != size or process.stdout.read(1) != b"\n":
                raise CommittedSourceUnsupported(f"committed blob read incomplete: {relative}")
            return data
        except (OSError, ValueError) as exc:
            # A killed or dead reader (deadline, broken pipe) or a malformed header: the view
            # cannot finish exactly, so the build falls back to the checkout path.
            raise CommittedSourceUnsupported(f"committed blob read failed: {relative}: {exc}") from exc
        finally:
            self._request_deadline = None

    def _conversion_is_plain(self, attrs: dict[str, str]) -> bool:
        # Any explicit value (including the legacy "-crlf", which means -text) is Git's
        # business: such a path goes through cat-file --filters, not the arithmetic below.
        return not self._core_eol_set and all(
            attrs.get(name, "unspecified") == "unspecified" for name in _CONVERSION_ATTRIBUTES
        )

    def checkout_bytes(self, relative: str) -> bytes:
        cached = self._memo.get(relative)
        if cached is not None:
            return cached
        attrs = self._attrs.get(relative, {})
        text_attr = attrs.get("text", "unspecified")
        # Only conversions this view reproduces exactly without per-file Git processes are
        # served here. Anything else makes the build fall back to the checkout path, which is
        # one bulk checkout instead of one `cat-file --filters` process per file.
        if not self._conversion_is_plain(attrs):
            raise CommittedSourceUnsupported("explicit conversion attributes need Git's checkout conversion")
        if text_attr == "unset":
            data = self._raw_blob(relative)  # -text: never converted
        elif text_attr == "unspecified" and self._autocrlf in _AUTOCRLF_TRUE:
            raw = self._raw_blob(relative)
            if _AMBIGUOUS.search(raw):
                raise CommittedSourceUnsupported("CR or control bytes need Git's checkout conversion")
            data = raw.replace(b"\n", b"\r\n") if b"\n" in raw else raw
        elif text_attr == "unspecified" and (self._autocrlf is None or self._autocrlf in _AUTOCRLF_OFF):
            data = self._raw_blob(relative)  # no checkout conversion applies
        else:
            raise CommittedSourceUnsupported("text attribute needs Git's checkout conversion")
        self._memo[relative] = data
        return data

    # -- _source-compatible access -----------------------------------------

    def source(self, relative: str) -> CommittedFile:
        """Mirror the checks of ``source_access._source`` for a committed view."""
        if relative not in self.tracked:
            raise ValueError(f"source not tracked at target Git revision: {relative}")
        if self._modes.get(relative) not in _REGULAR_MODES:
            raise ValueError(f"source missing: {relative}")
        return CommittedFile(self, relative)

    def close(self) -> None:
        self._watch_stop.set()
        if self._watchdog is not None:
            self._watchdog.join(timeout=_GIT_TIMEOUT)
            self._watchdog = None
        process = self._batch
        if process is None:
            return
        self._batch = None
        if process.stdin is not None:
            try:
                process.stdin.close()
            except OSError:
                pass
        try:
            process.wait(timeout=_GIT_TIMEOUT)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        if process.stdout is not None:
            process.stdout.close()


def open_committed_source(root: Path, sha: str) -> CommittedSourceView:
    """Open an exact committed view, or refuse with the checkout path's contract.

    The caller has already resolved ``sha`` as a local commit (workspace_knowledge
    resolves the ref first). A missing object fails the tree listing and falls
    back to the checkout path, which reports the established error text.
    """
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise ValueError("target_ref must be a full 40-character Git SHA")
    view = CommittedSourceView(root, sha)
    try:
        view._load()
    except CommittedSourceUnsupported:
        view.close()
        raise
    except ValueError as exc:
        view.close()
        raise CommittedSourceUnsupported(str(exc)) from exc
    try:
        view._check_refusals()
        view._check_conversion_config()
    except BaseException:
        view.close()
        raise
    return view
