"""Rebuildable SQLite index for *versioned*, evidence-bound semantic records.

Git-authored semantic records and exact repository bytes remain authoritative
sources; this database is a local derived index and cannot grant permissions.
Queries expose only explicit edges and preserve uncertainty and history.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import quote

from .knowledge import ID_PATTERN, KnowledgeSnapshot, fingerprint, record_dict, validate_snapshot, SCHEMA_VERSION
from .consequence_standing import consequence_standing
from .knowledge_architecture import (
    context_for, is_repository_file_path, orientation_summary, possibility_ecology,
    product_outline, rules_for, term,
)
from .knowledge_retrieval import (
    assess_current_authored_record, bounded_kind_coverage, capability_opportunity_evolution, claim_evolution, claim_set_evolution, classify_indexed_changes,
    context_workspace_overlap, decision_review_focus, goal_opportunity_evolution, lesson_recall_view, possibility_evolution, search_matches, validate_retrieval_options,
    workspace_source_overlap,
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS snapshots (
  repository TEXT NOT NULL,
  target_ref TEXT NOT NULL,
  digest TEXT NOT NULL,
  source_scope TEXT NOT NULL,
  limits TEXT NOT NULL,
  schema_version INTEGER NOT NULL,
  build_source_at_store TEXT,
  PRIMARY KEY (repository,target_ref)
);
CREATE TABLE IF NOT EXISTS claims (
  repository TEXT NOT NULL,
  target_ref TEXT NOT NULL,
  id TEXT NOT NULL,
  kind TEXT NOT NULL,
  statement TEXT NOT NULL,
  epistemic_status TEXT NOT NULL,
  payload TEXT NOT NULL,
  PRIMARY KEY (repository,target_ref,id),
  FOREIGN KEY (repository,target_ref) REFERENCES snapshots(repository,target_ref)
);
CREATE TABLE IF NOT EXISTS relations (
  repository TEXT NOT NULL,
  target_ref TEXT NOT NULL,
  id TEXT NOT NULL,
  subject TEXT NOT NULL,
  predicate TEXT NOT NULL,
  object TEXT NOT NULL,
  payload TEXT NOT NULL,
  PRIMARY KEY (repository,target_ref,id),
  FOREIGN KEY (repository,target_ref) REFERENCES snapshots(repository,target_ref)
);
CREATE INDEX IF NOT EXISTS claims_kind_idx ON claims(repository,target_ref,kind);
CREATE INDEX IF NOT EXISTS relations_subject_idx ON relations(repository,target_ref,subject);
CREATE INDEX IF NOT EXISTS relations_object_idx ON relations(repository,target_ref,object);
"""


def _dumps(data: object) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def _read_only(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path).expanduser().resolve()
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"semantic knowledge index not found: {path}")
    try:
        conn = sqlite3.connect("file:" + quote(str(path), safe="/:") + "?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        if conn.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
            conn.close()
            raise ValueError("unsupported semantic knowledge index schema version")
        # Keep checksum verification and subsequent query reads on one stable
        # read transaction, even when another process accesses this SQLite file.
        conn.execute("BEGIN")
        return conn
    except sqlite3.Error as exc:
        raise ValueError(f"cannot read semantic knowledge index: {exc}") from exc


BUILD_SOURCES = frozenset({"committed_object_view", "temporary_worktree", "active_checkout"})


def _stored_build_source(snap: sqlite3.Row) -> str | None:
    """The acquisition recorded at first store, or None for a cache that predates the column.

    This is a stored statement. It is outside the content digest, so it is not verified
    by digest validation; it is reported as such and never as a fresh acquisition.
    """
    if "build_source_at_store" not in snap.keys():
        return None
    value = snap["build_source_at_store"]
    return value if value in BUILD_SOURCES else None


def require_external_index_path(db_path: str | Path, source_root: str | Path) -> Path:
    """Refuse an unusable index destination; cheap enough to run before a snapshot build."""
    path = Path(db_path).expanduser().absolute()
    root = Path(source_root).resolve()
    resolved = path.resolve()
    if resolved == root or resolved.is_relative_to(root) or path.is_symlink():
        raise ValueError("index must live outside the target Git checkout")
    if resolved.exists() and not resolved.is_file():
        raise ValueError("semantic knowledge index path is not a regular file")
    return path


def store_snapshot(
    db_path: str | Path, snapshot: KnowledgeSnapshot, *, source_root: str | Path,
    build_source: str | None = None,
) -> dict:
    """Atomically store snapshot, preserving older revisions and refusing drift.

    ``build_source`` records how this write acquired its bytes. It is kept beside the
    snapshot row, not in the content digest: the same committed content acquired by any
    path must keep one identity, so the acquisition path cannot be part of it.
    """
    validate_snapshot(snapshot)
    if build_source is not None and build_source not in BUILD_SOURCES:
        raise ValueError(f"unknown build source: {build_source}")
    path = require_external_index_path(db_path, source_root)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        conn = sqlite3.connect(path)
        # The idempotent write path reuses _snapshot, which reads named fields.
        # Match the read-only connection's row shape without changing SQL.
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys=ON")
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version not in (0, SCHEMA_VERSION):
                raise ValueError("unsupported index version; explicit migration required")
            with conn:
                conn.executescript(_SCHEMA)
                # Additive, nullable column for caches written before it existed. Reads check
                # for it, so no schema-version bump (which would invalidate every warm cache).
                columns = {row[1] for row in conn.execute("PRAGMA table_info(snapshots)")}
                if "build_source_at_store" not in columns:
                    conn.execute("ALTER TABLE snapshots ADD COLUMN build_source_at_store TEXT")
                conn.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
                key = (snapshot.repository, snapshot.target_ref)
                digest = fingerprint(snapshot)
                existing = conn.execute(
                    "SELECT digest FROM snapshots WHERE repository=? AND target_ref=?", key
                ).fetchone()
                if existing and existing[0] != digest:
                    raise ValueError("conflicting content for an already-indexed Git snapshot")
                if existing:
                    _snapshot(conn, *key)  # The stored digest alone does not verify its rows.
                    return {"repository": key[0], "target_ref": key[1], "digest": digest,
                            "claim_count": len(snapshot.claims), "relation_count": len(snapshot.relations),
                            "already_indexed": True, "semantic_truth_established": False}
                conn.execute(
                    "INSERT INTO snapshots (repository,target_ref,digest,source_scope,limits,schema_version,build_source_at_store) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (*key, digest, _dumps(snapshot.source_scope), _dumps(snapshot.limits), SCHEMA_VERSION,
                     build_source),
                )
                conn.executemany(
                    "INSERT INTO claims VALUES (?,?,?,?,?,?,?)",
                    ((*key, v.id, v.kind, v.statement, v.epistemic_status, _dumps(record_dict(v))) for v in snapshot.claims),
                )
                conn.executemany(
                    "INSERT INTO relations VALUES (?,?,?,?,?,?,?)",
                    ((*key, v.id, v.subject, v.predicate, v.object, _dumps(record_dict(v))) for v in snapshot.relations),
                )
                return {"repository": key[0], "target_ref": key[1], "digest": digest,
                        "claim_count": len(snapshot.claims), "relation_count": len(snapshot.relations),
                        "already_indexed": False, "semantic_truth_established": False}
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise ValueError(f"semantic index write failed: {exc}") from exc


def _snapshot_payloads(
    conn: sqlite3.Connection, repository: str, target_ref: str,
) -> tuple[sqlite3.Row, dict[str, list[dict]]]:
    """Read and verify the complete persisted operand once, in digest order."""
    snap = conn.execute(
        "SELECT * FROM snapshots WHERE repository=? AND target_ref=?", (repository, target_ref)
    ).fetchone()
    if snap is None:
        raise ValueError("requested repository/revision has not been indexed; NOT ASSESSED")

    # The SQLite file is a rebuildable cache, not evidence authority. Recheck
    # its stored complete-snapshot checksum before trusting indexed payloads.
    # Preserve original INSERT order: KnowledgeSnapshot tuples can be unsorted.
    key = (repository, target_ref)
    try:
        payloads = {}
        for table, fields in (
            ("claims", ("id", "kind", "statement", "epistemic_status")),
            ("relations", ("id", "subject", "predicate", "object")),
        ):
            records = []
            for row in conn.execute(
                f"SELECT * FROM {table} WHERE repository=? AND target_ref=? ORDER BY rowid",
                key,
            ):
                record = json.loads(row["payload"])
                if not isinstance(record, dict) or any(
                    record.get(field) != row[field] for field in fields
                ):
                    raise ValueError(f"{table} row does not match indexed payload")
                records.append(record)
            payloads[table] = records
        stored = {
            "repository": repository, "target_ref": target_ref,
            "claims": payloads["claims"], "relations": payloads["relations"],
            "source_scope": json.loads(snap["source_scope"]),
            "limits": json.loads(snap["limits"]),
            "schema_version": snap["schema_version"],
            "semantic_truth_established": False, "action_authorized": False,
        }
        actual = hashlib.sha256(_dumps(stored).encode("utf-8")).hexdigest()
    except (sqlite3.Error, TypeError, ValueError, KeyError) as exc:
        raise ValueError(
            "indexed snapshot integrity check failed; rebuild the exact Git "
            "revision (workspace users can retry with --refresh)"
        ) from exc
    if actual != snap["digest"]:
        raise ValueError(
            "indexed snapshot digest mismatch; rebuild the exact Git revision "
            "(workspace users can retry with --refresh)"
        )
    return snap, payloads


def _snapshot(conn: sqlite3.Connection, repository: str, target_ref: str) -> sqlite3.Row:
    """Compatibility metadata view; still verify every stored payload."""
    return _snapshot_payloads(conn, repository, target_ref)[0]


def _verified_snapshot_records(
    conn: sqlite3.Connection, repository: str, target_ref: str,
) -> tuple[sqlite3.Row, dict[str, dict], tuple[dict, ...]]:
    snap, payloads = _snapshot_payloads(conn, repository, target_ref)
    # The checksum uses INSERT order; retrieval historically uses ID order.
    # Consume the already verified records, not a second SQL/JSON read.
    claims = {record["id"]: record for record in sorted(payloads["claims"], key=lambda r: r["id"])}
    relations = tuple(sorted(payloads["relations"], key=lambda r: r["id"]))
    return snap, claims, relations


class _VerifiedRead:
    """One checked, revision-bound operand and its live read transaction.

    Constructing this internal scope always reads and verifies persisted rows.
    Consumers cannot inject decoded records, use it for a different index or
    revision, or use it after closure. This is not a persistent trust cache.
    """

    def __init__(self, db_path: str | Path, repository: str, target_ref: str):
        self._path = Path(db_path).expanduser().resolve()
        self._key = (repository, target_ref)
        self._connection: sqlite3.Connection | None = _read_only(db_path)
        try:
            self._records = _verified_snapshot_records(self._connection, repository, target_ref)
            # This is the digest checked against the records in this read transaction.
            self.snapshot_digest = self._records[0]["digest"]
            # Read in the same verified transaction as the rows, but not digest-covered.
            self.stored_build_source = _stored_build_source(self._records[0])
        except BaseException:
            self.close()
            raise

    def checked(self, db_path: str | Path, repository: str, target_ref: str):
        if self._connection is None:
            raise ValueError("verified snapshot read scope is closed")
        if (Path(db_path).expanduser().resolve() != self._path
                or (repository, target_ref) != self._key):
            raise ValueError("verified snapshot read scope does not match index and revision")
        return self._connection, *self._records

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None


@contextmanager
def _verified_read_scope(
    db_path: str | Path, *, repository: str, target_ref: str,
) -> Iterator[_VerifiedRead]:
    scope = _VerifiedRead(db_path, repository, target_ref)
    try:
        yield scope
    finally:
        scope.close()


@contextmanager
def _read_records(
    db_path: str | Path, repository: str, target_ref: str, *,
    scope: _VerifiedRead | None = None,
) -> Iterator[tuple[sqlite3.Connection, sqlite3.Row, dict[str, dict], tuple[dict, ...]]]:
    if scope is not None:
        if not isinstance(scope, _VerifiedRead):
            raise ValueError("expected an internal verified snapshot read scope")
        yield scope.checked(db_path, repository, target_ref)
        return
    with _verified_read_scope(db_path, repository=repository, target_ref=target_ref) as acquired:
        yield acquired.checked(db_path, repository, target_ref)


def _validate_query_bounds(limit: int, depth: int) -> None:
    if not 1 <= limit <= 250 or not 0 <= depth <= 4:
        raise ValueError("query limit must be 1..250 and depth 0..4")


def _validate_workspace_overlay(
    workspace_changed_paths: frozenset[str] | None,
    workspace_untracked_directory_entries: frozenset[str],
    workspace_untracked_expansion: str,
) -> None:
    if workspace_untracked_expansion not in ("file_paths", "entry_paths"):
        raise ValueError("workspace untracked expansion must be 'file_paths' or 'entry_paths'")
    if workspace_untracked_directory_entries and (
        workspace_changed_paths is None or workspace_untracked_expansion != "entry_paths"
    ):
        raise ValueError("untracked directory entries require workspace changed paths with entry_paths")
    if any(not path.endswith("/") for path in workspace_untracked_directory_entries):
        raise ValueError("untracked directory entries must end with '/'")


def _context_selection(
    claims: dict[str, dict], relations: tuple[dict, ...], *,
    subject: str, limit: int,
    workspace_changed_paths: frozenset[str] | None,
    workspace_untracked_directory_entries: frozenset[str],
    workspace_untracked_expansion: str,
) -> tuple[dict, list[dict], list[dict], bool]:
    """Project one path from a verified operand without changing its records."""
    extra: dict = {}
    extra["context"], selected_claims, selected_relations = context_for(
        claims, relations, path=subject, limit=limit,
    )
    # context_for independently caps each category. The top-level query
    # envelope has a separate global limit, so it may not contain every
    # referenced claim/relation. Prioritize ownership and governing
    # rules before optional historical or verification context.
    ctx = extra["context"]
    ranked = [
        *ctx["ownership"]["components"],
        *(rule["claim_id"] for rule in ctx["architecture_rules"]),
        *ctx["ownership"]["layers"],
        *ctx["ownership"]["bounded_contexts"],
        *(item["claim_id"] for item in ctx["verified_components"]),
        *(item["claim_id"] for name in
          ("contracts", "constraints", "decisions", "alternatives", "history",
           "verification_refs")
          for item in ctx[name]),
    ]
    # Relevance candidates, the capabilities behind them and their route
    # relations come last in both lists, so the global limit cuts them
    # before any record of the context categories.
    candidates = ctx["relevance_candidates"]
    candidate_claim_ids = [
        *(item["claim_id"] for item in candidates["items"]),
        *candidates["route_capability_ids"],
    ]
    ordered_claim_ids = list(dict.fromkeys(
        cid for cid in [*ranked, *selected_claims, *candidate_claim_ids] if cid in claims
    ))
    found_claims = [claims[cid] for cid in ordered_claim_ids]
    relation_id_set = set(selected_relations)
    candidate_relation_ids = set(candidates["route_relation_ids"]) - relation_id_set
    found_relations = [
        *(r for r in relations if r["id"] in relation_id_set),
        *(r for r in relations if r["id"] in candidate_relation_ids),
    ]
    claim_overflow = max(0, len(found_claims) - limit)
    relation_overflow = max(0, len(found_relations) - limit)
    ctx["envelope_reference_coverage"] = {
        "selected_claim_total": len(found_claims),
        "returned_claim_total": min(len(found_claims), limit),
        "omitted_claim_total": claim_overflow,
        "omitted_claim_ids": [c["id"] for c in found_claims[limit:limit + min(limit, 25)]],
        "selected_relation_total": len(found_relations),
        "returned_relation_total": min(len(found_relations), limit),
        "omitted_relation_total": relation_overflow,
        "omitted_relation_ids": [r["id"] for r in found_relations[limit:limit + min(limit, 25)]],
        "note": (
            "Context categories have independent limits. The top-level "
            "claims/relations envelope has a separate global limit; "
            "some category references may lack top-level records. "
            "Inspect original cited sources; omission is NOT clearance."
        ),
    }
    if claim_overflow or relation_overflow:
        ctx["truncated"] = True
        ctx["knowledge_gaps"].append({
            "category": "envelope", "status": "TRUNCATED",
            "note": (
                f"Global envelope limit {limit} omitted {claim_overflow} "
                f"selected claim and {relation_overflow} relation record(s); "
                "category entries may reference omitted records."
            ),
        })
    extra_truncated = ctx["truncated"]
    if workspace_changed_paths is not None:
        extra["context"]["workspace_relevance"] = context_workspace_overlap(
            claims, relations, selected_claim_ids=selected_claims,
            selected_relation_ids=selected_relations,
            changed_paths=workspace_changed_paths, target_path=subject,
            limit=limit, context_truncated=extra["context"]["truncated"],
            candidate_claim_ids=tuple(
                cid for cid in candidate_claim_ids if cid not in set(selected_claims)),
            candidate_relation_ids=tuple(sorted(candidate_relation_ids)),
            untracked_directory_entries=workspace_untracked_directory_entries,
            untracked_expansion=workspace_untracked_expansion,
        )
        relevance = extra["context"]["workspace_relevance"]
        if (relevance["affected_records_omitted"]
                or relevance["relevance_candidates"]["affected_records_omitted"]):
            extra_truncated = True
    return extra["context"], found_claims, found_relations, extra_truncated


_INDEX_EVIDENCE_LIMIT = "Knowledge records are declared/observed at the indexed revision, NOT semantic truth or action authority."


def _impact_selection(
    claims: dict[str, dict], relations: tuple[dict, ...], *,
    workspace_changed_paths: frozenset[str], limit: int,
    workspace_untracked_directory_entries: frozenset[str] = frozenset(),
    workspace_untracked_expansion: str = "file_paths",
) -> tuple[dict, list[dict], list[dict], bool]:
    found_claims, found_relations, overlap = workspace_source_overlap(
        claims, relations, changed_paths=workspace_changed_paths, limit=limit,
        untracked_directory_entries=workspace_untracked_directory_entries,
        untracked_expansion=workspace_untracked_expansion,
    )
    extra_truncated = (
        overlap["affected_record_total"] > limit or overlap["uncited_changed_path_total"] > limit
    )

    return overlap, found_claims, found_relations, extra_truncated


def _outline_selection(
    claims: dict[str, dict], relations: tuple[dict, ...], *, limit: int,
    include_candidates: bool, candidate_changed_paths: frozenset[str] | None,
    focus_goal: str | None = None,
) -> tuple[dict, list[dict], list[dict], bool]:
    outline, selected_ids, relation_ids = product_outline(
        claims, relations, limit=limit, include_candidates=include_candidates,
        candidate_changed_paths=candidate_changed_paths, focus_goal=focus_goal,
    )
    found_claims = [claims[cid] for cid in selected_ids]
    related = set(relation_ids)
    found_relations = [r for r in relations if r["id"] in related]
    claim_omitted = max(0, len(found_claims) - limit)
    relation_omitted = max(0, len(found_relations) - limit)
    outline["envelope_reference_coverage"] = {
        "selected_claim_total": len(found_claims),
        "returned_claim_total": min(len(found_claims), limit),
        "omitted_claim_total": claim_omitted,
        "selected_relation_total": len(found_relations),
        "returned_relation_total": min(len(found_relations), limit),
        "omitted_relation_total": relation_omitted,
        "note": (
            "Outline references omitted from the bounded top-level records are NOT ASSESSED, not absent; "
            "If --limit is below the CLI maximum of 250, increasing it may recover more records; "
            "omissions can remain at the maximum. Consult original sources for remaining omissions."
            if claim_omitted or relation_omitted else
            "Outline references may not appear in the bounded top-level records; consult original sources."
        ),
    }
    extra_truncated = outline["truncated"] or bool(claim_omitted or relation_omitted)

    return outline, found_claims, found_relations, extra_truncated


def _query_envelope(
    snap: sqlite3.Row, *, repository: str, target_ref: str, operation: str,
    found_claims: list[dict], found_relations: list[dict],
    extra: dict, extra_truncated: bool, limit: int,
) -> dict:
    truncated = extra_truncated or len(found_claims) > limit or len(found_relations) > limit
    envelope = {
        "repository": repository, "target_ref": target_ref, "operation": operation,
        "claims": found_claims[:limit], "relations": found_relations[:limit],
        "truncated": truncated, "source_scope": json.loads(snap["source_scope"]),
        "explicit_limits": [*json.loads(snap["limits"]),
                            _INDEX_EVIDENCE_LIMIT],
        "semantic_truth_established": False, "action_authorized": False,
    }
    envelope.update(extra)
    return envelope


def _search_selection(
    claims: dict[str, dict], relations: tuple[dict, ...], *,
    subject: str | None, search_terms: tuple[str, ...] = (),
    query_text: str | None = None, search_kinds: tuple[str, ...] = (),
    include_lesson_context: bool = False,
    limit: int,
) -> tuple[list[dict], dict]:
    found_claims, search_metadata = search_matches(
        claims, subject=subject, search_terms=search_terms,
        query_text=query_text, search_kinds=search_kinds, limit=limit,
        include_lesson_context=include_lesson_context,
    )
    found_claims = [
        lesson_recall_view(claim, claims=claims, relations=relations)
        if claim.get("kind") == "lesson" else claim
        for claim in found_claims
    ]
    if any(claim.get("kind") == "lesson" for claim in found_claims):
        search_metadata["recall_conditions_limit"] = (
            "NOT_RECORDED means the reviewed record states no such condition; it does not show "
            "that none applies. Applicability to the current question is NOT_ESTABLISHED: inspect "
            "the cited source and any counterevidence before using a recalled lesson."
        )
        search_metadata["citing_records_limit"] = (
            "citing_records lists reviewed incident, lesson and observation records at this revision "
            "that link to the lesson (references, learned_from or contradicts). Whether each one "
            "confirms, adapts, narrows or contests the lesson is NOT_ESTABLISHED until it is read, "
            "for example with explain. An empty list does not show that the lesson was never used."
        )
    return found_claims, search_metadata


def _explain_selection(
    claims: dict[str, dict], relations: tuple[dict, ...], *,
    subject: str, require_decision: bool = False,
) -> tuple[list[dict], list[dict]]:
    if subject not in claims:
        raise ValueError("claim id not found in selected revision; NOT ASSESSED")
    if require_decision and claims[subject]["kind"] != "decision":
        raise ValueError("why requires a decision claim; no decision rationale inferred")
    found_claims = [claims[subject]]
    found_relations = [r for r in relations if r["subject"] == subject or r["object"] == subject]
    connected = {r["subject"] for r in found_relations} | {r["object"] for r in found_relations}
    found_claims.extend(claims[k] for k in sorted(connected - {subject}))
    return found_claims, found_relations


def query_knowledge(
    db_path: str | Path, *,
    repository: str, target_ref: str, operation: str,
    subject: str | None = None,
    base_ref: str | None = None, base_db_path: str | Path | None = None,
    limit: int = 50, depth: int = 2,
    complete: bool = False,
    digest: bool = False,
    search_terms: tuple[str, ...] = (), expected_kinds: tuple[str, ...] = (),
    query_text: str | None = None, search_kinds: tuple[str, ...] = (),
    include_lesson_context: bool = False,
    include_candidates: bool = False,
    include_possibility_evolution: bool = False,
    possibility_focus: str | None = None,
    claim_focus: str | None = None,
    claim_set_focus: tuple[str, ...] = (),
    goal_opportunity_focus: str | None = None,
    include_goal_capability_evolution: bool = False,
    capability_opportunity_focus: str | None = None,
    candidate_changed_paths: frozenset[str] | None = None,
    workspace_changed_paths: frozenset[str] | None = None,
    workspace_untracked_directory_entries: frozenset[str] = frozenset(),
    workspace_untracked_expansion: str = "file_paths",
    _read_scope: _VerifiedRead | None = None,
    _base_read_scope: _VerifiedRead | None = None,
) -> dict:
    """Retrieve exact, explicitly declared links; never infer semantic closure.

    history/changes are about *indexed* revisions, NOT automatically proven
    chronological or Git-ancestry relationships. Changes classifies existing
    indexed payload/fingerprint differences without inspecting current source.
    workspace-impact and the optional context-for worktree overlay match
    caller-observed changed paths against indexed source fingerprints only.
    """
    _validate_query_bounds(limit, depth)
    valid = {"search", "explain", "impact", "why", "contradictions", "history", "changes", "snapshot",
             "workspace-impact", "rules-for", "term", "orientation-summary", "product-outline",
             "possibility-ecology", "context-for", "development-context", "continuity-context", "adaptive-context"}
    if operation not in valid:
        raise ValueError(f"unsupported semantic knowledge query: {operation}")
    if complete and operation not in {"continuity-context", "adaptive-context"}:
        raise ValueError("complete is supported only for continuity-context and adaptive-context")
    if digest and (complete or operation != "continuity-context"):
        raise ValueError("digest is supported only for continuity-context, without complete")
    if operation in {"explain", "impact", "why", "history"} and not subject:
        raise ValueError(f"{operation} requires a claim identifier")
    if operation == "rules-for" and not subject:
        raise ValueError("rules-for requires --subject <repository-relative path>")
    if operation == "rules-for" and ("*" in subject or "?" in subject or subject.startswith("/")
                                     or ".." in subject.split("/")):
        raise ValueError("rules-for subject must be one repository-relative file path (no globs)")
    if operation == "context-for" and not subject:
        raise ValueError("context-for requires --subject <repository-relative file path>")
    if operation == "context-for" and not is_repository_file_path(subject):
        raise ValueError("context-for subject must be a repository-relative source path "
                         "(no globs, absolute paths, traversal or trailing slash)")
    if operation == "term" and not subject:
        raise ValueError("term requires --subject <term>")
    if operation == "possibility-ecology" and not subject:
        raise ValueError(
            "possibility-ecology requires --subject <goal, opportunity, capability or source-condition claim id>"
        )
    if include_candidates and operation != "product-outline":
        raise ValueError("candidate opportunities are supported only for product-outline")
    if candidate_changed_paths is not None and (not include_candidates or operation != "product-outline"):
        raise ValueError("candidate changed paths require product-outline with include_candidates")
    if include_possibility_evolution and operation != "changes":
        raise ValueError("possibility evolution requires changes")
    if possibility_focus is not None and not include_possibility_evolution:
        raise ValueError("possibility focus requires possibility evolution")
    if claim_focus is not None and (
        operation != "changes" or not ID_PATTERN.fullmatch(claim_focus)
    ):
        raise ValueError("claim focus requires changes and one exact claim ID")
    if claim_set_focus and (
        operation != "changes" or claim_focus is not None
        or not 1 <= len(claim_set_focus) <= 5
        or len(set(claim_set_focus)) != len(claim_set_focus)
        or any(not isinstance(identifier, str) or not ID_PATTERN.fullmatch(identifier)
               for identifier in claim_set_focus)
    ):
        raise ValueError("claim set focus requires changes and 1..5 distinct exact claim IDs, without claim_focus")
    if goal_opportunity_focus is not None and (
        operation != "changes" or not isinstance(goal_opportunity_focus, str)
        or not ID_PATTERN.fullmatch(goal_opportunity_focus)
    ):
        raise ValueError("goal opportunity focus requires changes and one exact goal ID")
    if include_goal_capability_evolution and goal_opportunity_focus is None:
        raise ValueError("goal capability evolution requires goal opportunity focus")
    if capability_opportunity_focus is not None and (
        operation != "changes" or not isinstance(capability_opportunity_focus, str)
        or not ID_PATTERN.fullmatch(capability_opportunity_focus)
    ):
        raise ValueError("capability opportunity focus requires changes and one exact capability ID")
    if operation == "changes" and not base_ref:
        raise ValueError("changes requires explicit base_ref")
    if base_db_path is not None and operation != "changes":
        raise ValueError("base_db_path is supported only for changes")
    if _base_read_scope is not None and base_db_path is None:
        raise ValueError("separate verified base read scope requires base_db_path")
    if operation == "workspace-impact" and workspace_changed_paths is None:
        raise ValueError("workspace-impact requires workspace changed paths (CLI --repo)")
    if workspace_changed_paths is not None and operation not in {"workspace-impact", "context-for"}:
        raise ValueError("workspace changed paths are supported only for workspace-impact or context-for")
    _validate_workspace_overlay(
        workspace_changed_paths, workspace_untracked_directory_entries, workspace_untracked_expansion,
    )
    validate_retrieval_options(
        operation=operation, subject=subject, search_terms=search_terms,
        expected_kinds=expected_kinds, query_text=query_text,
        search_kinds=search_kinds, include_lesson_context=include_lesson_context,
    )
    with _read_records(db_path, repository, target_ref, scope=_read_scope) as (conn, snap, claims, relations):
        found_claims: list[dict] = []
        found_relations: list[dict] = []
        extra: dict = {}
        extra_truncated = False
        if operation == "snapshot":
            extra["counts"] = {"claims": len(claims), "relations": len(relations)}
            extra["digest"] = snap["digest"]
        elif operation == "search":
            found_claims, search_metadata = _search_selection(
                claims, relations, subject=subject, search_terms=search_terms,
                query_text=query_text, search_kinds=search_kinds, limit=limit,
                include_lesson_context=include_lesson_context,
            )
            extra.update(search_metadata)
        elif operation in {"explain", "why"}:
            assert subject is not None
            found_claims, found_relations = _explain_selection(
                claims, relations, subject=subject, require_decision=operation == "why",
            )
        elif operation == "impact":
            if subject not in claims:
                raise ValueError("claim id not found in selected revision; NOT ASSESSED")
            selected = {subject}
            frontier = {subject}
            for _ in range(depth):
                # One hop per iteration. Do not allow the second direction to
                # traverse vertices added by the first direction in this hop.
                neighbors = (
                    {r["object"] for r in relations if r["subject"] in frontier}
                    | {r["subject"] for r in relations if r["object"] in frontier}
                )
                frontier = neighbors - selected
                selected.update(frontier)
                if not frontier:
                    break
            found_claims = [claims[k] for k in sorted(selected)]
            found_relations = [r for r in relations if r["subject"] in selected and r["object"] in selected]
            extra["impact_limit"] = "Only declared edges are traversed (either direction); paths are CANDIDATES, not causal or transitive proofs."
        elif operation == "contradictions":
            found_relations = [r for r in relations if r["predicate"] == "contradicts" and
                               (not subject or subject in (r["subject"], r["object"]))]
            related = {endpoint for r in found_relations for endpoint in (r["subject"], r["object"])}
            found_claims = [claims[k] for k in sorted(related)]
            extra["contradiction_limit"] = "Only *explicit* contested relations; undetected contradictions may exist."
        elif operation == "history":
            rows = conn.execute(
                "SELECT s.rowid AS indexed_order,s.target_ref AS revision,c.payload AS claim "
                "FROM snapshots s JOIN claims c ON s.repository=c.repository AND s.target_ref=c.target_ref "
                "WHERE s.repository=? AND c.id=? ORDER BY s.rowid", (repository, subject)
            ).fetchall()
            # Historical rows can come from other indexed revisions.
            # Verify each source snapshot before returning its retained claims.
            for revision in {r["revision"] for r in rows} - {target_ref}:
                _snapshot(conn, repository, revision)
            extra["claim_history"] = [
                {"revision": r["revision"], "indexed_order": r["indexed_order"], "claim": json.loads(r["claim"])}
                for r in rows[:limit]
            ]
            extra["history_total_entries"] = len(rows)
            extra_truncated = len(rows) > limit
            extra["history_limit"] = "Indexed order is not proven Git ancestry or chronology."
        elif operation == "changes":
            assert base_ref is not None
            # The original single-index path remains unchanged. A zero-setup
            # caller may instead read a second, exact-revision cached index;
            # neither database is modified or treated as source authority.
            if base_db_path is None:
                if base_ref == target_ref:
                    old_claims, old_edges = claims, relations
                else:
                    _, old_claims, old_edges = _verified_snapshot_records(conn, repository, base_ref)
            else:
                with _read_records(base_db_path, repository, base_ref, scope=_base_read_scope) as (
                    _, _, old_claims, old_edges,
                ):
                    pass
            old_relations = {r["id"]: r for r in old_edges}
            new_relations = {r["id"]: r for r in relations}
            claim_deltas = {
                "added": sorted(claims.keys() - old_claims.keys()),
                "removed": sorted(old_claims.keys() - claims.keys()),
                "changed": sorted(k for k in claims.keys() & old_claims.keys() if claims[k] != old_claims[k]),
            }
            relation_deltas = {
                "added": sorted(new_relations.keys() - old_relations.keys()),
                "removed": sorted(old_relations.keys() - new_relations.keys()),
                "changed": sorted(k for k in new_relations.keys() & old_relations.keys()
                                  if new_relations[k] != old_relations[k]),
            }
            extra_truncated = any(len(items) > limit for changes in (claim_deltas, relation_deltas)
                                  for items in changes.values())
            extra["claim_delta"] = {kind: items[:limit] for kind, items in claim_deltas.items()}
            extra["relation_delta"] = {kind: items[:limit] for kind, items in relation_deltas.items()}
            extra["delta_total_counts"] = {
                "claims": {kind: len(items) for kind, items in claim_deltas.items()},
                "relations": {kind: len(items) for kind, items in relation_deltas.items()},
            }
            claim_details, claim_counts = classify_indexed_changes(old_claims, claims, limit=limit)
            relation_details, relation_counts = classify_indexed_changes(old_relations, new_relations, limit=limit)
            extra["change_classification"] = {
                "claims": claim_details,
                "relations": relation_details,
                "counts": {"claims": claim_counts, "relations": relation_counts},
                "truncated": (
                    claim_counts["changed_total"] > limit or relation_counts["changed_total"] > limit
                ),
                "explicit_limits": [
                    "Raw claim_delta/relation_delta.changed retain their historical full-payload meaning.",
                    "Authored-field and fingerprint classifications are mechanical, not semantic validity.",
                    "Supporting-source entries describe indexed fingerprint/reference differences, not causal impact.",
                    "Unindexed, external or uncited evidence remains NOT ASSESSED; no Git ancestry is inferred.",
                    "Added/removed IDs are raw set differences; renames and replacements are NOT ASSESSED.",
                ],
            }
            if include_possibility_evolution:
                extra["possibility_evolution"] = possibility_evolution(
                    old_claims, claims, old_relations, new_relations, limit=limit,
                    focus=possibility_focus,
                )
                extra_truncated = extra_truncated or extra["possibility_evolution"]["truncated"]
            if claim_focus is not None:
                extra["claim_evolution"] = claim_evolution(
                    old_claims, claims, old_relations, new_relations, limit=limit,
                    focus=claim_focus,
                )
                extra_truncated = extra_truncated or extra["claim_evolution"]["truncated"]
            if claim_set_focus:
                extra["claim_set_evolution"] = claim_set_evolution(
                    old_claims, claims, old_relations, new_relations, limit=limit,
                    focuses=claim_set_focus,
                )
                extra_truncated = extra_truncated or extra["claim_set_evolution"]["truncated"]
            if goal_opportunity_focus is not None:
                extra["goal_opportunity_evolution"] = goal_opportunity_evolution(
                    old_claims, claims, old_relations, new_relations, limit=limit,
                    goal=goal_opportunity_focus,
                    include_capability_evolution=include_goal_capability_evolution,
                )
                extra_truncated = extra_truncated or extra["goal_opportunity_evolution"]["truncated"]
            if capability_opportunity_focus is not None:
                extra["capability_opportunity_evolution"] = capability_opportunity_evolution(
                    old_claims, claims, old_relations, new_relations, limit=limit,
                    capability=capability_opportunity_focus,
                )
                extra_truncated = extra_truncated or extra["capability_opportunity_evolution"]["truncated"]
            extra["comparison_limit"] = "Snapshot set differences only; repository ancestry and semantic effects are NOT established."
        elif operation == "workspace-impact":
            assert workspace_changed_paths is not None
            extra["workspace_impact"], found_claims, found_relations, extra_truncated = _impact_selection(
                claims, relations, limit=limit, workspace_changed_paths=workspace_changed_paths,
                workspace_untracked_directory_entries=workspace_untracked_directory_entries,
                workspace_untracked_expansion=workspace_untracked_expansion,
            )

        elif operation == "rules-for":
            assert subject is not None
            extra["architecture"] = rules_for(claims, relations, path=subject, limit=limit)
            ids = {r["claim_id"] for r in extra["architecture"]["applicable_rules"]}
            for name in ("owning_components", "layers", "bounded_contexts", "tests"):
                ids.update(extra["architecture"][name])
            found_claims = [claims[cid] for cid in sorted(ids) if cid in claims]
            found_relations = [r for r in relations if (
                r["predicate"] in {"belongs_to", "tested_by", "applies_to"}
                and (r["subject"] in ids or r["object"] in ids)
                and r["subject"] in claims and r["object"] in claims
            )]
            extra_truncated = extra["architecture"]["truncated"]
        elif operation == "context-for":
            assert subject is not None
            extra["context"], found_claims, found_relations, extra_truncated = _context_selection(
                claims, relations, subject=subject, limit=limit,
                workspace_changed_paths=workspace_changed_paths,
                workspace_untracked_directory_entries=workspace_untracked_directory_entries,
                workspace_untracked_expansion=workspace_untracked_expansion,
            )
        elif operation == "term":
            assert subject is not None
            extra["term"] = term(claims, relations, name=subject, limit=limit)
            term_ids = set(extra["term"]["matched_claims"]) | set(extra["term"]["synonyms"]) | set(extra["term"]["distinct_from"])
            found_claims = [claims[c] for c in sorted(term_ids) if c in claims]
            found_relations = [r for r in relations if r["predicate"] in {"synonym_of", "distinct_from"}
                               and r["subject"] in term_ids and r["object"] in term_ids]
            extra_truncated = extra["term"]["truncated"]
        elif operation == "development-context":
            from .continuity import development_context
            found_claims, found_relations, extra["development"] = development_context(
                claims, relations, subject, limit,
            )
        elif operation == "continuity-context":
            from .continuity import current_digest, select_context
            if subject is not None:
                raise ValueError("continuity-context does not accept a subject")
            found_claims, found_relations, extra["continuity"] = select_context(claims, relations)
            if digest:
                # Replaces the bare ID list, so a truncated preview starts with statements.
                extra["digest"] = current_digest(found_claims, extra.pop("continuity"))
                # The digest covers every current record, so nothing is cut by the limit.
                found_claims, found_relations = [], []
        elif operation == "adaptive-context":
            from .adaptive_selection import adaptive_inputs
            from .continuity import select_context
            if subject is not None:
                raise ValueError("adaptive-context does not accept a subject")
            found_claims, found_relations, extra["continuity"] = select_context(claims, relations)
            extra["adaptive"] = adaptive_inputs(found_claims, extra["continuity"])
        elif operation == "orientation-summary":
            extra["orientation"] = orientation_summary(claims, relations)
        elif operation == "possibility-ecology":
            assert subject is not None
            extra["possibility_ecology"], ecology_claims, ecology_relations = possibility_ecology(
                claims, relations, subject=subject, limit=limit,
            )
            found_claims = [claims[cid] for cid in ecology_claims if cid in claims]
            related = set(ecology_relations)
            found_relations = [r for r in relations if r["id"] in related]
            extra_truncated = extra["possibility_ecology"]["truncated"]
        elif operation == "product-outline":
            extra["product_outline"], found_claims, found_relations, extra_truncated = _outline_selection(
                claims, relations, limit=limit, include_candidates=include_candidates,
                candidate_changed_paths=candidate_changed_paths, focus_goal=subject,
            )

        if expected_kinds:
            extra["bounded_coverage"] = bounded_kind_coverage(
                found_claims, expected_kinds=expected_kinds, limit=limit,
            )

        envelope_limit = limit
        if complete and operation in {"continuity-context", "adaptive-context"}:
            # Continuity projections need the complete typed record set. The
            # generic 250-record envelope remains the default for ordinary
            # queries; this opt-in path returns exactly the profile's records
            # and reports no omission.
            envelope_limit = max(len(found_claims), len(found_relations), 1)
        return _query_envelope(
            snap, repository=repository, target_ref=target_ref, operation=operation,
            found_claims=found_claims, found_relations=found_relations,
            extra=extra, extra_truncated=extra_truncated, limit=envelope_limit,
        )




@contextmanager
def method_context_reader(
    db_path: str | Path, *, repository: str, target_ref: str,
    _read_scope: _VerifiedRead | None = None,
) -> Iterator[Callable[..., dict]]:
    """Supply the existing method consumer's bounded projections from one checked operand.

    This scope is internal to the caller's single method-context request. The
    store neither selects methods nor interprets trial history. No caller can
    supply unchecked record operands, and there is no persistent query cache.
    """
    with _read_records(db_path, repository, target_ref, scope=_read_scope) as (_, snap, claims, relations):
        active = True

        def read(
            operation: str, subject: str, *,
            workspace_changed_paths: frozenset[str] | None = None,
            workspace_untracked_directory_entries: frozenset[str] = frozenset(),
            workspace_untracked_expansion: str = "file_paths",
        ) -> dict:
            if not active:
                raise ValueError("method context read scope is closed")
            limit = 250
            found_relations: list[dict] = []
            extra_truncated = False
            if operation == "search" and subject in {"lesson:", "decision:method-trial-"}:
                kind = "lesson" if subject == "lesson:" else "decision"
                found_claims, extra = _search_selection(
                    claims, relations, subject=subject, search_kinds=(kind,), limit=limit,
                )
            elif operation == "explain":
                if not subject:
                    raise ValueError("explain requires a claim identifier")
                found_claims, found_relations = _explain_selection(
                    claims, relations, subject=subject,
                )
                extra = {}
            elif operation == "context-for":
                if not subject:
                    raise ValueError("context-for requires --subject <repository-relative file path>")
                if not is_repository_file_path(subject):
                    raise ValueError("context-for subject must be a repository-relative source path "
                                     "(no globs, absolute paths, traversal or trailing slash)")
                _validate_workspace_overlay(
                    workspace_changed_paths, workspace_untracked_directory_entries,
                    workspace_untracked_expansion,
                )
                context, found_claims, found_relations, extra_truncated = _context_selection(
                    claims, relations, subject=subject, limit=limit,
                    workspace_changed_paths=workspace_changed_paths,
                    workspace_untracked_directory_entries=workspace_untracked_directory_entries,
                    workspace_untracked_expansion=workspace_untracked_expansion,
                )
                extra = {"context": context}
            else:
                raise ValueError("unsupported method context projection")
            return _query_envelope(
                snap, repository=repository, target_ref=target_ref, operation=operation,
                found_claims=found_claims, found_relations=found_relations,
                extra=extra, extra_truncated=extra_truncated, limit=limit,
            )

        try:
            yield read
        finally:
            active = False


def query_review_projections(
    db_path: str | Path, *, repository: str, target_ref: str,
    paths: tuple[str, ...], limit: int, depth: int,
    committed_changed_paths: frozenset[str],
    working_changed_paths: frozenset[str] | None = None,
    include_candidates: bool = False,
    _read_scope: _VerifiedRead | None = None,
) -> tuple[dict, dict, dict | None, list[dict]]:
    """Compose existing review projections on one checked BASE read operand.

    The review caller owns source identity, selection, changed-path observation
    and assembly. No uncommitted bytes, persistent cache or new inference.
    """
    if not 1 <= limit <= 100 or not 0 <= depth <= 4:
        raise ValueError("review projections require limit 1..100 and depth 0..4")
    if len(paths) > 32 or len(set(paths)) != len(paths):
        raise ValueError("review projections require at most 32 distinct paths")
    if any(not is_repository_file_path(path) for path in paths):
        raise ValueError("review projections require repository-relative file paths")
    combined = committed_changed_paths | (working_changed_paths or frozenset())
    with _read_records(db_path, repository, target_ref, scope=_read_scope) as (_, snap, claims, relations):

        def envelope(operation: str, field: str, selection: tuple[dict, list[dict], list[dict], bool]) -> dict:
            projection, found_claims, found_relations, truncated = selection
            return _query_envelope(
                snap, repository=repository, target_ref=target_ref, operation=operation,
                found_claims=found_claims, found_relations=found_relations,
                extra={field: projection}, extra_truncated=truncated, limit=limit,
            )

        outline = envelope("product-outline", "product_outline", _outline_selection(
            claims, relations, limit=limit, include_candidates=include_candidates,
            candidate_changed_paths=combined if include_candidates else None,
        ))
        impact = envelope("workspace-impact", "workspace_impact", _impact_selection(
            claims, relations, workspace_changed_paths=committed_changed_paths, limit=limit,
        ))
        working = None
        if working_changed_paths is not None:
            working = envelope("workspace-impact", "workspace_impact", _impact_selection(
                claims, relations, workspace_changed_paths=working_changed_paths, limit=limit,
            ))
        contexts = [
            envelope("context-for", "context", _context_selection(
                claims, relations, subject=path, limit=limit,
                workspace_changed_paths=combined,
                workspace_untracked_directory_entries=frozenset(),
                workspace_untracked_expansion="file_paths",
            ))
            for path in paths
        ]
        return outline, impact, working, contexts


def query_decision_review_focus(
    db_path: str | Path, *, repository: str, target_ref: str,
    decision_id: str, committed_changed_paths: frozenset[str],
    working_changed_paths: frozenset[str] | None = None, limit: int = 25,
    _read_scope: _VerifiedRead | None = None,
) -> dict:
    """Project an explicit decision on the current verified BASE review operand."""
    with _read_records(db_path, repository, target_ref, scope=_read_scope) as (_, _, claims, relations):
        return decision_review_focus(
            claims, relations, decision_id=decision_id, limit=limit,
            committed_changed_paths=committed_changed_paths,
            working_changed_paths=working_changed_paths,
        )


def query_context_paths(
    db_path: str | Path, *, repository: str, target_ref: str,
    paths: tuple[str, ...], limit: int = 50, depth: int = 2,
    search_terms: tuple[str, ...] = (), expected_kinds: tuple[str, ...] = (),
    workspace_changed_paths: frozenset[str] | None = None,
    workspace_untracked_directory_entries: frozenset[str] = frozenset(),
    workspace_untracked_expansion: str = "file_paths",
    _read_scope: _VerifiedRead | None = None,
) -> dict:
    """Compose existing source-pinned context-for responses for 2..8 files.

    One verified snapshot operand is shared across all paths in a read transaction.
    No new inference or cross-file ownership is made: each file retains its own
    coverage, caveats and truncation. Top-level claims/relations deduplicate only
    the already-bounded per-file results, without claiming global completeness.
    """
    if not 2 <= len(paths) <= 8:
        raise ValueError("context-for --path requires 2..8 repository-relative source paths")
    if len(set(paths)) != len(paths):
        raise ValueError("context-for --path values must be distinct")
    if any(not is_repository_file_path(path) for path in paths):
        raise ValueError("context-for --path requires valid repository-relative source paths")

    contexts: list[dict] = []
    unique_claims: dict[str, dict] = {}
    unique_relations: dict[str, dict] = {}
    encountered: dict[str, list[str]] = {}
    any_truncated = False
    _validate_query_bounds(limit, depth)
    _validate_workspace_overlay(
        workspace_changed_paths, workspace_untracked_directory_entries, workspace_untracked_expansion,
    )
    validate_retrieval_options(
        operation="context-for", subject=paths[0], search_terms=search_terms,
        expected_kinds=expected_kinds,
    )
    with _read_records(db_path, repository, target_ref, scope=_read_scope) as (_, snap, claims, relations):
        for path in paths:
            context, selected_claims, selected_relations, selection_truncated = _context_selection(
                claims, relations, subject=path, limit=limit,
                workspace_changed_paths=workspace_changed_paths,
                workspace_untracked_directory_entries=workspace_untracked_directory_entries,
                workspace_untracked_expansion=workspace_untracked_expansion,
            )
            truncated = selection_truncated or len(selected_claims) > limit or len(selected_relations) > limit
            selected_claims = selected_claims[:limit]
            selected_relations = selected_relations[:limit]
            claim_ids = [record["id"] for record in selected_claims]
            relation_ids = [record["id"] for record in selected_relations]
            contexts.append({
                "path": path, "context": context,
                "claim_ids": claim_ids, "relation_ids": relation_ids,
                "truncated": truncated,
            })
            any_truncated |= truncated
            for record in selected_claims:
                unique_claims[record["id"]] = record
                encountered.setdefault(record["id"], []).append(path)
            for record in selected_relations:
                unique_relations[record["id"]] = record

    return {
        "repository": repository, "target_ref": target_ref,
        "operation": "context-for", "paths": list(paths),
        "contexts": contexts,
        "claims": [unique_claims[cid] for cid in sorted(unique_claims)],
        "relations": [unique_relations[rid] for rid in sorted(unique_relations)],
        "multi_file_context": {
            "path_count": len(paths), "per_path_limit": limit,
            "maximum_returned_claims": len(paths) * limit,
            "maximum_returned_relations": len(paths) * limit,
            "returned_unique_claim_count": len(unique_claims),
            "returned_unique_relation_count": len(unique_relations),
            "shared_claim_ids": sorted(cid for cid, sources in encountered.items()
                                      if len(sources) > 1),
            "truncated_paths": [item["path"] for item in contexts if item["truncated"]],
            "coverage_complete": False,
            "note": (
                "Deduplicated returned records only. Each path retains its own "
                "NOT_ASSESSED, epistemic caveats and truncation. A shared record "
                "does not imply a new dependency between the requested files."
            ),
        },
        "truncated": any_truncated, "source_scope": json.loads(snap["source_scope"]),
        "explicit_limits": [
            *json.loads(snap["limits"]), _INDEX_EVIDENCE_LIMIT,
            "Batch bounds apply per path; union records do not establish complete "
            "coverage of the task or relationships across paths.",
        ],
        "semantic_truth_established": False, "action_authorized": False,
    }


def _authored_pack_path(item: dict) -> str | None:
    """The authored knowledge pack a record lives in, as a repository path."""
    source_ref = item.get("source_ref")
    prefix = "file:.sensemaking/knowledge/"
    if (
        isinstance(source_ref, str)
        and source_ref.startswith(prefix)
        and source_ref.endswith(".json")
    ):
        return source_ref[len("file:"):]
    return None


_LINE_ENDING_EXPLAIN_MAX_BYTES = 2_000_000


def _line_ending_explained(
    root: Path, indexed_ref: str, current_ref: str, path: str, recorded: str, actual: str,
) -> bool:
    """Whether a byte mismatch is only a line-ending representation of one unchanged committed blob.

    True only when the committed object at the indexed revision equals the object at the
    current revision (Git says the committed bytes did not change), and both the recorded
    digest and the digest of the bytes read now are digests of that blob's exact bytes or of
    its CRLF form. Anything else, including an edit that no committed form explains, is drift.
    Binary and carriage-return-bearing blobs are compared only as exact bytes.
    """
    from .source_access import committed_file_entries, read_committed_blob

    try:
        # Literal objects: this compares committed object identity, so replacement refs must not
        # redirect the tree lookup at either revision.
        before = committed_file_entries(root, indexed_ref, (path,), literal_objects=True)[path]
        after = committed_file_entries(root, current_ref, (path,), literal_objects=True)[path]
        if (before["status"] != "REGULAR_FILE" or after["status"] != "REGULAR_FILE"
                or before["git_object"] != after["git_object"]):
            return False
        raw = read_committed_blob(
            root, str(before["git_object"]), max_bytes=_LINE_ENDING_EXPLAIN_MAX_BYTES,
        )
    except ValueError:
        return False
    forms = {raw}
    if b"\0" not in raw and b"\r" not in raw and b"\n" in raw:
        forms.add(raw.replace(b"\n", b"\r\n"))
    form_digests = {hashlib.sha256(form).hexdigest() for form in forms}
    return recorded in form_digests and actual in form_digests


def audit_knowledge_sources(
    db_path: str | Path, *,
    repository: str, indexed_ref: str,
    current_repo_root: str | Path, current_ref: str,
    limit: int = 100,
) -> dict:
    """Report source-byte drift between an indexed past revision and clean HEAD.

    A changed byte means evidence should be re-examined; unchanged bytes do
    NOT establish that the asserted policy or architecture remains applicable.
    """
    from .source_access import _source, verified_tracked_sources

    if not 1 <= limit <= 500:
        raise ValueError("audit limit must be between 1 and 500")
    root, tracked = verified_tracked_sources(current_repo_root, current_ref)
    conn = _read_only(db_path)
    try:
        _, authored_claims, authored_relations = _verified_snapshot_records(
            conn, repository, indexed_ref,
        )
        records = [
            ("claim", c) for c in authored_claims.values()
        ] + [
            ("relation", r) for r in authored_relations
        ]
        digests: dict[str, str | None] = {}
        # A byte mismatch whose committed blob is unchanged since the indexed revision
        # is a checkout-representation difference, not source drift (see _line_ending_explained).
        # Keyed by the recorded digest too: records may cite the same path with different digests.
        explained_memo: dict[tuple[str, str], bool] = {}
        representation_explained: set[str] = set()
        # Source currency per claim, excluding the authored pack the record lives
        # in: a pack's own bytes are container provenance, not cited evidence.
        currency: dict[str, dict] = {}
        # A pack is loaded at most once, and only after the original source-byte
        # audit has identified its container as changed/missing. No overlay
        # content is ever indexed or taken as reviewed semantic authority.
        current_packs: dict[str, object] = {}
        authored_details: list[dict] = []
        authored_counts = {
            "authored_fields_changed": 0,
            "authored_fields_unchanged": 0,
            "record_absent_from_original_pack": 0,
            "not_assessed": 0,
        }
        results = []
        # These citations name a historical commit and carry no indexed fingerprint, so an
        # "unchanged" status above says nothing about them.
        commit_pinned_records = 0
        totals = {"unchanged_source_bytes": 0, "source_changed": 0,
                  "source_missing_or_unsafe": 0, "not_assessed": 0}
        for kind, item in records:
            expected = item.get("attributes", {}).get("source_sha256", {})
            if not isinstance(expected, dict) or not expected:
                status = "not_assessed"
                changed: list[str] = []
                missing: list[str] = []
            else:
                changed, missing = [], []
                for path, previous_hash in sorted(expected.items()):
                    if path not in digests:
                        try:
                            digests[path] = hashlib.sha256(_source(root, tracked, path).read_bytes()).hexdigest()
                        except (ValueError, OSError):
                            digests[path] = None
                    actual = digests[path]
                    if actual is None:
                        missing.append(path)
                    elif actual != previous_hash:
                        # A stored digest that is not a string cannot be a line-ending form: drift.
                        explained = False
                        if isinstance(previous_hash, str):
                            memo_key = (path, previous_hash)
                            if memo_key not in explained_memo:
                                explained_memo[memo_key] = _line_ending_explained(
                                    root, indexed_ref, current_ref, path, previous_hash, actual,
                                )
                            explained = explained_memo[memo_key]
                        if explained:
                            representation_explained.add(path)
                        else:
                            changed.append(path)
                status = (
                    "source_missing_or_unsafe" if missing else
                    "source_changed" if changed else "unchanged_source_bytes"
                )
            totals[status] += 1
            if kind == "claim":
                own_pack = _authored_pack_path(item)
                currency[item["id"]] = {
                    "assessed": bool(expected),
                    "changed": [p for p in changed if p != own_pack],
                    "missing": [p for p in missing if p != own_pack],
                }
            result_row = {
                "record_type": kind, "id": item["id"], "source_status": status,
                "changed_sources": changed, "missing_or_unsafe_sources": missing,
            }
            # A changed shared authored JSON pack affects every contained source
            # fingerprint. Disambiguate its individual record fields without
            # weakening the conservative source-status result.
            source_ref = item.get("source_ref", "")
            pack = source_ref[5:] if (
                isinstance(source_ref, str)
                and source_ref.startswith("file:.sensemaking/knowledge/")
                and source_ref.endswith(".json")
            ) else None
            if pack is not None and (pack in changed or pack in missing):
                if pack not in current_packs:
                    try:
                        data = _source(root, tracked, pack).read_bytes()
                        if len(data) > 2_000_000:
                            raise ValueError("oversized current authored pack")
                        current_packs[pack] = json.loads(data.decode("utf-8"))
                    except (ValueError, OSError, UnicodeError):
                        current_packs[pack] = None
                detail = assess_current_authored_record(
                    item, record_type=kind, current_pack=current_packs[pack],
                )
                detail.update({
                    "record_type": kind, "id": item["id"], "authored_pack": pack,
                    "other_changed_sources": [p for p in changed if p != pack],
                    "other_missing_or_unsafe_sources": [p for p in missing if p != pack],
                })
                if detail["record_at_original_path"] is False:
                    authored_counts["record_absent_from_original_pack"] += 1
                elif detail["assessment_status"] != "ASSESSED":
                    authored_counts["not_assessed"] += 1
                elif detail["authored_fields_changed"]:
                    authored_counts["authored_fields_changed"] += 1
                else:
                    authored_counts["authored_fields_unchanged"] += 1
                authored_details.append(detail)
                result_row["authored_record_assessment"] = {
                    "assessment_status": detail["assessment_status"],
                    "authored_fields_changed": detail["authored_fields_changed"],
                    "record_at_original_path": detail["record_at_original_path"],
                    **({"unassessed_reason": detail["unassessed_reason"]}
                       if "unassessed_reason" in detail else {}),
                }
            if any(isinstance(ref, str) and ref.startswith("git:") for ref in item.get("evidence_refs") or ()):
                commit_pinned_records += 1
            if status != "unchanged_source_bytes":
                results.append(result_row)
        return {
            "repository": repository, "indexed_ref": indexed_ref,
            "current_ref": current_ref, "record_count": len(records),
            "source_status_counts": totals,
            "records_with_uncompared_commit_pins": commit_pinned_records,
            # Digest mismatches explained by line endings of an unchanged committed blob; disclosed,
            # not counted as drift.
            "representation_explained_sources": sorted(representation_explained),
            "consequence_standing": consequence_standing(
                authored_claims, authored_relations, currency=currency, limit=limit,
            ),
            "affected_records": results[:limit],
            "authored_record_audit": {
                "assessed_container_record_total": len(authored_details),
                "counts": authored_counts,
                "records": authored_details[:limit],
                "truncated": len(authored_details) > limit,
                "note": (
                    "Comparison of normalized authored fields at the record's "
                    "previous tracked pack path only. Unchanged authored fields "
                    "do NOT establish current semantic validity. A missing record "
                    "may have moved; changed or missing supporting sources still "
                    "require inspection."
                ),
            },
            "truncated": len(results) > limit,
            "explicit_limits": [
                "This compares cited SOURCE BYTES, not semantic validity or Git ancestry.",
                "Citations pinned to a commit (git:SHA:path) are NOT compared, whatever a record's status; use semantic knowledge-recheck.",
                "Unchanged files may contain stale interpretations; unindexed sources are NOT ASSESSED.",
                "Changed source evidence requires inspection, not automatic invalidation.",
                "Record-aware pack assessment is additive; it does not erase conservative byte drift.",
                "A digest that differs only by line-ending representation of an unchanged committed blob is disclosed in representation_explained_sources, not reported as drift.",
            ],
            "semantic_truth_established": False, "action_authorized": False,
        }
    finally:
        conn.close()
