"""Zero-setup workspace query over a derived index of one committed Git revision.

This is a front door over the existing knowledge build and query operations. It
indexes only committed bytes, keeps the rebuildable SQLite cache outside every
checkout, and never writes to the working tree, refs, index or configuration.
The cache is derived convenience, never authority.
"""

from __future__ import annotations

import errno
import hashlib
import os
import re
import sqlite3
import tempfile
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
from pathlib import Path
from typing import Any

# Preserve the existing private workspace import names for source consumers.
from .semantic_architecture.source_access import (
    workspace_git as _git,
    workspace_git_text as _git_text,
    workspace_checkout_root as _checkout_root,
    validate_workspace_ref as _validate_ref_text,
    resolve_workspace_commit as _resolve_commit,
    unique_workspace_merge_base as _unique_pr_merge_base,
    _remote_path as _remote_path, _origin_label as _origin_label, _repository_label,
    validated_source_memo, checkout_tracked_paths, representation_witness,
    refuse_representation_mismatch,
)
from .workspace_orientation import run_workspace_orient as run_workspace_orient
from .semantic_architecture.committed_source import CommittedSourceUnsupported, open_committed_source
from .semantic_architecture.knowledge import ID_PATTERN, KnowledgeSnapshot
from .semantic_architecture.knowledge_sources import (
    build_knowledge_snapshot, temporary_commit_checkout, verified_tracked_sources,
)
from .semantic_architecture.knowledge_store import (
    _VerifiedRead, _verified_read_scope, method_context_reader, query_context_paths,
    query_decision_review_focus, query_knowledge, query_review_projections, store_snapshot,
)
from .semantic_architecture.knowledge_architecture import is_repository_file_path
from .semantic_architecture.possibility_revisit import build_candidate_reconsiderations
from .semantic_architecture.source_relationships import build_source_relationships, build_source_review_comparison
from .semantic_architecture.verification_plan import (
    build_verification_inspection_view, build_verification_plan,
)
from .semantic_architecture.worktree_context import changed_paths_since_indexed_ref, inspect_worktree_context

OPERATIONS = (
    "context-for", "rules-for", "search", "explain", "why", "impact", "term", "orientation-summary", "product-outline",
    "possibility-ecology", "contradictions", "snapshot", "workspace-impact", "changes", "history",
)
_REFUSED_OPERATIONS = {
    "changes": "changes compares two committed revisions; run 'semantic workspace-changes --base-ref REV "
               "--ref REV' (no prepared database), or run knowledge-build for each revision with an explicit "
               "--db, then knowledge-query with that --db",
    "history": "history needs several indexed revisions in one database; run knowledge-build for each "
               "revision with an explicit --db, then knowledge-query with that --db",
}
_WORKSPACE_OPERATIONS = frozenset({"context-for", "workspace-impact"})
_MAX_PATHS = 8
_KEEP_SNAPSHOTS = 8
_SNAPSHOT_FILE = re.compile(r"[0-9a-f]{40}\.sqlite")
# ERROR_SHARING_VIOLATION and ERROR_LOCK_VIOLATION: another process holds the file open.
_SHARING_WINERRORS = frozenset({32, 33})


def _path_in_commit(root: Path, commit: str, path: str) -> bool:
    """Whether a repository-relative path is a file entry in one commit."""
    proc = _git(root, "cat-file", "-t", f"{commit}:{path}")
    return proc.returncode == 0 and proc.stdout.strip() == "blob"


def _path_is_ignored(root: Path, path: str) -> bool:
    """Whether Git ignore rules exclude a working-tree path from source scope."""
    return _git(root, "check-ignore", "-q", "--", path).returncode == 0


def _default_index_dir() -> Path:
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA")
        cache_root = Path(base) if base else Path.home() / "AppData" / "Local"
    else:
        xdg = os.environ.get("XDG_CACHE_HOME", "")
        cache_root = Path(xdg) if xdg and os.path.isabs(xdg) else Path.home() / ".cache"
    return cache_root / "sensemaking-skills" / "index"


def _clone_key(root: Path) -> str:
    common = _git_text(root, "rev-parse", "--git-common-dir",
                       message="cannot locate the Git common directory")
    path = Path(common)
    if not path.is_absolute():
        path = root / path
    normalized = os.path.normcase(str(path.resolve()))
    return hashlib.sha256(normalized.encode("utf-8", "surrogateescape")).hexdigest()[:16]


# Windows FILE_ATTRIBUTE_REPARSE_POINT: set for symlinks, junctions and other reparse links.
_WINDOWS_REPARSE_POINT = 0x400


def _is_linked_path(path: Path) -> bool:
    """Whether one path is itself a symlink or a Windows reparse point.

    Tests the entry's own link attributes instead of comparing resolve() with
    the constructed path. Under a package-redirected per-user profile, such as
    a sandboxed desktop app, an ordinary cache file reports a different final
    path while carrying no reparse attribute; that comparison refused every
    reuse of the default cache. A missing entry is not linked.
    """
    if path.is_symlink():
        return True
    try:
        attributes = getattr(os.lstat(path), "st_file_attributes", 0)
    except (FileNotFoundError, NotADirectoryError):
        return False
    return bool(attributes & _WINDOWS_REPARSE_POINT)


def _cache_paths(root: Path, index_dir: str | Path | None, sha: str) -> tuple[Path, Path]:
    base = Path(index_dir).expanduser().resolve() if index_dir is not None else _default_index_dir().resolve()
    if base.is_relative_to(root):
        raise ValueError("index directory must be outside the Git checkout")
    clone_dir = base / _clone_key(root)
    database = clone_dir / f"{sha}.sqlite"
    for candidate in (clone_dir, database):
        if _is_linked_path(candidate):
            raise ValueError(f"refusing linked index path (symlink or junction): {candidate}")
    return clone_dir, database


def _ensure_directory(path: Path) -> None:
    os.makedirs(path, mode=0o700, exist_ok=True)


def _snapshot_for(
    root: Path, sha: str, label: str, *,
    include_js_module_imports: bool = False, max_js_imports: int = 1000,
    worktree_context: dict[str, object] | None = None,
) -> tuple[KnowledgeSnapshot, str]:
    # Preserve the fast clean-HEAD path without running configured Git
    # clean/process filters during the dirtiness decision.
    context = worktree_context if worktree_context is not None else inspect_worktree_context(root, sha)
    # A clean status normalises line endings, so it cannot show that the active bytes are the
    # representation this configuration would check out. The same witness the build path applies
    # decides here: a mismatch, or a configuration the witness cannot judge ("unsupported"), falls
    # through to the committed representation and then the checkout; a Git failure raises (fail closed).
    if (
        context["head_matches_indexed_ref"] and context["worktree_clean"]
        and representation_witness(root)["status"] not in ("mismatch", "unsupported")
    ):
        # The observation above already proved HEAD == sha and a clean worktree; only the
        # tracked inventory is still needed, so do not repeat the status read.
        with validated_source_memo():
            snapshot = build_knowledge_snapshot(
                root, repository=label, target_ref=sha,
                include_js_module_imports=include_js_module_imports, max_js_imports=max_js_imports,
                checkout_snapshot=(root, checkout_tracked_paths(root)),
            )
        # The build read working-tree bytes. If the worktree stopped matching the commit
        # meanwhile, the snapshot would be published under a clean SHA with dirty content.
        after = inspect_worktree_context(root, sha, known_top=root)
        if not (after["head_matches_indexed_ref"] and after["worktree_clean"]):
            raise ValueError("active checkout changed while its snapshot was being built; retry the query")
        # Git status also normalizes persistent EOL-only changes made during the
        # read. Reuse the representation check before returning a publishable
        # active snapshot. Do not relabel or silently switch a completed read.
        refuse_representation_mismatch(root, after_snapshot_read=True)
        return snapshot, "active_checkout"
    if not include_js_module_imports:
        # Read the exact committed objects with Git's checkout conversion, without
        # materializing a worktree. Anything it cannot establish exactly falls back.
        try:
            view = open_committed_source(root, sha)
        except CommittedSourceUnsupported:
            view = None
        if view is not None:
            try:
                snapshot = build_knowledge_snapshot(view, repository=label, target_ref=sha)
            except CommittedSourceUnsupported:
                snapshot = None  # a file needs Git's checkout conversion: use the checkout below
            finally:
                view.close()
            if snapshot is not None:
                # No worktree was created: report the acquisition that actually happened.
                return snapshot, "committed_object_view"
    with temporary_commit_checkout(root, sha) as checkout:
        snapshot = build_knowledge_snapshot(
            checkout, repository=label, target_ref=sha,
            include_js_module_imports=include_js_module_imports, max_js_imports=max_js_imports,
        )
    return snapshot, "temporary_worktree"


def _prune(clone_dir: Path, keep: Path) -> None:
    candidates: list[tuple[float, str]] = []
    try:
        with os.scandir(clone_dir) as entries:
            for entry in entries:
                if not _SNAPSHOT_FILE.fullmatch(entry.name) or entry.is_symlink():
                    continue
                try:
                    candidates.append((entry.stat(follow_symlinks=False).st_mtime, entry.name))
                except OSError:
                    continue
    except OSError:
        return
    newest = {name for _, name in sorted(candidates, reverse=True)[:_KEEP_SNAPSHOTS]}
    newest.add(keep.name)
    for _, name in candidates:
        if name in newest:
            continue
        try:
            os.remove(clone_dir / name)
        except OSError:
            pass


def _check_refresh_destination(database: Path) -> None:
    """Refuse linked/non-file destinations and SQLite sidecar conflicts."""
    if _is_linked_path(database) or (database.exists() and not database.is_file()):
        raise ValueError(f"refusing non-regular or linked refresh destination: {database}")
    for suffix in ("-journal", "-wal", "-shm"):
        sidecar = database.with_name(database.name + suffix)
        if sidecar.exists() or sidecar.is_symlink():
            raise ValueError(
                f"cannot refresh cache with a SQLite sidecar present: {sidecar}; "
                "close other cache users and retry, or select a separate --index-dir"
            )


def _publish_refreshed_snapshot(
    root: Path, sha: str, label: str, clone_dir: Path, database: Path,
    snapshot: KnowledgeSnapshot, build_source: str | None,
) -> None:
    """Build and verify a fresh derived cache before replacing its old name.

    This is a single-file publication boundary for explicit refresh, not a
    locking protocol for concurrent SQLite writers or a durability guarantee.
    Re-admit the canonical path separately for the actual request.
    """
    _check_refresh_destination(database)
    with tempfile.TemporaryDirectory(prefix=".refresh-", dir=clone_dir) as staging:
        candidate = Path(staging) / database.name
        store_snapshot(candidate, snapshot, source_root=root, build_source=build_source)
        with _verified_read_scope(candidate, repository=label, target_ref=sha):
            pass
        _check_refresh_destination(candidate)
        _check_refresh_destination(database)
        try:
            os.replace(candidate, database)
        except OSError as exc:
            winerror = getattr(exc, "winerror", None)
            code = f"winerror={winerror}" if winerror is not None else f"errno={exc.errno}"
            if winerror in _SHARING_WINERRORS or exc.errno == errno.EBUSY:
                raise ValueError(
                    f"cannot publish refreshed cache file {database} ({code}): another process appears "
                    "to hold this cache file open; close other cache users and retry, or select a "
                    "separate --index-dir outside the checkout"
                ) from exc
            # Not contention: the operating system refused the rename itself. The previous cache
            # file is untouched because os.replace did not complete.
            raise ValueError(
                f"cannot publish refreshed cache file {database} ({code}): the operating system refused "
                "to rename the verified staging file into the cache directory. This is a filesystem rename "
                "failure, not cache contention, so repeating --refresh on this default cache location is "
                "expected to fail the same way until the filesystem permits the rename; the previous cache "
                "file was not replaced. Select a separate --index-dir outside the checkout on a filesystem "
                "where rename succeeds"
            ) from exc


@contextmanager
def _workspace_read_scope(
    root: Path, sha: str, label: str, clone_dir: Path, database: Path, refresh: bool,
    *, include_js_module_imports: bool = False, max_js_imports: int = 1000,
    worktree_context: dict[str, object] | None = None,
) -> Iterator[tuple[_VerifiedRead, str, str | None]]:
    """Admit or build an exact cache and lend its checked operand to one consumer.

    On warm admission, retain the same read transaction and verified rows.
    If admission fails, close it before the existing rebuild/refusal path.
    Consumer errors are not admission failures and must not trigger rebuilds.
    Explicit refresh stages and verifies a replacement before publication.
    """
    existed = database.exists()
    if refresh:
        _check_refresh_destination(database)
    with ExitStack() as stack:
        if existed and not refresh:
            try:
                scope = stack.enter_context(
                    _verified_read_scope(database, repository=label, target_ref=sha)
                )
            except (ValueError, sqlite3.Error):
                pass
            else:
                try:
                    os.utime(database, None)
                except OSError:
                    pass
                yield scope, "reused", None
                return
        _ensure_directory(clone_dir.parent)
        _ensure_directory(clone_dir)
        snapshot, source = _snapshot_for(
            root, sha, label,
            include_js_module_imports=include_js_module_imports, max_js_imports=max_js_imports,
            worktree_context=worktree_context,
        )
        if refresh:
            _publish_refreshed_snapshot(root, sha, label, clone_dir, database, snapshot, source)
        else:
            try:
                store_snapshot(database, snapshot, source_root=root, build_source=source)
            except ValueError as exc:
                if existed:
                    raise ValueError(
                        f"cannot store into existing cache file {database}: {exc}; retry with --refresh"
                    ) from exc
                raise
        _prune(clone_dir, database)
        scope = stack.enter_context(
            _verified_read_scope(database, repository=label, target_ref=sha)
        )
        yield scope, "built", source


def _query_rehearsal_claim_records(
    database: Path, repository: str, sha: str, claim_ids: tuple[str, ...],
    limit: int, scope: _VerifiedRead,
) -> dict[str, dict | None]:
    """Read exact nominated BASE claims from one checked operand."""
    records: dict[str, dict | None] = {}
    for claim_id in claim_ids:
        try:
            query = query_knowledge(
                database, repository=repository, target_ref=sha,
                operation="explain", subject=claim_id, limit=limit,
                _read_scope=scope,
            )
        except ValueError as exc:
            if str(exc) != "claim id not found in selected revision; NOT ASSESSED":
                raise
            records[claim_id] = None
        else:
            record = next((row for row in query["claims"] if row["id"] == claim_id), None)
            if record is None:
                raise ValueError("exact claim evidence query omitted its requested subject")
            records[claim_id] = record
    return records


def _read_rehearsal_claim_records(
    checkout: Path, sha: str, label: str, claim_ids: tuple[str, ...],
    limit: int, review_index_path: str,
) -> dict[str, dict | None]:
    """Re-admit the exact disposable review index once for a nominated set."""
    clone_dir, database = _cache_paths(checkout, checkout.parent / "rehearsal-index", sha)
    if str(database) != review_index_path:
        raise ValueError("claim evidence context did not preserve the exact BASE review index")
    try:
        with _workspace_read_scope(
            checkout, sha, label, clone_dir, database, False,
        ) as (scope, _, _):
            return _query_rehearsal_claim_records(
                database, label, sha, claim_ids, limit, scope,
            )
    except sqlite3.Error as exc:
        raise ValueError(f"cannot read cache file {database}: {exc}; retry with --refresh") from exc


def _normalize_path(text: str) -> str:
    value = text.replace("\\", "/")
    if value.startswith("./"):
        value = value[2:]
    return value


def _index_provenance(state: str, stored_build_source: str | None) -> dict[str, Any]:
    """Current acquisition versus the stored statement from the first write of these rows.

    CURRENT_ACQUISITION: this operation built the cache and acquired these bytes.
        stored_build_source, when present, is the cache's recorded statement and may
        differ if an earlier operation stored the rows first.
    STORED_STATEMENT: a reused cache; the acquisition recorded when it was first stored.
        It is not digest-verified and is not a fresh acquisition or verification.
    NOT_RECORDED: a reused cache that predates the stored statement; only a rebuild
        (--refresh) can establish how its bytes were acquired.
    """
    if state == "built":
        provenance = "CURRENT_ACQUISITION"
        note = (
            "build_source is the acquisition this operation performed. stored_build_source, "
            "when present, is the cache's recorded statement and may differ."
        )
    elif stored_build_source is not None:
        provenance = "STORED_STATEMENT"
        note = (
            "stored_build_source is the acquisition recorded at first store, outside the content "
            "digest. It is not digest-verified and is not an acquisition by this operation."
        )
    else:
        provenance = "NOT_RECORDED"
        note = "This reused cache holds no valid acquisition statement; only --refresh can record one."
    return {
        "stored_build_source": stored_build_source,
        "build_provenance": provenance,
        "build_provenance_note": note,
    }


def _attach_workspace_query_metadata(
    payload: dict[str, Any], *, root: Path, sha: str, ref: str,
    label: str, label_source: str, database: Path, state: str,
    build_source: str | None, stored_build_source: str | None, operation: str,
    workspace_context: dict[str, object] | None = None,
) -> None:
    payload["workspace_context"] = (
        workspace_context if workspace_context is not None else inspect_worktree_context(root, sha)
    )
    payload["code"] = "SEMANTIC_KNOWLEDGE_QUERY"
    payload["workspace_index"] = {
        "indexed_ref": sha,
        "ref_requested": ref,
        "repository": label,
        "repository_identity_source": label_source,
        "repository_label_verified": False,
        "index_path": str(database),
        "index_state": state,
        "build_source": build_source,
        **_index_provenance(state, stored_build_source),
        "equivalent_operations": ["build", operation] if state == "built" else [operation],
    }


def run_workspace_query(
    *, repo: str | Path, ref: str, operation: str,
    paths: tuple[str, ...] = (), subject: str | None = None,
    search_terms: tuple[str, ...] = (), expected_kinds: tuple[str, ...] = (),
    query_text: str | None = None, search_kinds: tuple[str, ...] = (),
    include_lesson_context: bool = False,
    include_candidates: bool = False,
    include_source_relationships: bool = False,
    symbol: str | None = None,
    include_js_module_imports: bool = False, max_js_imports: int = 1000,
    limit: int = 50, depth: int = 2, repository: str | None = None,
    index_dir: str | Path | None = None, refresh: bool = False,
) -> dict[str, Any]:
    """Build or reuse a derived index of one committed revision and run one read operation."""
    if operation in _REFUSED_OPERATIONS:
        raise ValueError(_REFUSED_OPERATIONS[operation])
    if operation not in OPERATIONS:
        raise ValueError(f"unsupported workspace query operation: {operation}")
    if include_lesson_context and (operation != "search" or query_text is None):
        raise ValueError("--include-lesson-context requires search with --query-text")
    if query_text is not None and (operation != "search" or paths):
        raise ValueError("--query-text is supported only for search without positional paths")
    if search_kinds and operation != "search":
        raise ValueError("--search-kind is supported only for search")
    if include_candidates and operation != "product-outline":
        raise ValueError("--include-candidates is supported only for product-outline")
    if include_source_relationships and operation != "context-for":
        raise ValueError(
            "--include-source-relationships is supported only for context-for"
        )
    if symbol is not None and not include_source_relationships:
        raise ValueError("--symbol requires --include-source-relationships")
    if operation == "possibility-ecology" and subject is None:
        raise ValueError("possibility-ecology requires --subject <goal, opportunity, capability or source-condition claim id>")
    if not 0 <= max_js_imports <= 10000:
        raise ValueError("--max-js-imports must be between 0 and 10000")
    if not include_js_module_imports and max_js_imports != 1000:
        raise ValueError("--max-js-imports requires --include-js-module-imports")
    if operation == "context-for":
        if paths and subject is not None:
            raise ValueError("pass positional PATHS or --subject for context-for, not both")
        if not paths and subject is None:
            raise ValueError("context-for requires positional PATHS or --subject <repository-relative file path>")
        query_paths = tuple(_normalize_path(item) for item in (paths or (subject,)))
        if len(query_paths) > _MAX_PATHS:
            raise ValueError("context-for accepts 1..8 repository-relative paths")
        if include_source_relationships and len(query_paths) != 1:
            raise ValueError(
                "--include-source-relationships requires exactly one context-for path"
            )
    else:
        if paths:
            raise ValueError("positional PATHS are supported only for context-for")
        query_paths = ()
        if operation == "rules-for" and subject is not None:
            subject = _normalize_path(subject)
    _validate_ref_text(ref)
    repo_dir = Path(repo).expanduser().resolve()
    if not repo_dir.is_dir():
        raise ValueError(f"repository directory not found: {repo_dir}")
    root = _checkout_root(repo_dir)
    sha = _resolve_commit(root, ref)
    label, label_source = _repository_label(root, repository)
    # The existing exact-SHA default cache remains backward compatible. An
    # opt-in source profile gets its own cache: a digest-valid default snapshot
    # cannot be reused to answer a richer query, nor vice versa.
    profile_index_dir = index_dir
    if include_js_module_imports:
        base_index_dir = Path(index_dir) if index_dir is not None else _default_index_dir()
        profile_index_dir = base_index_dir / f"js-module-imports-v1-max-{max_js_imports}"
    clone_dir, database = _cache_paths(root, profile_index_dir, sha)
    # One worktree observation per query, taken before any admission or build, so the
    # snapshot decision and the reported workspace state describe the same moment.
    workspace_context = inspect_worktree_context(root, sha, known_top=root)
    try:
        with _workspace_read_scope(
            root, sha, label, clone_dir, database, refresh,
            include_js_module_imports=include_js_module_imports, max_js_imports=max_js_imports,
            worktree_context=workspace_context,
        ) as (scope, state, build_source):
            changes = (
                changed_paths_since_indexed_ref(root, sha, untracked_expansion="entry_paths")
                if operation in _WORKSPACE_OPERATIONS else None
            )
            changed = changes["paths"] if changes is not None else None
            untracked_directory_entries = (
                changes["untracked_directory_entries"] if changes is not None else frozenset())
            untracked_expansion = (
                changes["untracked_expansion"] if changes is not None else "file_paths")
            if len(query_paths) >= 2:
                payload = query_context_paths(
                    database, repository=label, target_ref=sha, paths=query_paths, limit=limit, depth=depth,
                    search_terms=search_terms, expected_kinds=expected_kinds, workspace_changed_paths=changed,
                    workspace_untracked_directory_entries=untracked_directory_entries,
                    workspace_untracked_expansion=untracked_expansion, _read_scope=scope,
                )
            else:
                payload = query_knowledge(
                    database, repository=label, target_ref=sha, operation=operation,
                    subject=query_paths[0] if operation == "context-for" else subject,
                    limit=limit, depth=depth, search_terms=search_terms, expected_kinds=expected_kinds,
                    query_text=query_text, search_kinds=search_kinds,
                    include_lesson_context=include_lesson_context,
                    include_candidates=include_candidates, workspace_changed_paths=changed,
                    workspace_untracked_directory_entries=untracked_directory_entries,
                    workspace_untracked_expansion=untracked_expansion, _read_scope=scope,
                )
    except sqlite3.Error as exc:
        raise ValueError(f"cannot read cache file {database}: {exc}; retry with --refresh") from exc
    if include_source_relationships:
        source_relationships = build_source_relationships(
            root, sha, query_paths[0], limit=limit, symbol=symbol,
        )
        payload["source_relationships"] = source_relationships
        payload["explicit_limits"] = [
            *payload.get("explicit_limits", []),
            *source_relationships["limits"],
        ]
        payload["truncated"] = bool(
            payload.get("truncated") or source_relationships["truncated"]
        )
    _attach_workspace_query_metadata(
        payload, root=root, sha=sha, ref=ref, label=label, label_source=label_source,
        database=database, state=state, build_source=build_source,
        stored_build_source=scope.stored_build_source, operation=operation,
        workspace_context=workspace_context,
    )
    if include_js_module_imports:
        payload["workspace_index"]["observation_profile"] = "js-module-imports-v1"
        payload["workspace_index"]["max_js_imports"] = max_js_imports
    if include_source_relationships:
        payload["workspace_index"]["source_relationships_profile"] = "python-ast-v1"
    return payload


def run_verification_plan(
    *, repo: str | Path, ref: str, path: str, symbol: str,
    limit: int = 50, repository: str | None = None,
    index_dir: str | Path | None = None, refresh: bool = False,
    inspection_focus: bool = False, include_workflow_expectations: bool = False,
    workflow_terms: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Compose one change-scoped verification plan from existing query evidence.

    The authored context and committed source relationships are read through the
    existing ``context-for --include-source-relationships --symbol`` path. The
    returned plan is a projection: it does not execute or generate tests, infer
    coverage or authorize a change.
    """

    if workflow_terms and not include_workflow_expectations:
        raise ValueError("--workflow-term requires --include-workflow-expectations")
    if include_workflow_expectations:
        from .semantic_architecture.workflow_expectations import (
            build_workflow_expectations, validate_workflow_terms,
        )
        validate_workflow_terms(workflow_terms)

    payload = run_workspace_query(
        repo=repo, ref=ref, operation="context-for", paths=(path,),
        include_source_relationships=True, symbol=symbol, limit=limit,
        repository=repository, index_dir=index_dir, refresh=refresh,
    )
    plan = build_verification_plan(
        payload["context"], payload["source_relationships"],
        symbol=symbol, limit=limit,
    )
    plan.update({
        "code": "SEMANTIC_VERIFICATION_PLAN",
        "repository": payload["repository"],
        "target_ref": payload["target_ref"],
        "source_profile": "python-ast-v1",
        "workspace_context": payload["workspace_context"],
    })
    if include_workflow_expectations:
        root = _checkout_root(Path(repo).expanduser().resolve())
        plan["workflow_expectations"] = build_workflow_expectations(
            root, payload["target_ref"], _normalize_path(path), symbol,
            terms=workflow_terms, limit=limit,
        )
    return build_verification_inspection_view(plan) if inspection_focus else plan


def run_method_context(
    *, repo: str | Path, ref: str, question: str, limit: int = 8,
    repository: str | None = None, index_dir: str | Path | None = None,
    source_paths: tuple[str, ...] = (), include_trials: bool = False,
    nominated_lesson_ids: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Compose reviewed method context for a selection consumer.

    The method context is read-only; applicability remains agent-owned.
    """
    from .method_adaptation import method_context, validate_method_request

    if len(nominated_lesson_ids) > 8:
        raise ValueError("method context accepts at most eight nominated lesson IDs")
    if any(
        not isinstance(identifier, str) or not identifier.startswith("lesson:")
        or len(identifier) <= len("lesson:") or not ID_PATTERN.fullmatch(identifier)
        for identifier in nominated_lesson_ids
    ):
        raise ValueError("nominated methods require exact lesson IDs")
    if len(source_paths) > 8:
        raise ValueError("method context accepts at most eight source paths")
    # Reject a bad request before any index is selected or built: a failed request
    # must not leave a multi-megabyte cache behind. Source paths get the same syntax
    # check the reader applies to each context-for subject, before the index is built.
    validate_method_request(question, limit)
    paths = tuple(dict.fromkeys(_normalize_path(path) for path in source_paths))
    for path in paths:
        if not is_repository_file_path(path):
            raise ValueError("method context source path must be a repository-relative source path "
                             "(no globs, absolute paths, traversal or trailing slash)")
    _validate_ref_text(ref)
    repo_dir = Path(repo).expanduser().resolve()
    if not repo_dir.is_dir():
        raise ValueError(f"repository directory not found: {repo_dir}")
    root = _checkout_root(repo_dir)
    pinned_ref = _resolve_commit(root, ref)
    label, label_source = _repository_label(root, repository)
    clone_dir, database = _cache_paths(root, index_dir, pinned_ref)
    try:
        with (
            _workspace_read_scope(root, pinned_ref, label, clone_dir, database, False) as (
                scope, state, build_source,
            ),
            method_context_reader(
                database, repository=label, target_ref=pinned_ref, _read_scope=scope,
            ) as read,
        ):
            initial = read("search", "lesson:")
            _attach_workspace_query_metadata(
                initial, root=root, sha=pinned_ref, ref=ref, label=label, label_source=label_source,
                database=database, state=state, build_source=build_source,
                stored_build_source=scope.stored_build_source, operation="search",
            )

            # The raw explanation of an explicitly nominated lesson can also
            # serve lexical discovery. Retain only successful nominated
            # operands from this checked read scope, not a general query cache.
            nominated_operands: dict[str, dict[str, Any]] = {}

            def explain(identifier: str) -> dict[str, Any]:
                if identifier in nominated_operands:
                    return nominated_operands[identifier]
                return read("explain", identifier)

            path_contexts = {}
            if paths:
                changes = changed_paths_since_indexed_ref(
                    root, pinned_ref, untracked_expansion="entry_paths",
                )
                path_contexts = {
                    path: read(
                        "context-for", _normalize_path(path),
                        workspace_changed_paths=changes["paths"],
                        workspace_untracked_directory_entries=changes["untracked_directory_entries"],
                        workspace_untracked_expansion=changes["untracked_expansion"],
                    )
                    for path in paths
                }
            nominations: dict[str, dict | None] = {}
            if nominated_lesson_ids:
                from .semantic_architecture.knowledge_retrieval import lesson_recall_view

                for identifier in dict.fromkeys(nominated_lesson_ids):
                    try:
                        envelope = explain(identifier)
                    except ValueError as exc:
                        if str(exc) != "claim id not found in selected revision; NOT ASSESSED":
                            raise
                        nominations[identifier] = None
                        continue
                    nominated_operands[identifier] = envelope
                    # Explain is exact and one-hop; enrich its exact subject using the
                    # same recall view as search without needing lexical corpus membership.
                    claims = {c["id"]: c for c in envelope.get("claims", [])}
                    subject = claims.get(identifier)
                    if subject is not None and subject.get("kind") == "lesson":
                        enriched = lesson_recall_view(
                            subject, claims=claims, relations=envelope.get("relations", []),
                        )
                        envelope = {
                            **envelope, "claims": [
                                enriched if c["id"] == identifier else c
                                for c in envelope["claims"]
                            ],
                        }
                    nominations[identifier] = envelope
            result = method_context(
                question, initial, explain, limit=limit, path_contexts=path_contexts,
                nominated_explanations=nominations,
            )
            if include_trials:
                from .method_trial import (
                    method_trial_context, trial_ancestry, trial_commitment_anchor,
                )

                trials = read("search", "decision:method-trial-")
                if trials["target_ref"] != pinned_ref:
                    raise ValueError("method trial context source revision mismatch")
                result["trial_precedents"] = method_trial_context(
                    question, trials, explain, limit=limit,
                    ancestry=trial_ancestry(root),
                    commitment_anchor=trial_commitment_anchor(root),
                )
            return result

    except sqlite3.Error as exc:
        raise ValueError(f"cannot read cache file {database}: {exc}; retry with --refresh") from exc


class _SharedWorkspaceChangesTarget:
    """One lazily admitted committed TARGET for an explicit multi-receipt request.

    A caller-owned ExitStack closes the read transaction. Base operands stay
    independent; no record or trust is retained across requests.
    """

    def __init__(self, stack: ExitStack):
        self._stack = stack
        self._identity: tuple[Path, str, str, Path, Path] | None = None
        self._scope: _VerifiedRead | None = None

    def acquire(
        self, root: Path, sha: str, label: str, clone_dir: Path, database: Path,
    ) -> tuple[_VerifiedRead, str, str | None]:
        identity = (root, sha, label, clone_dir, database)
        if self._identity is not None and self._identity != identity:
            raise ValueError("shared changes target must preserve the exact workspace index and revision")
        if self._scope is None:
            scope, state, source = self._stack.enter_context(
                _workspace_read_scope(root, sha, label, clone_dir, database, False)
            )
            self._identity, self._scope = identity, scope
            return scope, state, source
        self._scope.checked(database, label, sha)
        try:
            os.utime(database, None)
        except OSError:
            pass
        return self._scope, "reused", None


def run_workspace_changes(
    *, repo: str | Path, base_ref: str, ref: str = "HEAD",
    repository: str | None = None, index_dir: str | Path | None = None,
    refresh: bool = False, limit: int = 50, pr_merge_base: bool = False,
    include_possibility_evolution: bool = False,
    possibility_focus: str | None = None,
    claim_focus: str | None = None,
    claim_set_focus: tuple[str, ...] = (),
    goal_opportunity_focus: str | None = None,
    include_goal_capability_evolution: bool = False,
    capability_opportunity_focus: str | None = None,
    _shared_target: _SharedWorkspaceChangesTarget | None = None,
) -> dict[str, Any]:
    """Compare two committed semantic snapshots without manual multi-revision setup.

    Each revision uses the existing per-commit derived cache. Querying the base
    through a second read-only index preserves the established changes/delta
    classifier without a new schema or a mutable combined history database.
    The optional PR mode compares the merge-base snapshot to the topic head.
    """
    if not 1 <= limit <= 250:
        raise ValueError("changes limit must be 1..250")
    if _shared_target is not None and (refresh or not isinstance(_shared_target, _SharedWorkspaceChangesTarget)):
        raise ValueError("shared changes target requires an internal non-refresh comparison")
    _validate_ref_text(base_ref)
    _validate_ref_text(ref)
    repo_dir = Path(repo).expanduser().resolve()
    if not repo_dir.is_dir():
        raise ValueError(f"repository directory not found: {repo_dir}")
    root = _checkout_root(repo_dir)
    base_tip_sha = _resolve_commit(root, base_ref)
    sha = _resolve_commit(root, ref)
    base_sha = _unique_pr_merge_base(root, base_tip_sha, sha) if pr_merge_base else base_tip_sha
    label, label_source = _repository_label(root, repository)

    base_dir, base_db = _cache_paths(root, index_dir, base_sha)
    clone_dir, database = _cache_paths(root, index_dir, sha)
    try:
        with ExitStack() as stack:
            if _shared_target is not None and base_sha == sha:
                base_scope, base_state, base_source = _shared_target.acquire(
                    root, sha, label, clone_dir, database
                )
            else:
                base_scope, base_state, base_source = stack.enter_context(
                    _workspace_read_scope(root, base_sha, label, base_dir, base_db, refresh)
                )
            if base_sha == sha:
                scope, state, build_source = base_scope, base_state, base_source
            elif _shared_target is not None:
                scope, state, build_source = _shared_target.acquire(
                    root, sha, label, clone_dir, database
                )
            else:
                scope, state, build_source = stack.enter_context(
                    _workspace_read_scope(root, sha, label, clone_dir, database, refresh)
                )
            payload = query_knowledge(
                database, repository=label, target_ref=sha, operation="changes",
                base_ref=base_sha, base_db_path=base_db if base_sha != sha else None,
                limit=limit, include_possibility_evolution=include_possibility_evolution,
                possibility_focus=possibility_focus, claim_focus=claim_focus,
                claim_set_focus=claim_set_focus, goal_opportunity_focus=goal_opportunity_focus,
                include_goal_capability_evolution=include_goal_capability_evolution,
                capability_opportunity_focus=capability_opportunity_focus,
                _read_scope=scope, _base_read_scope=base_scope if base_sha != sha else None,
            )
    except sqlite3.Error as exc:
        raise ValueError(
            f"cannot read cached revision indexes; retry with --refresh: {exc}"
        ) from exc

    payload["code"] = "SEMANTIC_KNOWLEDGE_QUERY"
    payload["workspace_context"] = inspect_worktree_context(root, sha)
    payload["workspace_comparison"] = {
        "base_ref": base_sha,
        "base_ref_requested": base_ref,
        "base_tip_ref": base_tip_sha,
        "target_ref": sha,
        "target_ref_requested": ref,
        "comparison_mode": "pr_merge_base" if pr_merge_base else "two_tree",
        "merge_base_calculated": pr_merge_base,
        "git_ancestry_assessed": pr_merge_base,
        "working_changes_read": False,
        "semantic_change_inferred": False,
        "note": (
            "PR-scoped semantic snapshot differences from the unique Git merge base; "
            "not proof of GitHub PR identity, semantic impact or decision validity."
            if pr_merge_base else
            "Differences between two exact committed knowledge snapshots; "
            "not proof of Git ancestry, semantic impact or decision validity."
        ),
    }
    payload["workspace_index"] = {
        "indexed_ref": sha,
        "ref_requested": ref,
        "repository": label,
        "repository_identity_source": label_source,
        "repository_label_verified": False,
        "index_path": str(database),
        "index_state": state,
        "build_source": build_source,
        **_index_provenance(state, scope.stored_build_source),
        "equivalent_operations": ["build", "changes"] if state == "built" else ["changes"],
    }
    payload["workspace_base_index"] = {
        "indexed_ref": base_sha,
        "ref_requested": base_ref,
        "repository": label,
        "repository_identity_source": label_source,
        "repository_label_verified": False,
        "index_path": str(base_db),
        "index_state": base_state,
        "build_source": base_source,
        **_index_provenance(base_state, base_scope.stored_build_source),
    }
    return payload


def run_workspace_review_context(
    *, repo: str | Path, base_ref: str, ref: str = "HEAD",
    repository: str | None = None, index_dir: str | Path | None = None,
    refresh: bool = False, limit: int = 25, depth: int = 2, max_paths: int = 8,
    pr_merge_base: bool = False, include_candidates: bool = False,
    include_worktree: bool = False, explicit_paths: tuple[str, ...] = (),
    source_path: str | None = None, source_symbol: str | None = None,
    decision_focus: str | None = None,
) -> dict[str, Any]:
    """Review committed changes and optional working changes against BASE knowledge.

    This is evidence preparation, not architectural anomaly detection. The
    baseline is intentional: a deletion still has its prior file context, and
    code newly added at the target cannot silently create accepted intent.
    An explicit PR-style mode uses the unique Git merge base as that baseline;
    otherwise the given commits are compared exactly as supplied.

    `explicit_paths` narrows the review to named repository files. It changes
    the scope question: only those paths, their committed/working change modes
    and their BASE context are inspected. Every other committed or working
    change is NOT_ASSESSED, never silently treated as unchanged or reviewed.
    """
    if not 1 <= limit <= 100 or not 0 <= depth <= 4 or not 1 <= max_paths <= 32:
        raise ValueError("review-context requires limit 1..100, depth 0..4 and max-paths 1..32")
    if decision_focus is not None and not ID_PATTERN.fullmatch(decision_focus):
        raise ValueError("--decision-focus requires an exact decision claim identifier")
    requested: tuple[str, ...] = ()
    if explicit_paths:
        if not 1 <= len(explicit_paths) <= 32:
            raise ValueError("explicit review paths require 1..32 paths")
        requested = tuple(_normalize_path(path) for path in explicit_paths)
        if len(set(requested)) != len(requested):
            raise ValueError("explicit review paths must be distinct")
        if any(not is_repository_file_path(path) for path in requested):
            raise ValueError("explicit review paths must be repository-relative file paths")
    explicit_scope = bool(requested)
    if source_symbol is not None and source_path is None:
        raise ValueError("--source-symbol requires --source-path")
    if source_path is not None:
        source_path = _normalize_path(source_path)
        if not is_repository_file_path(source_path) or not source_path.endswith(".py"):
            raise ValueError("--source-path requires a repository-relative .py file")
    _validate_ref_text(base_ref)
    _validate_ref_text(ref)
    repo_dir = Path(repo).expanduser().resolve()
    if not repo_dir.is_dir():
        raise ValueError(f"repository directory not found: {repo_dir}")
    root = _checkout_root(repo_dir)
    base_tip_sha = _resolve_commit(root, base_ref)
    sha = _resolve_commit(root, ref)
    base_sha = _unique_pr_merge_base(root, base_tip_sha, sha) if pr_merge_base else base_tip_sha
    label, label_source = _repository_label(root, repository)

    # The opt-in overlay must be the actual checkout at the selected target
    # commit, not a guessed uncommitted extension of a historical tree.
    target_worktree = inspect_worktree_context(root, sha) if include_worktree else None
    if include_worktree and not target_worktree["head_matches_indexed_ref"]:
        raise ValueError("--include-worktree requires --ref to resolve to current HEAD")

    # Both committed diff operands are commit trees. Git does not read the worktree or execute
    # external diff/text conversion; no rename or semantic inference is made.
    diff = _git(
        root, *(["--literal-pathspecs"] if requested else []),
        "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
        "--ignore-submodules=all", "--name-only", "-z", base_sha, sha,
        *(["--", *requested] if requested else ["--"]),
    )
    if diff.returncode:
        raise ValueError("cannot list changed paths between the two committed revisions")
    raw_paths = sorted({path for path in diff.stdout.split("\x00") if path})
    paths = [
        path for path in raw_paths
        if "\ufffd" not in path and is_repository_file_path(path)
    ]
    unrepresentable_count = len(raw_paths) - len(paths)
    committed_changed_paths = frozenset(paths)
    # Keep uncommitted bytes OUT of the index. Reuse the guarded Git worktree
    # reader (filters/hooks/fsmonitor disabled) for names only. This includes
    # staged, unstaged and untracked paths, never their source contents.
    raw_working_paths: list[str] = []
    working_paths: list[str] = []
    selection_order = ["committed"]
    if include_worktree:
        working_changes = changed_paths_since_indexed_ref(
            root, sha, path_filter=requested or None)
        raw_working_paths = sorted(working_changes["paths"])

        def _representable(path: str) -> bool:
            return (
                "\ufffd" not in path
                and not any(0xD800 <= ord(char) <= 0xDFFF for char in path)
                and is_repository_file_path(path)
            )

        # Context is allocated to the pending work an agent is most likely
        # reviewing: staged intent, then unstaged tracked edits, then new
        # untracked files. Alphabetical order alone lets incidental untracked
        # artifacts (caches, generated output) consume every slot.
        ordered_working = [
            path
            for change_class in ("staged", "unstaged", "untracked")
            for path in sorted(working_changes[change_class])
            if _representable(path)
        ]
        working_paths = list(dict.fromkeys(ordered_working))
        selection_order = ["committed", "staged", "unstaged", "untracked"]
        # Fail if HEAD moved during the two reads; otherwise changes from a
        # later commit might be mislabelled as staged/unstaged work.
        if inspect_worktree_context(root, sha)["current_head"] != sha:
            raise ValueError("HEAD changed during --include-worktree inspection; retry")
    working_changed_paths = frozenset(working_paths)
    combined_changed_paths = committed_changed_paths | working_changed_paths
    not_found_requested: list[str] = []
    unchanged_requested: list[str] = []
    ignored_requested: list[str] = []
    if explicit_scope:
        # A requested path that exists in neither the inspected revisions nor
        # the working tree is NOT "unchanged"; the two mean different things.
        changed = set(combined_changed_paths)
        for path in requested:
            if path in changed:
                continue
            worktree_file = False
            if include_worktree:
                candidate = root / path
                worktree_file = candidate.is_file() or candidate.is_symlink()
            in_commit = (_path_in_commit(root, base_sha, path)
                         or _path_in_commit(root, sha, path))
            if in_commit or (worktree_file and not _path_is_ignored(root, path)):
                unchanged_requested.append(path)
            elif worktree_file:
                ignored_requested.append(path)
            else:
                not_found_requested.append(path)
    if explicit_scope:
        # Requested paths keep their caller order and all receive BASE context;
        # max-paths selection applies only to automatic whole-change scope.
        all_paths = list(requested)
        selected = all_paths
    else:
        all_paths = list(dict.fromkeys([*paths, *working_paths]))
        selected = all_paths[:max_paths]
    working_unrepresentable_count = len(raw_working_paths) - len(working_paths)
    if source_path is not None and source_path not in selected:
        raise ValueError("--source-path must be in the selected review paths; use --path or increase --max-paths")

    clone_dir, database = _cache_paths(root, index_dir, base_sha)
    try:
        with _workspace_read_scope(
            root, base_sha, label, clone_dir, database, refresh,
        ) as (scope, state, build_source):
            outline, impact, worktree_impact, path_results = query_review_projections(
                database, repository=label, target_ref=base_sha,
                paths=tuple(selected), limit=limit, depth=depth,
                committed_changed_paths=committed_changed_paths,
                working_changed_paths=working_changed_paths if include_worktree else None,
                include_candidates=include_candidates, _read_scope=scope,
            )
            focused_decision = (query_decision_review_focus(
                database, repository=label, target_ref=base_sha,
                decision_id=decision_focus, limit=limit,
                committed_changed_paths=committed_changed_paths,
                working_changed_paths=working_changed_paths if include_worktree else None,
                _read_scope=scope,
            ) if decision_focus is not None else None)
        # The overlap operands are the committed diff and, only when selected,
        # actual working path names. All projections use the same BASE records.
        committed_overlap = dict(impact["workspace_impact"])
        committed_overlap.pop("workspace_impact_limit", None)
        committed_overlap["source_ref"] = base_sha
        committed_overlap["compared_ref"] = sha
        committed_overlap["note"] = (
            "Path-level overlap of BASE reviewed source fingerprints with "
            "committed changed paths (not worktree changes). A cited file "
            "changing warrants re-inspection, not a stale or invalid claim "
            "verdict. Uncited paths are coverage gaps; absent fingerprints, "
            "mechanical observations and unrepresentable paths are NOT ASSESSED."
        )
        working_overlap = None
        if include_worktree:
            assert worktree_impact is not None
            working_overlap = dict(worktree_impact["workspace_impact"])
            working_overlap.pop("workspace_impact_limit", None)
            working_overlap["source_ref"] = base_sha
            working_overlap["working_source_ref"] = sha
            working_overlap["note"] = (
                "Working-tree path overlap against BASE reviewed source fingerprints. "
                "Includes staged, unstaged and untracked path names only; uncommitted "
                "bytes were NOT indexed. Re-inspect cited sources; no stale-claim "
                "or architectural-violation verdict is established."
            )
        contexts = []
        for path, result in zip(selected, path_results, strict=True):
            context = result["context"]
            relevance = context.pop("workspace_relevance")
            relevance["note"] = (
                ("BASE context and its unanchored relevance candidates are "
                 "compared with committed changed path names, not working-tree "
                 "bytes. Fingerprint overlap flags original sources for "
                 "re-inspection but cannot establish relevance, staleness, "
                 "architectural meaning or changed behavior. Missing links "
                 "remain NOT ASSESSED.") if not include_worktree else
                ("BASE source context and fingerprint overlap flag re-inspection "
                 "candidates, not verified architectural meaning or behavior. "
                 "Combined committed and working-tree path names are included; "
                 "uncommitted bytes were NOT indexed. "
                 "Absent source links remain NOT ASSESSED.")
            )
            context["change_relevance" if include_worktree else "committed_change_relevance"] = relevance
            entry = {
                "path": path, "context": context,
                "claims": result["claims"], "relations": result["relations"],
                "truncated": result["truncated"],
            }
            if include_worktree:
                entry["change_modes"] = [
                    mode for mode, source in (
                        ("committed", committed_changed_paths),
                        ("worktree", working_changed_paths),
                    ) if path in source
                ]
            contexts.append(entry)
    except sqlite3.Error as exc:
        raise ValueError(
            f"cannot read cached baseline index; retry with --refresh: {exc}"
        ) from exc

    omitted = len(all_paths) - len(selected)
    packet = {
        "code": ("SEMANTIC_WORKTREE_REVIEW_CONTEXT" if include_worktree
                 else "SEMANTIC_COMMITTED_REVIEW_CONTEXT"),
        "operation": "review-context", "repository": label,
        "base_ref": base_sha, "target_ref": sha,
        "product_outline": outline["product_outline"],
        "product_claims": outline["claims"],
        "product_relations": outline["relations"],
        "contexts": contexts,
        "committed_evidence_reinspection": committed_overlap,
        "review_scope": {
            "base_ref_requested": base_ref, "target_ref_requested": ref,
            "base_tip_ref": base_tip_sha,
            "comparison_mode": "pr_merge_base" if pr_merge_base else "explicit_commits",
            "merge_base_calculated": pr_merge_base,
            "changed_paths_total": len(raw_paths),
            "changed_paths_with_valid_context": (
                len(combined_changed_paths) if explicit_scope else len(all_paths)
            ),
            "source_overlap_paths_assessed": len(combined_changed_paths),
            "selected_paths": selected, "omitted_path_count": omitted,
            "selection_order": ["explicit_paths"] if explicit_scope else selection_order,
            "unrepresentable_path_count": unrepresentable_count,
            "omitted_path_sample": [] if explicit_scope else all_paths[max_paths:max_paths + 16],
            "per_path_limit": limit, "max_paths": max_paths,
            "max_paths_applied": not explicit_scope,
            "scope_mode": "explicit_paths" if explicit_scope else "automatic",
            "source_intent_revision": base_sha,
            "git_ancestry_assessed": pr_merge_base, "working_changes_indexed": False,
            "source_diff_semantics_assessed": False,
            "architectural_drift_established": False,
            "note": (
                ("Explicit-path scope: only the requested paths were inspected; every "
                 "other committed or working change is NOT_ASSESSED. " if explicit_scope else "")
                + ("PR scope uses the unique Git merge base, not the moving base "
                   "tip; GitHub PR identity and its server file list are not "
                   "verified. " if pr_merge_base else
                   "Two explicit committed trees were compared. ")
                + "Only committed changed path names were compared. Product "
                "intent, evidence fingerprints and per-file contexts are "
                "from the BASE revision. Cited-source overlap marks "
                "re-inspection candidates, not stale knowledge or changed "
                "meaning. Files added at target may have no baseline context; "
                "missing links are NOT ASSESSED. Inspect the actual diff."
            ),
        },
        "truncated": bool(
            outline["truncated"] or impact["truncated"]
            or omitted or unrepresentable_count
            or any(entry["truncated"] for entry in contexts)
        ),
        "source_scope": outline["source_scope"],
        "explicit_limits": [
            *outline["explicit_limits"],
            ("Explicit-path review inspects only the requested paths; every other "
             "committed or working change is NOT_ASSESSED. This is not a complete "
             "PR or worktree review. Changed/unchanged labels cover only the "
             "inspected scope: the committed range, plus the working tree only "
             "with --include-worktree." if explicit_scope else
             "Only the first max-paths changed paths receive BASE context. With "
             "--include-worktree, slots are allocated to committed changes, then "
             "staged, unstaged and untracked paths; paths are sorted within each "
             "group. Omitted paths still contribute to source-overlap inspection."),
            "Source-overlap inspection covers every valid changed path even "
            "when per-path context is omitted; capped record and uncited-path "
            "lists remain truncated. A source overlap is not semantic drift.",
            ("Uncommitted source bytes, rename attribution, GitHub PR identity "
             "and file-list equality, runtime behavior and architectural drift "
             "are not assessed." if include_worktree else
             "Uncommitted changes, rename attribution, GitHub PR identity and "
             "file-list equality, complete Git ancestry, runtime behavior and "
             "architectural drift are not assessed."),
        ],
        "workspace_context": inspect_worktree_context(root, base_sha),
        "workspace_index": {
            "indexed_ref": base_sha, "ref_requested": base_ref,
            "repository": label, "repository_identity_source": label_source,
            "repository_label_verified": False,
            "index_path": str(database), "index_state": state,
            "build_source": build_source,
            **_index_provenance(state, scope.stored_build_source),
            # Identifies the verified bounded BASE snapshot, not the whole Git tree.
            "snapshot_digest": scope.snapshot_digest,
            "equivalent_operations": ["product-outline", "context-for", "workspace-impact"],
        },
        "semantic_truth_established": False, "action_authorized": False,
    }
    if focused_decision is not None:
        packet["decision_focus"] = focused_decision
        packet["review_scope"]["decision_focus_id"] = decision_focus
        packet["explicit_limits"].extend(focused_decision["limits"])
        packet["truncated"] = bool(packet["truncated"] or focused_decision["truncated"])
    if include_candidates:
        reconsiderations = build_candidate_reconsiderations(
            root, base_sha, sha, combined_changed_paths, limit=limit,
            explicit_paths=frozenset(requested) if explicit_scope else None,
            unavailable_paths=frozenset([*not_found_requested, *ignored_requested]),
            working_changed_paths=working_changed_paths,
        )
        packet["candidate_reconsiderations"] = reconsiderations
        packet["explicit_limits"].extend(reconsiderations["explicit_limits"])
        packet["truncated"] = bool(
            packet["truncated"] or reconsiderations["truncated"]
        )
    if source_path is not None:
        source_comparison = build_source_review_comparison(
            root, base_sha, sha, source_path, limit=limit, symbol=source_symbol,
        )
        packet["source_relationship_comparison"] = source_comparison
        packet["review_scope"]["source_relationship_path"] = source_path
        packet["explicit_limits"].extend(source_comparison["limits"])
        packet["truncated"] = bool(packet["truncated"] or source_comparison["truncated"])
    if explicit_scope:
        packet["review_scope"].update({
            "requested_paths": list(requested),
            "changed_requested_paths": sorted(combined_changed_paths),
            "unchanged_requested_paths": unchanged_requested,
            "not_found_requested_paths": not_found_requested,
            "ignored_requested_paths": ignored_requested,
            "other_changes_assessed": False,
        })
        packet["explicit_limits"].append(
            "A requested path that does not identify a file in the inspected "
            "revision(s) or, with --include-worktree, the working tree is listed in "
            "not_found_requested_paths and is not counted as unchanged. A path that "
            "Git ignores and that is absent from the inspected revisions is listed "
            "in ignored_requested_paths; it is outside the review source scope."
        )
    if include_worktree:
        packet["working_evidence_reinspection"] = working_overlap
        packet["review_scope"].update({
            "review_mode": ("explicit_paths_plus_worktree" if explicit_scope
                            else "committed_plus_worktree"),
            "target_checkout_ref": sha,
            "worktree_changed_paths_total": len(raw_working_paths),
            "worktree_representable_path_count": len(working_paths),
            "worktree_unrepresentable_path_count": working_unrepresentable_count,
            "combined_representable_path_count": (
                len(combined_changed_paths) if explicit_scope else len(all_paths)
            ),
            "committed_changed_paths_total": len(raw_paths),
            "changed_paths_total": len(set(raw_paths) | set(raw_working_paths)),
            "unrepresentable_path_count": (
                0 if explicit_scope else
                len(set(raw_paths) | set(raw_working_paths)) - len(all_paths)
            ),
            "working_change_names_only": True,
            "working_changes_indexed": False,
            "working_tree_consumer": "opt_in",
            "note": (
                ("Explicit-path scope: only the requested paths were inspected; every "
                 "other committed or working change is NOT_ASSESSED. " if explicit_scope else "")
                + "Product intent and all context come from BASE committed knowledge. "
                "Review includes committed diff paths plus the local target checkout's "
                "staged, unstaged and untracked names. Per-file context follows "
                "selection_order. Uncommitted contents are "
                "not indexed or returned; behavior and runtime effects are not "
                "assessed. Source-overlap calls for inspection, not a stale verdict."
            ),
        })
        packet["truncated"] = bool(packet["truncated"] or working_unrepresentable_count
                                   or (worktree_impact["truncated"] if working_overlap else False))
        packet["explicit_limits"].append(
            "Opt-in worktree context uses path names only, cannot assess changed file "
            "contents, and requires --ref to equal current HEAD. Committed and worktree "
            "evidence overlaps are separate; shared paths may occur in both."
        )
        target_at_end = inspect_worktree_context(root, sha)
        if not target_at_end["head_matches_indexed_ref"]:
            raise ValueError("HEAD changed during worktree review; retry")
        packet["workspace_context"]["target_checkout_ref"] = sha
        packet["workspace_context"]["target_head_matches"] = True
    if explicit_scope and not include_worktree:
        packet["review_scope"]["review_mode"] = "explicit_paths"
    if source_path is not None:
        packet["review_scope"]["note"] += (
            " The opt-in source comparison reads only committed Python relationships "
            "for the focal path at BASE and TARGET; authored intent remains BASE-only."
        )
    if include_candidates:
        packet["review_scope"]["candidate_source_overlap_assessed"] = True
        packet["explicit_limits"].append(
            "Goal-linked candidate/source overlaps are reinspection prompts only. "
            "Shared authored packs may trigger broad matches; missing links and "
            "unfingerprinted sources remain NOT ASSESSED. Revisit conditions, "
            "feasibility, selection and authorization are not inferred."
        )
    return packet


def build_review_scope_view(packet: dict[str, Any]) -> dict[str, Any]:
    """Project coverage boundaries from an already-produced review packet.

    This is progressive disclosure, not another review or a completeness
    judgment. The full producer, acquisition, limits and selection are unchanged.
    """
    def pick(record: dict, *keys: str) -> dict:
        return {key: record[key] for key in keys}

    def envelope(record: dict) -> dict:
        counts = pick(
            record, "selected_claim_total", "returned_claim_total",
            "omitted_claim_total", "selected_relation_total",
            "returned_relation_total", "omitted_relation_total",
        )
        # Product outline does not supply these IDs. Never invent missing ones.
        for kind in ("claim", "relation"):
            key = f"omitted_{kind}_ids"
            if key in record:
                counts[f"omitted_{kind}_id_sample"] = record[key][:8]
        return counts

    def affected_sample(record: dict) -> list[dict]:
        return [pick(item, "record_type", "id")
                for item in record["affected_records"][:8]]

    def impact(record: dict) -> dict:
        return {
            **pick(record, "changed_path_total", "affected_record_total",
                   "uncited_changed_path_total", "mechanical_overlap_counts"),
            "affected_records_omitted": (
                record["affected_record_total"] - len(record["affected_records"])
            ),
            "uncited_paths_omitted": (
                record["uncited_changed_path_total"] - len(record["uncited_changed_paths"])
            ),
            "affected_record_sample": affected_sample(record),
            "uncited_path_sample": record["uncited_changed_paths"][:8],
        }

    outline = packet["product_outline"]
    contexts = []
    for entry in packet["contexts"]:
        ctx = entry["context"]
        relevance = ctx["change_relevance" if "change_relevance" in ctx
                        else "committed_change_relevance"]
        contexts.append({
            "path": entry["path"],
            "truncated": entry["truncated"],
            "ownership_coverage_status": ctx["ownership"]["coverage_status"],
            "omitted": ctx["omitted"],
            "knowledge_gaps": [pick(gap, "category", "status")
                               for gap in ctx["knowledge_gaps"]],
            "envelope_reference_coverage": envelope(ctx["envelope_reference_coverage"]),
            "relevance_candidates": pick(
                ctx["relevance_candidates"], "status", "total", "omitted",
                "by_category", "returned_by_category", "implemented_capabilities_omitted",
            ),
            "source_reinspection": {
                **pick(relevance, "affected_record_total", "affected_records_omitted",
                       "records_without_fingerprints", "mechanical_records_not_assessed"),
                "affected_record_sample": affected_sample(relevance),
                "relevance_candidates": {
                    **pick(relevance["relevance_candidates"], "affected_record_total",
                           "affected_records_omitted", "records_without_fingerprints",
                           "mechanical_records_not_assessed"),
                    "affected_record_sample": affected_sample(relevance["relevance_candidates"]),
                },
            },
        })
    result = {
        **pick(packet, "operation", "repository", "base_ref", "target_ref",
               "review_scope", "source_scope", "semantic_truth_established",
               "action_authorized"),
        "code": "SEMANTIC_REVIEW_SCOPE_VIEW",
        "view": "scope-only",
        "truncated": packet["truncated"],
        "detail_payload_omitted_by_view": True,
        "workspace_index": pick(
            packet["workspace_index"], "indexed_ref", "repository_identity_source",
            "repository_label_verified", "snapshot_digest",
        ),
        "product_outline": {
            **pick(outline, "total_counts", "omitted_counts", "truncated", "coverage_complete"),
            "envelope_reference_coverage": envelope(outline["envelope_reference_coverage"]),
            "visible_goals": [
                {
                    "claim_id": goal["claim_id"],
                    "omitted": {key: value for key, value in goal.items()
                                if key.endswith("_omitted") and value},
                    "unassessed": [key for key, value in goal.items()
                                   if key.endswith("_not_assessed") and value is True],
                }
                for goal in outline["goals"]
            ],
        },
        "contexts": contexts,
        "committed_evidence_reinspection": impact(packet["committed_evidence_reinspection"]),
        "working_evidence_reinspection": None,
        "decision_focus": None,
        "candidate_reconsiderations": None,
        "source_relationship_comparison": None,
        "explicit_limits": [
            *packet["explicit_limits"],
            "Scope-only view omits detailed claims, relations, observation routes, "
            "source comparisons and notes by design; truncated describes the full "
            "producer packet, not the intentional omissions of this view.",
            "A null optional projection means it was not requested. Zero omissions "
            "or zero matching records do not establish semantic coverage.",
            "Locator samples contain at most eight entries from the full producer's "
            "returned lists or its own bounded omitted-ID samples. They are not "
            "complete even when producer omission counts are zero.",
            "Remove --scope-only for the full evidence; preserve exact BASE/TARGET, "
            "scope options and snapshot identity when comparing. Working-path "
            "observations can change even at the same commit.",
            "Within supported bounds, increasing --limit (maximum 100) or "
            "--max-paths (maximum 32 for automatic scope) may recover records or "
            "path contexts. Explicit --path changes the inspected scope. "
            "Inspect original sources for remaining or unassessed evidence.",
            "This view reduces returned detail, not acquisition work. It does "
            "not select the next inquiry or establish review completion.",
        ],
    }
    if "working_evidence_reinspection" in packet:
        result["working_evidence_reinspection"] = impact(packet["working_evidence_reinspection"])
    if "decision_focus" in packet:
        focus = packet["decision_focus"]
        focused = {
            "decision_id": focus["decision"]["id"],
            **pick(focus, "direct_relation_count", "direct_relations_omitted",
                   "observation_route_count", "observation_routes_omitted",
                   "distinct_routed_observation_count", "truncated"),
        }
        for key in ("committed_source_overlap", "working_source_overlap"):
            overlap = focus[key]
            focused[key] = None if overlap is None else {
                **pick(overlap, "record_count", "affected_record_count",
                       "affected_records_omitted", "without_fingerprints", "mechanical_records"),
                "affected_record_sample": affected_sample(overlap),
            }
        result["decision_focus"] = focused
    if "candidate_reconsiderations" in packet:
        result["candidate_reconsiderations"] = pick(
            packet["candidate_reconsiderations"], "scope", "reference_scope", "counts",
            "coverage_status", "condition_coverage", "semantic_satisfaction", "truncated",
        )
    if "source_relationship_comparison" in packet:
        result["source_relationship_comparison"] = pick(
            packet["source_relationship_comparison"], "path", "symbol", "truncated",
        )
    return result
