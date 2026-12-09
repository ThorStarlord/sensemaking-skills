"""Optional, agent-owned methodological experience lifecycle over reviewed knowledge.

No semantic method selector, automatic lesson extractor, policy promotion, or
second persistent store. The caller authors a procedure only after real work;
this module makes its provenance and later source-checked reconsideration usable.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Callable, Mapping

from .semantic_architecture.authored_identity import (
    iter_committed_authored_packs, tracked_authored_claim_ids,
)
from .semantic_architecture.knowledge import read_authored_claim, read_authored_relation
from .semantic_architecture.lexical_recall import (
    _FUNCTION_WORDS, _match_content_words, _query_tokens,
)
from .semantic_architecture.source_access import (
    contained_producer_path as _relative,
    producer_git_text as _git,
)

_EPISODE_SLUG = re.compile(r"[a-z0-9][a-z0-9-]{2,70}\Z")
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_DISPOSITIONS = frozenset({"develop", "adapt", "apply", "reject", "no_change"})
_METHOD_CHANGES = frozenset({"develop", "adapt"})
_METHOD_CLAIM_LIMIT = 250
_COMPOSITION_RECORD_LIMIT = 50
_COMPOSITION_LINK_LIMIT = 100


def _nominated_authored_evidence_overlap(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Group literal direct evidence refs, not verified historical sources."""
    memberships: dict[str, list[str]] = {}
    projected: list[str] = []
    unavailable: list[str] = []
    unqualified = 0
    for entry in entries:
        lesson_id = entry["id"]
        candidate = entry["candidate"]
        refs = candidate.get("evidence_refs") if candidate is not None else None
        if not isinstance(refs, list):
            unavailable.append(lesson_id)
            continue
        projected.append(lesson_id)
        seen: set[str] = set()
        for ref in refs:
            if not isinstance(ref, str) or not ref.strip():
                unqualified += 1
                continue
            if ref in seen:
                continue
            seen.add(ref)
            memberships.setdefault(ref, []).append(lesson_id)

    groups = [
        {"evidence_ref": ref, "nominated_lesson_ids": members}
        for ref, members in memberships.items()
        if len(members) >= 2
    ]
    groups.sort(key=lambda group: (-len(group["nominated_lesson_ids"]), group["evidence_ref"]))
    omitted = max(0, len(groups) - _COMPOSITION_RECORD_LIMIT)
    return {
        "source": "VISIBLE_NOMINATED_LESSON_DIRECT_EVIDENCE_REFS",
        "projected_lesson_ids": projected,
        "unavailable_lesson_ids": unavailable,
        "shared_evidence_refs": groups[:_COMPOSITION_RECORD_LIMIT],
        "shared_evidence_ref_count": len(groups),
        "shared_evidence_refs_omitted": omitted,
        "unqualified_reference_count": unqualified,
        "complete_for_nominated_direct_refs": not (unavailable or unqualified or omitted),
        "historical_source_equivalence_established": False,
        "independent_evidence_established": False,
        "limits": [
            "Exact nonempty authored reference strings on nominated lesson claims only; repeated references within one lesson count once.",
            "Members preserve nomination order. Groups are bounded separately from shared related records and direct lesson links.",
            "Different line anchors or other spellings are not normalized; no extra retrieval or historical source-byte comparison.",
            "A shared reference is a navigation cue, not evidence of the same observation, common support, dependence, independent corroboration or joint method use.",
            "Missing nominations or unavailable references are unassessed, not evidence of absence.",
        ],
    }


def _nominated_composition_evidence(entries: list[dict[str, Any]]) -> dict[str, Any]:
    """Group explicit, already-projected method links without inferring composition.

    The same record can be a source for one method and a later related record
    for another. Preserve the direction and actual relation ID of each witness.
    No additional graph traversal, chronological inference or method selection.
    """
    projected = [entry for entry in entries if entry["candidate"] is not None]
    lesson_ids = [entry["id"] for entry in projected]
    lesson_set = set(lesson_ids)
    shared: dict[str, list[dict[str, Any]]] = {}
    direct: dict[tuple[str, str, str], dict[str, Any]] = {}
    unqualified = 0
    for entry in projected:
        lesson_id = entry["id"]
        candidate = entry["candidate"]
        for field, direction in (
            ("source_records", "OUTGOING_SOURCE"),
            ("later_related_records", "INCOMING_LATER_RELATED"),
        ):
            for row in candidate[field]:
                record_id, relation_id = row.get("id"), row.get("relation")
                predicate = row.get("predicate")
                if not all(isinstance(v, str) and v for v in (record_id, relation_id, predicate)):
                    unqualified += 1
                    continue
                witness = {
                    "lesson_id": lesson_id,
                    "direction": direction,
                    "relation_id": relation_id,
                    "predicate": predicate,
                    "record_kind": row.get("kind"),
                    "source_read_status": row.get("source_read_status"),
                    "relation_scope": row.get("relation_scope"),
                    "conceptual_relation": row.get("conceptual_relation", "NOT_RECORDED"),
                }
                if record_id in lesson_set and record_id != lesson_id:
                    subject, obj = (
                        (lesson_id, record_id) if direction == "OUTGOING_SOURCE"
                        else (record_id, lesson_id)
                    )
                    key = (relation_id, subject, obj)
                    link = direct.setdefault(key, {
                        "relation_id": relation_id, "subject": subject,
                        "object": obj, "predicate": predicate, "witnesses": [],
                    })
                    if witness not in link["witnesses"]:
                        link["witnesses"].append(witness)
                elif record_id != lesson_id:
                    witnesses = shared.setdefault(record_id, [])
                    if witness not in witnesses:
                        witnesses.append(witness)

    groups = []
    for record_id, witnesses in shared.items():
        members = {w["lesson_id"] for w in witnesses}
        if len(members) < 2:
            continue
        groups.append({
            "record_id": record_id,
            "nominated_lesson_ids": [identifier for identifier in lesson_ids if identifier in members],
            "links": witnesses[:_COMPOSITION_LINK_LIMIT],
            "link_count": len(witnesses),
            "links_omitted": max(0, len(witnesses) - _COMPOSITION_LINK_LIMIT),
        })
    groups.sort(key=lambda group: (-len(group["nominated_lesson_ids"]), group["record_id"]))
    direct_links = [direct[key] for key in sorted(direct)]
    visible_groups = groups[:_COMPOSITION_RECORD_LIMIT]
    incomplete = [entry["id"] for entry in entries if entry["status"] != "PROJECTED"]
    truncated = (
        len(groups) > _COMPOSITION_RECORD_LIMIT
        or len(direct_links) > _COMPOSITION_RECORD_LIMIT
        or any(group["links_omitted"] for group in visible_groups)
    )
    return {
        "source": "VISIBLE_NOMINATED_METHOD_RECORDS",
        "authored_evidence_overlap": _nominated_authored_evidence_overlap(entries),
        "projected_lesson_ids": lesson_ids,
        "incomplete_lesson_ids": incomplete,
        "shared_records": visible_groups,
        "shared_record_count": len(groups),
        "shared_records_omitted": max(0, len(groups) - _COMPOSITION_RECORD_LIMIT),
        "direct_lesson_links": direct_links[:_COMPOSITION_RECORD_LIMIT],
        "direct_lesson_link_count": len(direct_links),
        "direct_lesson_links_omitted": max(0, len(direct_links) - _COMPOSITION_RECORD_LIMIT),
        "unqualified_link_count": unqualified,
        "projection_truncated": bool(truncated),
        "complete_for_visible_projected_records": not (incomplete or truncated or unqualified),
        "composition_effect_established": False,
        "applicability_established": False,
        "composition_selected": False,
        "action_authorized": False,
        "limits": [
            "Group exact related record IDs visible under at least two nominated methods; direct links between projected nominated lessons are separate.",
            "Directions reflect authored relation endpoints and existing source/later projections, not chronology or causal influence.",
            "Witnesses preserve projected relation IDs and source-read status, not every edge in the full knowledge graph.",
            "Counts apply only to visible projected records before this display bound; incomplete nominations, projection omissions and unqualified links are disclosed.",
            "A shared record or direct link does not establish joint use, complementarity, interference, applicability or method effect; no visible link is not proof of absence.",
        ],
    }


def validate_method_request(question: str, limit: int) -> tuple[str, ...]:
    """Validate a method-context request before any index is acquired; return content words.

    A rejected question must not leave a cache behind, so callers run this before
    selecting or building an index.
    """
    if not isinstance(question, str) or len(question) > 300 or any(ord(c) < 32 for c in question):
        raise ValueError("question must be one line of at most 300 characters")
    tokens = _query_tokens(question)
    if not 1 <= len(tokens) <= 24:
        raise ValueError("question must have 1..24 distinct words of length 2+")
    if not 1 <= limit <= 25:
        raise ValueError("method context limit must be 1..25")
    content_words = tuple(w for w in tokens if w not in _FUNCTION_WORDS)
    if not content_words:
        raise ValueError("question must contain a decision-relevant content word")
    return content_words


def method_context(
    question: str, initial: Mapping[str, Any],
    explain: Callable[[str], Mapping[str, Any]], *, limit: int = 8,
    path_contexts: Mapping[str, Mapping[str, Any]] | None = None,
    nominated_explanations: Mapping[str, Mapping[str, Any] | None] | None = None,
) -> dict[str, Any]:
    """Compose reviewed lesson discovery and optional exact nominated context.

    The question is used for literal lexical relevance only. Procedure
    applicability, lessons learned, causation and authority stay agent-owned.
    """
    content_words = validate_method_request(question, limit)

    # Context-for carries explicit source/ownership routes. Evidence references
    # are provenance, not file ownership or proof that a method applies.
    path_contexts = path_contexts or {}
    context_history: dict[str, set[str]] = {}
    path_disclosures: list[dict[str, Any]] = []
    for path, envelope in path_contexts.items():
        ctx = envelope.get("context", {})
        for item in ctx.get("history", []):
            if item.get("kind") == "lesson":
                context_history.setdefault(item["claim_id"], set()).add(path)
        path_disclosures.append({
            "path": path,
            "coverage_status": ctx.get("ownership", {}).get("coverage_status", "NOT_ASSESSED"),
            "context_truncated": bool(ctx.get("truncated", False) or envelope.get("truncated", False)),
            "knowledge_gaps": ctx.get("knowledge_gaps", []),
            "source_ref": envelope.get("target_ref"),
        })

    def match_candidate(
        claim: Mapping[str, Any], attributes: Mapping[str, Any], procedure: str,
    ) -> tuple[tuple[str, ...], list[dict]]:
        name = claim["id"].casefold().partition(":")[2]
        text = " ".join(str(part) for part in (
            claim.get("statement", ""), procedure, attributes.get("scope", ""),
            attributes.get("conditions", ""), attributes.get("revisit_when", ""),
        )).casefold()
        matched = _match_content_words(content_words, name, text)
        authored_sources = {ref[5:] for ref in claim.get("evidence_refs", [])
                           if isinstance(ref, str) and ref.startswith("file:")}
        routes: list[dict] = []
        for path in path_contexts:
            reasons = []
            if path in authored_sources or path == claim.get("authority_ref"):
                reasons.append("AUTHORED_SOURCE_REF")
            if path in context_history.get(claim["id"], set()):
                reasons.append("REVIEWED_CONTEXT_HISTORY")
            if reasons:
                routes.append({"path": path, "routes": reasons})
        return matched, routes

    ranked: list[tuple[int, int, int, str, dict, tuple[str, ...], list[dict]]] = []
    for claim in initial.get("claims", []):
        if claim.get("kind") != "lesson":
            continue
        attributes = claim.get("attributes") or {}
        procedure = attributes.get("method")
        if not isinstance(procedure, str) or not procedure.strip():
            continue
        matched, routes = match_candidate(claim, attributes, procedure)
        if matched or routes:
            ranked.append((
                -len(routes), -len(matched), -sum(map(len, matched)),
                claim["id"], claim, matched, routes,
            ))
    ranked.sort(key=lambda item: (item[0], item[1], item[2], item[3]))

    def project_lesson(
        identifier: str, claim: Mapping[str, Any], matched: tuple[str, ...],
        routes: list[dict], neighbors: Mapping[str, Any], *,
        has_authored_method: bool = True,
    ) -> dict[str, Any]:
        linked = claim.get("citing_records") or []
        indexed = {record.get("id"): record for record in neighbors.get("claims", [])}
        history = []
        seen = set()
        for item in linked:
            source = indexed.get(item.get("id"))
            history.append({
                **item,
                "record": {
                    "statement": source.get("statement"),
                    "epistemic_status": source.get("epistemic_status"),
                    "authority_ref": source.get("authority_ref"),
                    "evidence_refs": source.get("evidence_refs", []),
                    "attributes": source.get("attributes", {}),
                } if source else None,
                "source_read_status": "INDEXED_RECORD" if source else "NOT_ASSESSED",
            })
            seen.add(item.get("id"))
        # A later decision can show how a method was actually used or rejected.
        # A closing method-trial observation can show the result obtained when
        # the lesson informed a predecision trial. Generic context history stays
        # limited to incident/lesson/observation; the method consumer adds these
        # linked later records explicitly.
        for relation in neighbors.get("relations", []):
            if (relation.get("object") != identifier
                    or relation.get("predicate") not in {"references", "learned_from", "contradicts"}):
                continue
            subject = relation.get("subject")
            source = indexed.get(subject)
            if not source:
                continue
            kind = source.get("kind")
            conceptual = (relation.get("attributes") or {}).get("conceptual_relation")
            if kind == "decision":
                pass
            elif kind == "observation" and conceptual == "trial_result_for":
                pass
            else:
                continue
            if subject in seen:
                for item in history:
                    if item.get("id") != subject:
                        continue
                    if not item.get("conceptual_relation"):
                        item["conceptual_relation"] = (
                            conceptual if isinstance(conceptual, str)
                            else "NOT_RECORDED"
                        )
                    if not item.get("relation"):
                        item["relation"] = relation.get("id")
                    break
                continue
            scope = (relation.get("attributes") or {}).get("scope")
            history.append({
                "id": subject,
                "kind": kind,
                "conceptual_relation": (
                    conceptual if isinstance(conceptual, str) else "NOT_RECORDED"
                ),
                "predicate": relation.get("predicate"),
                "relation": relation.get("id"),
                "relation_scope": scope if scope not in (None, "", []) else "NOT_RECORDED",
                "record": {
                    "statement": source.get("statement"),
                    "epistemic_status": source.get("epistemic_status"),
                    "authority_ref": source.get("authority_ref"),
                    "evidence_refs": source.get("evidence_refs", []),
                    "attributes": source.get("attributes", {}),
                },
                "source_read_status": "INDEXED_RECORD",
            })
            seen.add(subject)
        # The lesson's own derivation is outgoing. learned_from can name any
        # authored source; references contributes a source only when it names
        # an observation or prior lesson. Generic citing_records is
        # incoming-only, so surface that derivation separately instead of
        # pretending the later-record set is the whole provenance.
        source_records = []
        seen_sources = set()
        for relation in neighbors.get("relations", []):
            predicate = relation.get("predicate")
            if (relation.get("subject") != identifier
                    or predicate not in {"learned_from", "references"}):
                continue
            target = relation.get("object")
            if (not isinstance(target, str) or not target
                    or target == identifier or target in seen_sources):
                continue
            source = indexed.get(target)
            kind = (source or {}).get("kind") or target.split(":", 1)[0] or "UNKNOWN"
            if predicate == "references" and kind not in {"observation", "lesson"}:
                continue
            scope = (relation.get("attributes") or {}).get("scope")
            source_records.append({
                "id": target,
                "kind": kind,
                "predicate": relation.get("predicate"),
                "relation": relation.get("id"),
                "relation_scope": scope if scope not in (None, "", []) else "NOT_RECORDED",
                "record": {
                    "statement": source.get("statement"),
                    "epistemic_status": source.get("epistemic_status"),
                    "authority_ref": source.get("authority_ref"),
                    "evidence_refs": source.get("evidence_refs", []),
                    "attributes": source.get("attributes", {}),
                } if source else None,
                "source_read_status": "INDEXED_RECORD" if source else "NOT_ASSESSED",
            })
            seen_sources.add(target)
        source_records.sort(key=lambda item: (item["kind"], item["id"]))
        attributes = claim.get("attributes") or {}
        records = [*history, *source_records]
        # Truncation of the one-hop neighborhood means unseen records may exist
        # even when the visible later/source sets are both empty.
        related_records_complete = (
            not neighbors.get("truncated", False)
            and all(item["source_read_status"] == "INDEXED_RECORD" for item in records)
        )
        return {
            "id": identifier,
            "statement": claim.get("statement"),
            **({"procedure": attributes["method"]} if has_authored_method else {}),
            "matched_tokens": list(matched),
            "matched_paths": routes,
            "epistemic_status": claim.get("epistemic_status"),
            "authority_ref": claim.get("authority_ref"),
            "evidence_refs": claim.get("evidence_refs", []),
            "recall_conditions": claim.get("recall_conditions", {}),
            **({"procedure_change": {
                "method_before": attributes.get("method_before") or "NOT_RECORDED",
                "prior_lesson_id": attributes.get("prior_lesson_id") or "NONE",
                "method_disposition": attributes.get("method_disposition") or "NOT_RECORDED",
            }} if has_authored_method else {}),
            "source_records": source_records,
            "later_related_records": history,
            "related_records_complete": related_records_complete,
            "applicability_to_present_task": "NOT_ESTABLISHED",
            **({"present_method_decision": "AGENT_OWNED"} if has_authored_method else {}),
        }

    candidates = [
        project_lesson(identifier, claim, matched, routes, explain(identifier))
        for _, _, _, identifier, claim, matched, routes in ranked[:limit]
    ]
    result: dict[str, Any] = {
        "code": "SEMANTIC_METHOD_CONTEXT",
        "question": question,
        "repository": initial.get("repository"),
        "target_ref": initial.get("target_ref"),
        "workspace_context": initial.get("workspace_context", {}),
        "workspace_index": initial.get("workspace_index", {}),
        "method_candidates": candidates,
        "path_context": path_disclosures,
        "method_candidate_matches": len(ranked),
        "method_candidate_matches_omitted": max(0, len(ranked) - limit),
        "lesson_corpus_returned": len(initial.get("claims", [])),
        "lesson_corpus_total": initial.get("search_hit_total"),
        "lesson_corpus_truncated": bool(initial.get("truncated", False)),
        "source_scope": initial.get("source_scope", []),
        "semantic_truth_established": False,
        "action_authorized": False,
        "explicit_limits": [
            "Methods are explicit authored lesson.attributes.method strings, not inferred from technical lessons.",
            "Candidate discovery uses literal question words or explicit authored evidence/context-for path routes; neither establishes method applicability.",
            "The reviewed lesson corpus is bounded at 250 records. A miss or truncated source is NOT_ASSESSED, not absence.",
            "Later related records are incoming citing records plus directly linked later decisions and method-trial results; source_records are every outgoing learned_from target plus outgoing references to an observation or prior lesson, kept as NOT_ASSESSED when that target is absent from this indexed revision. Other references are not source records. Both are indexed evidence, not verified support/refutation or Git chronology.",
            "related_records_complete is false when the one-hop explain neighborhood is truncated or any listed source/later record is not indexed. An empty list with the flag true means no such indexed record at this revision, not that the method was never used.",
            "Inspect original sources, changed conditions, current authority and counterevidence before selecting a method.",
            "This tool does not choose, adapt, learn, validate or authorize an intellectual procedure.",
        ],
    }
    if nominated_explanations:
        # The workspace caller has fetched exact explain envelopes at the
        # resolved revision. A missing envelope means only that exact indexed
        # lookup failed, not that the procedure or related knowledge is absent.
        corpus = {claim["id"]: claim for claim in initial.get("claims", [])}
        entries = []
        for identifier, neighbors in nominated_explanations.items():
            entry: dict[str, Any] = {
                "id": identifier, "status": "NOT_ASSESSED", "reason": None,
                "candidate": None,
            }
            if neighbors is None:
                entry["reason"] = "EXACT_ID_NOT_FOUND_IN_INDEXED_REVISION"
            else:
                if neighbors.get("target_ref") != initial.get("target_ref"):
                    raise ValueError("nominated method context source revision mismatch")
                exact = next(
                    (c for c in neighbors.get("claims", []) if c.get("id") == identifier), None,
                )
                if exact is None:
                    raise ValueError("nominated method explain omitted the exact subject")
                attributes = exact.get("attributes") or {}
                procedure = attributes.get("method")
                if exact.get("kind") != "lesson":
                    entry["reason"] = "EXACT_SUBJECT_NOT_A_LESSON"
                else:
                    # Prefer full-corpus recall conditions/citing records when
                    # available; exact one-hop enrichment is independent of
                    # corpus membership and remains bounded by its envelope.
                    claim = corpus.get(identifier, exact)
                    if (not isinstance(claim.get("recall_conditions"), Mapping)
                            or not isinstance(claim.get("citing_records"), list)):
                        raise ValueError("nominated lesson recall projection missing")
                    has_method = isinstance(procedure, str) and bool(procedure.strip())
                    matched, routes = match_candidate(claim, attributes, procedure if has_method else "")
                    projected = project_lesson(
                        identifier, claim, matched, routes, neighbors,
                        has_authored_method=has_method,
                    )
                    projection_status = "PROJECTED" if projected["related_records_complete"] else "PARTIAL"
                    if has_method:
                        entry["candidate"] = projected
                        entry["status"] = projection_status
                        if entry["status"] == "PARTIAL":
                            entry["reason"] = "RELATED_RECORDS_INCOMPLETE"
                    else:
                        # The method nomination did not yield a procedure, but
                        # the checked lesson is still substantive knowledge.
                        # Keep it outside discovery and method composition.
                        entry["reason"] = "NO_AUTHORED_METHOD"
                        entry["retained_lesson"] = {
                            **projected,
                            "knowledge_role": "LESSON_WITHOUT_AUTHORED_METHOD",
                            "projection_status": projection_status,
                            "source_ref": claim.get("source_ref"),
                            "authority_kind": claim.get("authority_kind"),
                            "source_sha256": attributes.get("source_sha256", {}),
                        }
            entries.append(entry)
        result["nominated_methods"] = {
            "target_ref": initial.get("target_ref"),
            "source": "EXACT_ID_NOMINATION",
            "requested_ids": list(nominated_explanations),
            "results": entries,
            "composition_evidence": _nominated_composition_evidence(entries),
            "applicability_established": False,
            "composition_selected": False,
            "action_authorized": False,
            "limits": [
                "Exact nominated lesson IDs are reviewed independently of lexical rank and discovery limits.",
                "Match tokens and source paths are descriptive; nomination is not method selection or applicability.",
                "Missing IDs and non-method lessons remain NOT_ASSESSED as methods at this indexed revision, not proof of global absence.",
                "An explicitly nominated lesson without an authored method retains its checked statement, recall conditions and linked evidence in retained_lesson. Its projection status describes bounded knowledge retrieval, not applicability, an inferred procedure or method composition evidence.",
                "A truncated or incomplete exact explain has PARTIAL related evidence; no completeness beyond the bounded source envelope is claimed.",
                "The agent owns interpretation, composition, selection and authority.",
            ],
        }
    return result


def _string(data: Mapping[str, Any], key: str, *, required: bool = True, maximum: int = 2400) -> str:
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > maximum or (required and not value.strip()):
        raise ValueError(f"episode.{key} must be a string of at most {maximum} characters"
                         + (" and nonempty" if required else ""))
    return value.strip()


def _known_claim_ids(root: Path, tracked: set[str]) -> set[str]:
    return tracked_authored_claim_ids(root, tracked)


def _reviewed_claim_kinds(root: Path, source_revision: str) -> dict[str, str]:
    """Reviewed claim id -> kind at the episode's cited revision, not only HEAD."""
    kinds: dict[str, str] = {}
    for data in iter_committed_authored_packs(root, source_revision):
        for record in data.get("claims", []):
            identifier = record.get("id")
            kind = record.get("kind")
            if isinstance(identifier, str) and isinstance(kind, str):
                kinds[identifier] = kind
    return kinds


def record_method_episode(
    repo: Path, episode_path: str, output_path: str, *, draft_only: bool = False,
) -> dict[str, Any]:
    """Create a new uncommitted Git-reviewable pack, never mutate reviewed policy.

    Every semantic assertion comes from the agent-authored, source-attributed
    episode. This is a materialization aid, not verification of that assertion.
    """
    repo = Path(repo).expanduser().resolve()
    root = Path(_git(repo, "rev-parse", "--show-toplevel")).resolve()
    episode_file, episode_relative = _relative(root, episode_path, existing=True)
    output_file, output_relative = _relative(root, output_path, existing=False)
    allowed_parents = (
        (root / ".sensemaking" / "proposals", root / "artifacts" / "history")
        if draft_only else (root / ".sensemaking" / "knowledge",)
    )
    if output_file.parent not in allowed_parents or not output_relative.endswith(".json"):
        if draft_only:
            raise ValueError("draft-only output must be a new .sensemaking/proposals/*.json or artifacts/history/*.json file")
        raise ValueError("output must be a new .sensemaking/knowledge/*.json file")
    if output_file.exists():
        raise ValueError("output already exists; refusing to overwrite a proposal or reviewed record")

    if episode_file.stat().st_size > 131072:
        raise ValueError("episode source exceeds the 128 KiB bounded input limit")
    data = json.loads(episode_file.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("episode input must be a JSON object")
    accepted = {
        "episode_id", "actor", "source_revision", "decision", "disposition",
        "procedure_before", "procedure_after", "observed_result", "scope",
        "conditions", "counterevidence", "revisit_when", "claim_ceiling",
        "evidence_refs", "prior_lesson_id", "decision_ref",
    }
    unknown = set(data) - accepted
    if unknown:
        raise ValueError(f"unknown episode fields: {sorted(unknown)}")
    episode_id = _string(data, "episode_id", maximum=72)
    if not _EPISODE_SLUG.fullmatch(episode_id):
        raise ValueError("episode_id must be a unique lowercase slug (3..71 characters)")
    disposition = _string(data, "disposition", maximum=16)
    if disposition not in _DISPOSITIONS:
        raise ValueError("disposition must be develop, adapt, apply, reject or no_change")
    if disposition == "no_change":
        return {
            "code": "SEMANTIC_METHOD_NO_MODEL_CHANGE",
            "created": False,
            "action_authorized": False,
            "note": "A method change is not warranted; no knowledge artifact was generated.",
        }

    actor = _string(data, "actor", maximum=160)
    source_revision = _string(data, "source_revision", maximum=40)
    if not _COMMIT.fullmatch(source_revision):
        raise ValueError("source_revision must be the exact 40-character source commit SHA")
    if _git(root, "rev-parse", "--verify", "--quiet", f"{source_revision}^{{commit}}") != source_revision:
        raise ValueError("the source_revision is not available as an exact local Git commit")

    decision = _string(data, "decision", maximum=1600)
    procedure_before = _string(data, "procedure_before", required=False)
    procedure_after = _string(data, "procedure_after", required=disposition in _METHOD_CHANGES)
    observed_result = _string(data, "observed_result")
    scope = _string(data, "scope")
    conditions = _string(data, "conditions", required=disposition in _METHOD_CHANGES)
    counterevidence = _string(data, "counterevidence", required=disposition in _METHOD_CHANGES)
    revisit_when = _string(data, "revisit_when", required=disposition in _METHOD_CHANGES)
    ceiling = _string(data, "claim_ceiling")
    previous = _string(data, "prior_lesson_id", required=False, maximum=160)
    decision_ref = _string(data, "decision_ref", required=False, maximum=160)

    if disposition in {"adapt", "apply", "reject"} and not previous:
        raise ValueError("adapt/apply/reject requires prior_lesson_id")
    if previous and not previous.startswith("lesson:"):
        raise ValueError("prior_lesson_id must name a reviewed lesson claim")
    if decision_ref and not decision_ref.startswith("decision:"):
        raise ValueError("decision_ref must name an authored decision claim")
    if disposition in _METHOD_CHANGES:
        if not procedure_before:
            raise ValueError("method development needs an explicit earlier procedure for comparison")
        if procedure_after == procedure_before:
            raise ValueError("no changed procedure was supplied; do not claim adaptation")

    tracked = set(filter(None, _git(root, "ls-files", "-z").split("\0")))
    if episode_relative not in tracked:
        raise ValueError("stage or commit the originating episode file before preparing a reviewed proposal")
    reviewed_kinds = _reviewed_claim_kinds(root, source_revision)
    if previous and reviewed_kinds.get(previous) != "lesson":
        raise ValueError("prior_lesson_id is absent from reviewed knowledge at source_revision")
    if decision_ref and reviewed_kinds.get(decision_ref) != "decision":
        raise ValueError("decision_ref is absent from reviewed knowledge at source_revision")
    raw_evidence = data.get("evidence_refs")
    if (not isinstance(raw_evidence, list) or not 1 <= len(raw_evidence) <= 20
            or any(not isinstance(ref, str) or not ref.startswith("file:") for ref in raw_evidence)):
        raise ValueError("evidence_refs must be a nonempty list of tracked file: paths")
    for reference in raw_evidence:
        _, path = _relative(root, reference[5:], existing=True)
        if path not in tracked:
            raise ValueError(f"evidence file is not staged or committed: {path}")
    references = list(dict.fromkeys(["file:" + episode_relative, *raw_evidence]))
    # The source revision may legitimately precede a task's observed result.
    # Disclose that provenance distinction, without claiming chronology or
    # treating a post-decision outcome source as invalid.
    source_paths = set(filter(None, _git(
        root, "ls-tree", "-r", "-z", "--name-only", source_revision, "--",
    ).split(chr(0))))
    missing_at_source = sorted({ref[5:] for ref in references
                                if ref[5:] not in source_paths})

    observation_id = "observation:method-episode-" + episode_id
    lesson_id = "lesson:conditional-method-" + episode_id
    known_ids = _known_claim_ids(root, tracked)
    # The cited episode revision, committed destination and tracked working
    # bytes have different roles. Reuse the historical projection at HEAD.
    head = _git(root, "rev-parse", "HEAD")
    current_kinds = (
        reviewed_kinds if head == source_revision else _reviewed_claim_kinds(root, head)
    )
    if any(
        identifier in known_ids or identifier in reviewed_kinds or identifier in current_kinds
        for identifier in (observation_id, lesson_id)
    ):
        raise ValueError("method episode identifiers already exist in reviewed knowledge")

    observation = {
        "id": observation_id,
        "kind": "observation",
        "statement": ("Agent-authored method episode: " + observed_result),
        "authority_kind": "document",
        "authority_ref": episode_relative,
        "evidence_refs": references,
        "epistemic_status": "declared",
        "attributes": {
            "actor": actor,
            "source_revision": source_revision,
            "evidence_paths_not_in_source_revision": missing_at_source,
            "decision": decision,
            "method_disposition": disposition,
            "procedure_before": procedure_before or "NOT_RECORDED",
            "procedure_after": procedure_after or "NO_CHANGE_RECORDED",
            "scope": scope,
            "counterevidence": counterevidence or "NOT_ASSESSED",
            "claim_ceiling": ceiling,
            "prior_lesson_id": previous or "NONE",
            "decision_ref": decision_ref or "NONE",
        },
    }
    claims = [observation]
    relations = []
    if previous:
        relations.append({
            "id": "rel:method-episode-" + episode_id + "-references-prior",
            "subject": observation_id,
            "predicate": "references",
            "object": previous,
            "evidence_refs": references,
            "epistemic_status": "declared",
        })
    if decision_ref:
        # A structured decision anchor lets the existing decision/explain and
        # method-context consumers reconstruct the method-decision chain. The
        # relation records attribution, not proof that the method caused the
        # decision.
        relations.append({
            "id": "rel:method-episode-" + episode_id + "-references-decision",
            "subject": observation_id,
            "predicate": "references",
            "object": decision_ref,
            "evidence_refs": references,
            "epistemic_status": "declared",
        })

    if disposition in _METHOD_CHANGES:
        claims.append({
            "id": lesson_id,
            "kind": "lesson",
            "statement": ("Conditional method candidate from episode " + episode_id +
                          ": " + procedure_after),
            "authority_kind": "document",
            "authority_ref": episode_relative,
            "evidence_refs": references,
            "epistemic_status": "declared",
            "attributes": {
                "method": procedure_after,
                "method_before": procedure_before,
                "actor": actor,
                "source_revision": source_revision,
                "scope": scope,
                "conditions": conditions,
                "counterevidence": counterevidence,
                "revisit_when": revisit_when,
                "original_outcome": observed_result,
                "claim_ceiling": ceiling,
                "method_disposition": disposition,
                "prior_lesson_id": previous or "NONE",
                "decision_ref": decision_ref or "NONE",
            },
        })
        relations.append({
            "id": "rel:method-episode-" + episode_id + "-learned-from",
            "subject": lesson_id,
            "predicate": "learned_from",
            "object": observation_id,
            "evidence_refs": references,
            "epistemic_status": "declared",
        })
        if previous:
            relations.append({
                "id": "rel:method-episode-" + episode_id + "-revises-candidate",
                "subject": lesson_id,
                "predicate": "references",
                "object": previous,
                "evidence_refs": references,
                "epistemic_status": "declared",
            })

    for item in claims:
        read_authored_claim(item, source_ref="file:" + output_relative, schema_version=2)
    for item in relations:
        read_authored_relation(item, source_ref="file:" + output_relative, schema_version=2)

    proposal = {"schema_version": 2, "claims": claims, "relations": relations}
    output_file.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation preserves any existing proposal and other agent's work.
    with output_file.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(proposal, stream, indent=2, ensure_ascii=False)
        stream.write("\n")
    return {
        "code": "SEMANTIC_METHOD_PROPOSAL_CREATED",
        "created": True,
        "path": output_relative,
        "episode_id": episode_id,
        "disposition": disposition,
        "proposed_claim_ids": [item["id"] for item in claims],
        "proposed_relation_ids": [item["id"] for item in relations],
        "source_revision": source_revision,
        "evidence_paths_not_in_source_revision": missing_at_source,
        "review_state": "UNREVIEWED_DRAFT",
        **({"detached_draft": True, "inside_active_knowledge": False} if draft_only else {}),
        "semantic_truth_established": False,
        "method_learning_demonstrated": False,
        "action_authorized": False,
        "next": (
            "Run knowledge-proposal-check with an explicit new --destination, "
            "review episode sources and conditions, then copy the checked bytes "
            "to the authorized destination and preflight again before normal "
            "Git review; no automatic policy promotion."
            if draft_only else
            "Run knowledge-proposal-check, review episode sources and conditions, then use normal Git review; no automatic policy promotion."
        ),
    }
