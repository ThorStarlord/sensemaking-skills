"""Deterministic lookup helpers; neither search nor coverage proves semantic truth."""
from __future__ import annotations

from collections.abc import Mapping, Sequence

from .knowledge import (
    AUTHORED_SCHEMA_VERSIONS, CLAIM_KINDS, ID_PATTERN, V2_CLAIM_KINDS,
    read_authored_claim, read_authored_relation, record_dict,
)
from .knowledge_architecture import lesson_citing_records, required_capability_route_operands
from .lexical_recall import (
    _FUNCTION_WORDS, _INFLECTIONS as _INFLECTIONS,
    _QUESTION_WORD as _QUESTION_WORD, _SUBSTRING_MIN_LENGTH as _SUBSTRING_MIN_LENGTH,
    _lexical_hit as _lexical_hit, _match_content_words, _query_tokens,
    _stem as _stem,
)


# Conditions a later agent needs before applying a recalled lesson. A field that the
# reviewed record does not state is reported as NOT_RECORDED, never silently omitted.
_RECALL_CONDITION_FIELDS = (
    ("scope", ("scope",)),
    ("conditions", ("conditions",)),
    ("claim_ceiling", ("claim_ceiling",)),
    ("counterevidence", ("counterevidence",)),
    ("original_outcome", ("original_outcome",)),
    ("revisit_when", ("revisit_when", "staleness_condition")),
    ("decision_link", ("decision_changed", "operationalized_by")),
)


def lesson_recall_view(
    claim: Mapping[str, object], *,
    claims: Mapping[str, Mapping[str, object]],
    relations: Sequence[Mapping[str, object]],
) -> dict:
    """Return a copy of a lesson claim with explicit recall conditions and citing records.

    The indexed claim is not changed. Applicability to the current question is always
    NOT_ESTABLISHED: a recorded condition is authored context, not a finding that the
    lesson applies here.
    """
    attributes = claim.get("attributes")
    attributes = attributes if isinstance(attributes, Mapping) else {}
    conditions: dict[str, object] = {}
    for name, keys in _RECALL_CONDITION_FIELDS:
        conditions[name] = next(
            (attributes[key] for key in keys if attributes.get(key) not in (None, "", [])),
            "NOT_RECORDED",
        )
    conditions["applicability_to_current_question"] = "NOT_ESTABLISHED"
    return {
        **claim,
        "recall_conditions": conditions,
        "citing_records": lesson_citing_records(claim.get("id"), claims, relations),
    }


# Search only authored textual fields that delimit a lesson's applicability.
# Do not search arbitrary metadata, procedures, provenance or inferred relations.
_LESSON_SEARCH_FIELDS = ("scope", "conditions", "counterevidence", "revisit_when", "staleness_condition")


def validate_retrieval_options(
    *, operation: str, subject: str | None,
    search_terms: tuple[str, ...], expected_kinds: tuple[str, ...],
    query_text: str | None = None, search_kinds: tuple[str, ...] = (),
    include_lesson_context: bool = False,
) -> None:
    """Reject misleading or ambiguous targeted-query option combinations."""
    if include_lesson_context and (operation != "search" or query_text is None):
        raise ValueError("--include-lesson-context requires search with --query-text")
    if query_text is not None:
        if operation != "search":
            raise ValueError("query text is supported only for search")
        if subject is not None or search_terms:
            raise ValueError("query text cannot be combined with subject or --term")
        if (not isinstance(query_text, str) or len(query_text) > 300
                or any(ord(char) < 32 or ord(char) == 127 for char in query_text)
                or not 1 <= len(_query_tokens(query_text)) <= 24):
            raise ValueError("query text must contain 1..24 distinct words (length 2+) within 300 characters")
    if search_terms:
        if operation != "search":
            raise ValueError("search terms are supported only for search")
        if subject is not None:
            raise ValueError("search terms cannot be combined with subject")
        if len(search_terms) > 8 or any(
            not isinstance(term, str) or not term.strip() or len(term) > 80
            for term in search_terms
        ):
            raise ValueError("search terms must be 1..8 nonempty phrases up to 80 characters")
    if search_kinds:
        if operation != "search":
            raise ValueError("search kinds are supported only for search")
        if any(kind not in CLAIM_KINDS | V2_CLAIM_KINDS for kind in search_kinds):
            raise ValueError("unknown search claim kind")
    if expected_kinds:
        if operation not in {"explain", "why"}:
            raise ValueError("expected kinds are supported only for explain or why")
        if any(kind not in CLAIM_KINDS | V2_CLAIM_KINDS for kind in expected_kinds):
            raise ValueError("unknown expected claim kind")


def search_matches(
    claims: Mapping[str, dict], *, subject: str | None,
    search_terms: tuple[str, ...] = (), query_text: str | None = None,
    search_kinds: tuple[str, ...] = (), limit: int = 50,
    include_lesson_context: bool = False,
) -> tuple[list[dict], dict]:
    """Literal search, explicit OR phrases, or opt-in ranked lexical question tokens."""
    validate_retrieval_options(
        operation="search", subject=subject, search_terms=search_terms,
        expected_kinds=(), query_text=query_text, search_kinds=search_kinds,
        include_lesson_context=include_lesson_context,
    )
    kind_filter = frozenset(search_kinds)
    candidates = [claim for claim in claims.values()
                  if not kind_filter or claim["kind"] in kind_filter]
    filter_metadata = {"search_kind_filter": sorted(kind_filter)} if kind_filter else {}
    if query_text is not None:
        tokens = _query_tokens(query_text)
        content_words = tuple(word for word in tokens if word not in _FUNCTION_WORDS)
        ranked: list[tuple[int, int, str, dict, tuple[str, ...], dict[str, list[str]]]] = []
        for claim in candidates:
            # The kind prefix ("lesson:") is taxonomy shared by every claim of a kind, not topic.
            name = claim["id"].casefold().partition(":")[2] or claim["id"].casefold()
            statement = claim["statement"].casefold()
            matched = _match_content_words(content_words, name, statement)
            by_field: dict[str, list[str]] = {}
            if include_lesson_context:
                fields = {"id": name, "statement": statement}
                if claim["kind"] == "lesson":
                    attributes = claim.get("attributes")
                    if isinstance(attributes, Mapping):
                        fields.update({
                            f"attributes.{key}": value.casefold()
                            for key in _LESSON_SEARCH_FIELDS
                            if isinstance(value := attributes.get(key), str)
                        })
                by_field = {
                    field: list(hits) for field, value in fields.items()
                    if (hits := _match_content_words(content_words, "", value))
                }
                matched = tuple(word for word in content_words
                                if any(word in hits for hits in by_field.values()))
            if matched:
                ranked.append((
                    -len(matched), -sum(len(word) for word in matched),
                    claim["id"], claim, matched, by_field,
                ))
        ranked.sort(key=lambda item: (item[0], item[1], item[2]))
        found = [item[3] for item in ranked]
        return found, {
            **filter_metadata,
            "search_mode": "ranked_lexical_tokens_any",
            "search_hit_total": len(found),
            "query_tokens": list(tokens),
            "ignored_function_words": [word for word in tokens if word in _FUNCTION_WORDS],
            "match_details": [
                {"claim_id": item[2], "matched_tokens": list(item[4]),
                 **({"matched_fields": item[5]} if include_lesson_context else {})}
                for item in ranked[:limit]
            ],
            "match_details_truncated": len(ranked) > limit,
            **({
                "lesson_context_fields": list(_LESSON_SEARCH_FIELDS),
                "lesson_context_limit": (
                    "Only authored string values on lesson claims in the listed fields "
                    "are searched in addition to ID and statement. Each token counts once; "
                    "matched_fields identifies its literal sources. A match in counterevidence "
                    "or a recall condition is not support for, or applicability of, the lesson. "
                    "No missing fields, procedures, relationships or semantic relevance inferred."
                ),
            } if include_lesson_context else {}),
            "ranking_limit": (
                "Ranked by number and total length of matching distinct content words "
                "(function words ignored) or their stems (plural and tense forms), then claim ID. "
                "Words under five letters match only as whole words or stems; claim-kind "
                "prefixes are not matched. Matches are discovery candidates, "
                "not semantic similarity, verified applicability or authority."
            ),
        }
    if not search_terms:
        needle = (subject or "").casefold()
        found = [c for c in candidates
                 if needle in c["statement"].casefold() or needle in c["id"].casefold()]
        return found, {**filter_metadata, "search_mode": "literal", "search_hit_total": len(found)}
    needles = tuple(dict.fromkeys(term.strip().casefold() for term in search_terms))
    ranked: list[tuple[int, str, dict]] = []
    for claim in candidates:
        haystack_id, haystack_statement = claim["id"].casefold(), claim["statement"].casefold()
        matching = sum(needle in haystack_id or needle in haystack_statement for needle in needles)
        if matching:
            ranked.append((-matching, claim["id"], claim))
    ranked.sort(key=lambda item: (item[0], item[1]))
    found = [item[2] for item in ranked]
    return found, {**filter_metadata, "search_mode": "explicit_terms_any", "search_hit_total": len(found)}


def _is_mechanical(record: dict) -> bool:
    return record.get("authority_kind") == "mechanical" or record.get("derivation") == "mechanical"


def _path_matches_change(
    path: str, changed_paths: frozenset[str], untracked_directory_entries: frozenset[str],
) -> bool:
    """Exact membership, or a path under an unexpanded untracked directory entry."""
    return path in changed_paths or any(
        path.startswith(entry) for entry in untracked_directory_entries if entry.endswith("/")
    )


def _change_scope_metadata(
    untracked_directory_entries: frozenset[str], untracked_expansion: str,
) -> dict:
    """Disclose whether changed paths are file names or include untracked entries."""
    if untracked_expansion not in ("file_paths", "entry_paths"):
        raise ValueError("untracked_expansion must be 'file_paths' or 'entry_paths'")
    expanded = untracked_expansion == "file_paths"
    metadata = {
        "changed_path_granularity": (
            "all_file_paths" if expanded else "tracked_files_and_untracked_entries"
        ),
        "untracked_directory_entry_total": len(untracked_directory_entries),
        "untracked_directory_files_expanded": expanded,
        "note": (
            "Changed paths are individual file names. Cited and target paths are "
            "matched exactly."
            if expanded else
            "Changed paths are tracked file names plus Git's untracked entries. A wholly "
            "untracked directory is one entry ending in '/'; files inside it were not "
            "enumerated and are NOT ASSESSED individually. Cited and target paths are "
            "still matched exactly, including paths under an unexpanded directory. "
            "Directory entries mean at least one untracked file exists below them, not "
            "that their contents are irrelevant."
        ),
    }
    if not expanded:
        metadata["untracked_file_total"] = "NOT_ASSESSED"
    return metadata


def workspace_source_overlap(
    claims: Mapping[str, dict], relations: tuple[dict, ...], *,
    changed_paths: frozenset[str], limit: int,
    untracked_directory_entries: frozenset[str] = frozenset(),
    untracked_expansion: str = "file_paths",
) -> tuple[list[dict], list[dict], dict]:
    """Match indexed source fingerprints to changed workspace paths.

    A match is a reason to re-inspect the record, never revocation: the
    working overlay is not indexed and its bytes are not compared.
    """
    affected: list[dict] = []
    hit_claims: list[dict] = []
    hit_relations: list[dict] = []
    mechanical = {"claims": 0, "relations": 0}
    reviewed_cited: set[str] = set()
    records = [("claim", c) for c in claims.values()] + [("relation", r) for r in relations]
    for record_type, record in records:
        cited = record.get("attributes", {}).get("source_sha256", {})
        if isinstance(cited, dict) and not _is_mechanical(record):
            reviewed_cited.update(cited)
        overlap = (
            sorted(path for path in cited
                   if _path_matches_change(path, changed_paths, untracked_directory_entries))
            if isinstance(cited, dict) else []
        )
        if not overlap:
            continue
        if _is_mechanical(record):
            mechanical[f"{record_type}s"] += 1
            continue
        source_ref = record.get("source_ref", "")
        record_source = source_ref[5:] if source_ref.startswith("file:") else None
        affected.append({
            "record_type": record_type, "id": record["id"],
            "record_source_changed": record_source in overlap,
            "changed_evidence_sources": [p for p in overlap if p != record_source],
        })
        (hit_claims if record_type == "claim" else hit_relations).append(record)
    # Changed paths no reviewed record cites (mechanical-only citation does not
    # count): coverage gaps to inspect directly, not evidence of no effect.
    uncited = sorted(changed_paths - reviewed_cited)
    metadata = {
        "changed_path_total": len(changed_paths),
        "change_scope": _change_scope_metadata(
            untracked_directory_entries, untracked_expansion),
        "affected_record_total": len(affected),
        "affected_records": affected[:limit],
        "uncited_changed_path_total": len(uncited),
        "uncited_changed_paths": uncited[:limit],
        "mechanical_overlap_counts": mechanical,
        "overlay_indexed": False,
        "workspace_impact_limit": (
            "Path-level overlap between cited source fingerprints and working-tree changes since the "
            "indexed revision. Re-inspect listed records; a change does not invalidate them, and "
            "records without fingerprints or uncited consequences are NOT ASSESSED. "
            "uncited_changed_paths are coverage gaps, not evidence of no semantic effect. "
            "With untracked entry granularity, a directory entry covers unenumerated files."
        ),
    }
    return hit_claims, hit_relations, metadata



def _source_overlap(
    records: list[tuple[str, dict]], changed_paths: frozenset[str],
    untracked_directory_entries: frozenset[str],
) -> tuple[list[dict], int, int]:
    """Affected entries, records without fingerprints and mechanical records, in input order."""
    affected: list[dict] = []
    without_fingerprints = 0
    mechanical = 0
    for record_type, record in records:
        if _is_mechanical(record):
            mechanical += 1
            continue
        cited = record.get("attributes", {}).get("source_sha256")
        if not isinstance(cited, dict) or not cited:
            without_fingerprints += 1
            continue
        overlap = sorted(
            path for path in cited
            if _path_matches_change(path, changed_paths, untracked_directory_entries))
        if overlap:
            origin = record.get("source_ref", "")
            source_path = origin[5:] if origin.startswith("file:") else None
            affected.append({
                "record_type": record_type, "id": record["id"],
                "record_source_changed": source_path in overlap,
                "changed_evidence_sources": [p for p in overlap if p != source_path],
            })
    return affected, without_fingerprints, mechanical


def context_workspace_overlap(
    claims: Mapping[str, dict], relations: tuple[dict, ...], *,
    selected_claim_ids: list[str], selected_relation_ids: list[str],
    changed_paths: frozenset[str], target_path: str, limit: int,
    context_truncated: bool,
    candidate_claim_ids: tuple[str, ...] = (),
    candidate_relation_ids: tuple[str, ...] = (),
    untracked_directory_entries: frozenset[str] = frozenset(),
    untracked_expansion: str = "file_paths",
) -> dict:
    """Read-only source-path overlap for records selected by context-for.

    A changed cited file is a re-inspection candidate, never a finding that the
    authored claim is wrong. Source fingerprints describe the indexed commit,
    not the working-tree overlay. Relevance candidates, the capabilities behind
    them and their route relations are compared in a separate
    ``relevance_candidates`` block with its own limit, so they never displace a
    record of the context categories and the existing counts keep their meaning.
    """
    relation_ids = set(selected_relation_ids)
    selected = (
        [("claim", claims[cid]) for cid in selected_claim_ids if cid in claims]
        + [("relation", r) for r in relations if r["id"] in relation_ids]
    )
    affected, without_fingerprints, mechanical = _source_overlap(
        selected, changed_paths, untracked_directory_entries)
    candidate_relations = set(candidate_relation_ids) - relation_ids
    candidates = (
        [("claim", claims[cid]) for cid in candidate_claim_ids if cid in claims]
        + [("relation", r) for r in relations if r["id"] in candidate_relations]
    )
    candidate_affected, candidate_unfingerprinted, candidate_mechanical = _source_overlap(
        candidates, changed_paths, untracked_directory_entries)
    return {
        "target_path_changed": _path_matches_change(
            target_path, changed_paths, untracked_directory_entries),
        "changed_path_total": len(changed_paths),
        "change_scope": _change_scope_metadata(
            untracked_directory_entries, untracked_expansion),
        "selected_record_total": len(selected),
        "affected_record_total": len(affected),
        "affected_records": affected[:limit],
        "affected_records_omitted": max(0, len(affected) - limit),
        "records_without_fingerprints": without_fingerprints,
        "mechanical_records_not_assessed": mechanical,
        "relevance_candidates": {
            "record_total": len(candidates),
            "affected_record_total": len(candidate_affected),
            "affected_records": candidate_affected[:limit],
            "affected_records_omitted": max(0, len(candidate_affected) - limit),
            "records_without_fingerprints": candidate_unfingerprinted,
            "mechanical_records_not_assessed": candidate_mechanical,
            "note": (
                "Same path-level comparison for returned relevance candidates, the capabilities "
                "behind them and their route relations. A changed cited source is a reason to "
                "re-inspect a candidate, not evidence that it applies to this file."
            ),
        },
        "context_selection_truncated": context_truncated,
        "overlay_indexed": False,
        "semantic_staleness_established": False,
        "note": (
            "Changed paths since the indexed commit overlap cited sources of selected "
            "records. Re-inspect originals; fingerprint overlap is neither a content "
            "comparison nor proof a claim changed meaning. Uncited paths, missing "
            "fingerprints and relationships outside this bounded context are NOT ASSESSED."
        ),
    }


def bounded_kind_coverage(
    found_claims: list[dict], *, expected_kinds: tuple[str, ...], limit: int,
) -> dict:
    """Describe only an explicitly linked, one-hop pre-limit neighborhood."""
    requested = list(dict.fromkeys(expected_kinds))
    all_kinds = {claim["kind"] for claim in found_claims}
    returned_kinds = {claim["kind"] for claim in found_claims[:limit]}
    return {
        "requested_kinds": requested,
        "present_in_returned_claims": [k for k in requested if k in returned_kinds],
        "present_but_omitted_by_limit": [k for k in requested if k in all_kinds and k not in returned_kinds],
        "not_assessed_in_neighborhood": [k for k in requested if k not in all_kinds],
        "semantic_completeness_established": False,
    }


# Authored-record classification is a projection over existing indexed payloads.
# It never re-reads a working tree, changes snapshot identity or judges truth.
def _authored_pack(record: dict) -> str | None:
    ref = record.get("source_ref")
    if isinstance(ref, str) and ref.startswith("file:.sensemaking/knowledge/") and ref.endswith(".json"):
        return ref[5:]
    return None


def _authored_fields(record: dict) -> dict | None:
    attrs = record.get("attributes")
    if not isinstance(attrs, dict):
        return None
    # source_ref and these two attributes are produced by the index builder,
    # not by an individual claim/relation's Git-reviewed authored fields.
    authored_attrs = {key: value for key, value in attrs.items()
                      if key not in {"source_sha256", "authority_verified"}}
    return {**{key: value for key, value in record.items()
               if key not in {"source_ref", "attributes"}}, "attributes": authored_attrs}



def decision_review_focus(
    claims: Mapping[str, dict], relations: tuple[dict, ...], *,
    decision_id: str, committed_changed_paths: frozenset[str],
    working_changed_paths: frozenset[str] | None = None, limit: int = 25,
) -> dict:
    """Bounded explicit decision evidence routes over one checked BASE snapshot."""
    if not 1 <= limit <= 100:
        raise ValueError("decision review limit must be 1..100")
    root = claims.get(decision_id)
    if root is None or root.get("kind") != "decision" or _authored_pack(root) is None:
        raise ValueError("decision focus requires an exact Git-authored decision at BASE; NOT ASSESSED")

    edges = sorted((r for r in relations if _authored_pack(r) is not None),
                   key=lambda r: r["id"])
    direct: list[tuple[str, dict]] = []
    incoming_observations: dict[str, list[dict]] = {}
    for edge in edges:
        subject, obj = edge["subject"], edge["object"]
        if decision_id in (subject, obj):
            other = obj if subject == decision_id else subject
            if other != decision_id and other in claims:
                direct.append((other, edge))
        if (edge["predicate"] in {"references", "contradicts", "learned_from"}
                and subject != obj and subject in claims and obj in claims
                and claims[subject].get("kind") == "observation"
                and _authored_pack(claims[subject]) is not None):
            incoming_observations.setdefault(obj, []).append(edge)

    # The first expansion follows only evidence about a direct candidate;
    # the second follows observation-to-observation links, not arbitrary
    # additional graph neighborhoods. Each emitted route carries its own
    # actual relation witnesses, even when direct rows are display-limited.
    anchors = {"alternative", "capability", "opportunity", "hypothesis"}
    observation_routes: list[dict] = []
    route_count = 0
    observation_ids: set[str] = set()
    claim_ids = {decision_id, *(other for other, _ in direct)}
    relation_ids = {edge["id"] for _, edge in direct}

    def add_route(anchor: str, path: list[dict]) -> None:
        nonlocal route_count
        identifier = path[-1]["subject"]
        route_count += 1
        observation_ids.add(identifier)
        claim_ids.add(identifier)
        relation_ids.update(edge["id"] for edge in path)
        if len(observation_routes) < limit:
            observation_routes.append({
                "anchor_id": anchor,
                "observation": claims[identifier],
                "relation_path": path,
                "hop_count": len(path),
            })

    for anchor, edge in direct:
        kind = claims[anchor].get("kind")
        if kind not in anchors and kind != "observation":
            continue
        for incoming in incoming_observations.get(anchor, []):
            add_route(anchor, [edge, incoming])
    # Enumerate the longer routes after all shorter routes, without retaining
    # an unbounded intermediate list of two-edge path combinations.
    for anchor, edge in direct:
        if claims[anchor].get("kind") not in anchors:
            continue
        for incoming in incoming_observations.get(anchor, []):
            for followup in incoming_observations.get(incoming["subject"], []):
                add_route(anchor, [edge, incoming, followup])

    selected = [("claim", claims[key]) for key in sorted(claim_ids)]
    selected.extend(("relation", edge) for edge in edges if edge["id"] in relation_ids)

    def overlap(changed_paths: frozenset[str]) -> dict:
        affected, missing, mechanical = _source_overlap(selected, changed_paths, frozenset())
        return {
            "changed_path_total": len(changed_paths),
            "record_count": len(selected),
            "affected_record_count": len(affected),
            "affected_records": affected[:limit],
            "affected_records_omitted": max(0, len(affected) - limit),
            "without_fingerprints": missing,
            "mechanical_records": mechanical,
            "overlay_indexed": False,
        }

    committed = overlap(committed_changed_paths)
    working = overlap(working_changed_paths) if working_changed_paths is not None else None
    return {
        "decision": root,
        "direct_context": [
            {"record": claims[other], "relation": edge} for other, edge in direct[:limit]
        ],
        "direct_relation_count": len(direct),
        "direct_relations_omitted": max(0, len(direct) - limit),
        "observation_routes": observation_routes,
        "observation_route_count": route_count,
        "observation_routes_omitted": route_count - len(observation_routes),
        "distinct_routed_observation_count": len(observation_ids),
        "committed_source_overlap": committed,
        "working_source_overlap": working,
        "truncated": bool(len(direct) > limit or route_count > limit
                          or committed["affected_records_omitted"]
                          or (working and working["affected_records_omitted"])),
        "semantic_truth_established": False,
        "reconsideration_established": False,
        "action_authorized": False,
        "limits": [
            "Exact Git-authored BASE decision and its explicit authored direct incident relations. Direct neighbors are indexed records, not inferred rationale.",
            "Incoming authored observation references/contradicts/learned_from via direct alternative, capability, opportunity or hypothesis, with one further incoming observation hop; a direct observation admits one follow-up. No other traversal.",
            "Direct relations and extended observation routes have independent display bounds. Each route retains its actual directed relation records; multiple routes do not make an observation independent or prove chronology, causation or current assessment standing.",
            "Source overlap covers the selected bounded-depth neighborhood before display limits using BASE fingerprints and caller-observed changed path names. It is not evidence of invalidity, changed behavior or a complete repository review.",
            "A missing route is not proof that evidence is absent. The agent owns interpretation, currentness, reconsideration, selection and authority.",
        ],
    }


def assess_current_authored_record(
    indexed: dict, *, record_type: str, current_pack: object,
) -> dict:
    """Compare one indexed Git-authored record with its current pack entry.

    This is a per-record *representation* comparison. Missing entries could
    have moved, been removed or been replaced; no semantic validity follows.
    Source-byte auditing remains independent and conservative.
    """
    result = {
        "assessment_status": "NOT_ASSESSED",
        "authored_fields_changed": None,
        "record_at_original_path": None,
    }
    prior_path = _authored_pack(indexed)
    prior_fields = _authored_fields(indexed)
    if prior_path is None or prior_fields is None or record_type not in {"claim", "relation"}:
        result["unassessed_reason"] = "not_a_supported_indexed_authored_record"
        return result
    if not isinstance(current_pack, dict) or (
        type(current_pack.get("schema_version")) is not int
        or current_pack["schema_version"] not in AUTHORED_SCHEMA_VERSIONS
        or not isinstance(current_pack.get("claims"), list)
        or not isinstance(current_pack.get("relations"), list)
        or len(current_pack["claims"]) > 500
        or len(current_pack["relations"]) > 1000
    ):
        result["unassessed_reason"] = "current_authored_pack_missing_or_invalid"
        return result
    group = current_pack["claims" if record_type == "claim" else "relations"]
    matches = [row for row in group
               if isinstance(row, dict) and row.get("id") == indexed.get("id")]
    if len(matches) == 0:
        result["record_at_original_path"] = False
        result["unassessed_reason"] = "record_absent_from_original_pack_may_have_moved"
        return result
    if len(matches) > 1:
        result["unassessed_reason"] = "duplicate_record_id_in_current_pack"
        return result
    try:
        reader = read_authored_claim if record_type == "claim" else read_authored_relation
        current = record_dict(reader(
            matches[0], source_ref=f"file:{prior_path}",
            schema_version=current_pack["schema_version"],
        ))
        # dataclasses.asdict retains tuple evidence_refs while SQLite JSON
        # restores the indexed records' evidence_refs as lists. Normalize the
        # comparison to the indexed representation before assessing fields.
        current["evidence_refs"] = list(current["evidence_refs"])
        current_fields = _authored_fields(current)
    except (ValueError, TypeError, KeyError, AttributeError):
        result["unassessed_reason"] = "current_record_invalid_or_unparseable"
        return result
    if current_fields is None:
        result["unassessed_reason"] = "normalized_authored_fields_unavailable"
        return result
    result["assessment_status"] = "ASSESSED"
    result["authored_fields_changed"] = prior_fields != current_fields
    result["record_at_original_path"] = True
    return result


def _source_fingerprints(record: dict) -> dict[str, str] | None:
    attrs = record.get("attributes")
    fingerprints = attrs.get("source_sha256") if isinstance(attrs, dict) else None
    if not isinstance(fingerprints, dict) or not fingerprints:
        return None
    if any(not isinstance(path, str) or not path or
           not isinstance(digest, str) or len(digest) != 64
           for path, digest in fingerprints.items()):
        return None
    return fingerprints


def _expected_local_fingerprints(record: dict) -> set[str] | None:
    """Local cited paths should have indexed hashes in both snapshots."""
    references = record.get("evidence_refs")
    if not isinstance(references, (list, tuple)) or any(
        not isinstance(reference, str) for reference in references
    ):
        return None
    paths = set()
    for reference in references:
        if reference.startswith("file:"):
            path = reference[5:].split("#", 1)[0]
            prefix, marker, line = path.rpartition(":line:")
            paths.add(prefix if marker and line.isdigit() else path)
    if record.get("authority_kind") in {"policy", "code", "test"}:
        authority = record.get("authority_ref")
        if not isinstance(authority, str) or not authority:
            return None
        paths.add(authority)
    return paths


def _classify_record_change(previous: dict, current: dict) -> dict:
    """Explain raw indexed changes without inferring architectural truth."""
    result = {
        "id": current["id"],
        "assessment_status": "NOT_ASSESSED",
        "authored_fields_changed": None,
        "authoring_location_changed": None,
        "authoring_source_changed": None,
        "changed_supporting_sources": None,
        "provenance_only": None,
    }
    old_pack, new_pack = _authored_pack(previous), _authored_pack(current)
    old_fields, new_fields = _authored_fields(previous), _authored_fields(current)
    if old_pack is None or new_pack is None or old_fields is None or new_fields is None:
        result["unassessed_reason"] = "not_two_supported_git_authored_records"
        return result

    result["authored_fields_changed"] = old_fields != new_fields
    result["authoring_location_changed"] = old_pack != new_pack
    old_fingerprints = _source_fingerprints(previous)
    new_fingerprints = _source_fingerprints(current)
    if old_fingerprints is None or new_fingerprints is None:
        result["unassessed_reason"] = "source_fingerprints_unavailable"
        return result
    if old_pack not in old_fingerprints or new_pack not in new_fingerprints:
        result["unassessed_reason"] = "authored_container_fingerprint_unavailable"
        return result
    old_cited = _expected_local_fingerprints(previous)
    new_cited = _expected_local_fingerprints(current)
    if (old_cited is None or new_cited is None
            or not old_cited.issubset(old_fingerprints)
            or not new_cited.issubset(new_fingerprints)):
        result["unassessed_reason"] = "cited_source_fingerprints_unavailable"
        return result

    # A moved record can refer to two distinct packs; location is a separate
    # observation, even if the two packs happen to have identical bytes.
    result["authoring_source_changed"] = (
        old_fingerprints[old_pack] != new_fingerprints[new_pack]
    )
    supporting = []
    for path in sorted((old_fingerprints.keys() | new_fingerprints.keys()) - {old_pack, new_pack}):
        if path not in old_fingerprints:
            supporting.append({"path": path, "change": "reference_added"})
        elif path not in new_fingerprints:
            supporting.append({"path": path, "change": "reference_removed"})
        elif old_fingerprints[path] != new_fingerprints[path]:
            supporting.append({"path": path, "change": "fingerprint_changed"})
    result["changed_supporting_sources"] = supporting
    result["provenance_only"] = bool(
        not result["authored_fields_changed"]
        and not result["authoring_location_changed"]
        and not supporting
    )
    result["assessment_status"] = "ASSESSED"
    return result


def classify_indexed_changes(
    previous: Mapping[str, dict], current: Mapping[str, dict], *, limit: int,
) -> tuple[list[dict], dict]:
    """Classify changed common IDs; preserve raw deltas and all pre-limit totals."""
    changed = sorted(
        identifier for identifier in previous.keys() & current.keys()
        if previous[identifier] != current[identifier]
    )
    counts = {
        "changed_total": len(changed), "assessed": 0, "not_assessed": 0,
        "authored_fields_changed": 0, "authoring_location_changed": 0,
        "authoring_source_changed": 0, "supporting_sources_changed": 0,
        "provenance_only": 0,
    }
    entries = []
    for identifier in changed:
        detail = _classify_record_change(previous[identifier], current[identifier])
        counts["assessed" if detail["assessment_status"] == "ASSESSED" else "not_assessed"] += 1
        for facet in ("authored_fields_changed", "authoring_location_changed",
                      "authoring_source_changed", "provenance_only"):
            if detail[facet] is True:
                counts[facet] += 1
        if detail["changed_supporting_sources"]:
            counts["supporting_sources_changed"] += 1
        if len(entries) < limit:
            entries.append(detail)
    return entries, counts


def _authored_neighborhood_evolution(
    previous_claims: Mapping[str, dict], current_claims: Mapping[str, dict],
    previous_relations: Mapping[str, dict], current_relations: Mapping[str, dict],
    *, limit: int, focus: str | None, opportunity_scope: bool,
    requested_foci: tuple[str, ...] = (),
) -> dict:
    """Compare selected authored records and their direct authored context.

    Read the complete indexed snapshots before applying display limits. The
    same ID is a record-comparison key, not a semantic identity proof.
    """
    def authored(records: Mapping[str, dict]) -> dict[str, dict]:
        return {key: row for key, row in records.items() if _authored_pack(row) is not None}

    old_claims, new_claims = authored(previous_claims), authored(current_claims)
    old_edges, new_edges = authored(previous_relations), authored(current_relations)
    if opportunity_scope:
        old_foci = {key for key, row in old_claims.items() if row.get("kind") == "opportunity"}
        new_foci = {key for key, row in new_claims.items() if row.get("kind") == "opportunity"}
    elif requested_foci:
        old_foci = set(requested_foci) & old_claims.keys()
        new_foci = set(requested_foci) & new_claims.keys()
    else:
        if focus is None:
            raise ValueError("claim evolution requires an exact authored claim ID")
        old_foci = {focus} if focus in old_claims else set()
        new_foci = {focus} if focus in new_claims else set()
    focal_ids = set(requested_foci) if requested_foci else old_foci | new_foci
    if focus is not None:
        if focus not in focal_ids:
            if opportunity_scope:
                raise ValueError("possibility focus must identify an authored opportunity at BASE or TARGET")
            raise ValueError("claim focus must identify an authored claim at BASE or TARGET")
        old_foci &= {focus}
        new_foci &= {focus}
        focal_ids = {focus}

    # Keep the existing opportunity payload spelling stable.
    link_label = "opportunity" if opportunity_scope else "focus_claim"
    links_before_key = f"linked_{link_label}_ids_before"
    links_after_key = f"linked_{link_label}_ids_after"
    link_counts_key = f"linked_{link_label}_counts"

    def neighborhood(edges: Mapping[str, dict], foci: set[str]):
        incident = set()
        neighbors: dict[str, set[str]] = {}
        for rid, row in edges.items():
            subject, obj = row["subject"], row["object"]
            if subject in foci or obj in foci:
                incident.add(rid)
            if subject in foci and obj not in focal_ids:
                neighbors.setdefault(obj, set()).add(subject)
            if obj in foci and subject not in focal_ids:
                neighbors.setdefault(subject, set()).add(obj)
        return incident, neighbors

    old_incident, old_neighbors = neighborhood(old_edges, old_foci)
    new_incident, new_neighbors = neighborhood(new_edges, new_foci)

    def record_view(row: dict | None) -> dict | None:
        if row is None:
            return None
        fields = _authored_fields(row)
        return None if fields is None else {**fields, "source_ref": row.get("source_ref")}

    def delta(ids: set[str], old: Mapping[str, dict], new: Mapping[str, dict],
              *, old_scope: set[str], new_scope: set[str],
              link_context: bool = False) -> dict:
        groups: dict[str, list[dict]] = {"added": [], "removed": [], "changed": []}
        unchanged = 0
        link_context_truncated = False
        for identifier in sorted(ids):
            before, after = old.get(identifier), new.get(identifier)
            if before is None and after is None:
                continue
            membership_changed = (identifier in old_scope) != (identifier in new_scope)
            links_before = sorted(old_neighbors.get(identifier, set())) if link_context else []
            links_after = sorted(new_neighbors.get(identifier, set())) if link_context else []
            if before == after and not membership_changed and links_before == links_after:
                unchanged += 1
                continue
            kind = "added" if before is None else "removed" if after is None else "changed"
            row = {
                "id": identifier,
                "before": record_view(before),
                "after": record_view(after),
                "in_scope_before": identifier in old_scope,
                "in_scope_after": identifier in new_scope,
                "classification": (
                    _classify_record_change(before, after)
                    if before is not None and after is not None and before != after else None
                ),
            }
            if link_context:
                row[links_before_key] = links_before[:limit]
                row[links_after_key] = links_after[:limit]
                row[link_counts_key] = {
                    "before": len(links_before), "after": len(links_after),
                }
                if len(links_before) > limit or len(links_after) > limit:
                    link_context_truncated = True
            groups[kind].append(row)

        # Authored field, membership and adjacency changes remain visible ahead
        # of pack-fingerprint-only changes. This is presentation, not value rank.
        def display_key(row: dict) -> tuple[int, str]:
            detail = row["classification"] or {}
            substantive = (
                detail.get("authored_fields_changed") is True
                or row["in_scope_before"] != row["in_scope_after"]
                or row.get(links_before_key) != row.get(links_after_key)
            )
            return (0 if substantive else 2 if detail.get("provenance_only") is True else 1,
                    row["id"])

        groups["changed"].sort(key=display_key)
        counts = {kind: len(rows) for kind, rows in groups.items()}
        return {
            **{kind: rows[:limit] for kind, rows in groups.items()},
            "counts": {**counts, "unchanged": unchanged},
            "omitted": {kind: max(0, count - limit) for kind, count in counts.items()},
            "truncated": link_context_truncated or any(count > limit for count in counts.values()),
        }

    focal_records = delta(focal_ids, old_claims, new_claims,
                          old_scope=old_foci, new_scope=new_foci)
    relations = delta(old_incident | new_incident, old_edges, new_edges,
                      old_scope=old_incident, new_scope=new_incident)
    linked_claims = delta(set(old_neighbors) | set(new_neighbors), old_claims, new_claims,
                          old_scope=set(old_neighbors), new_scope=set(new_neighbors),
                          link_context=True)
    if not opportunity_scope:
        def focus_view(identifier: str) -> dict:
            before, after = old_claims.get(identifier), new_claims.get(identifier)

            def indexed_presence(authored: dict | None, records: Mapping[str, dict]) -> str:
                if authored is not None:
                    return "AUTHORED_PRESENT"
                return "NON_AUTHORED_INDEXED" if identifier in records else "ABSENT_FROM_INDEX"

            return {
                "id": identifier,
                "base_presence": indexed_presence(before, previous_claims),
                "target_presence": indexed_presence(after, current_claims),
                "before": record_view(before), "after": record_view(after),
                "indexed_payload_equal": before == after if before is not None and after is not None else None,
                "classification": (
                    _classify_record_change(before, after)
                    if before is not None and after is not None and before != after else None
                ),
            }

        if requested_foci:
            unassessed = [identifier for identifier in requested_foci
                          if identifier not in old_foci and identifier not in new_foci]
            return {
                "scope": "explicit selected claim set and union of direct authored neighborhoods",
                "focuses": [focus_view(identifier) for identifier in requested_foci],
                "focus_counts": {
                    "requested": len(requested_foci),
                    "authored_at_base": len(old_foci), "authored_at_target": len(new_foci),
                    "unassessed": len(unassessed),
                },
                "unassessed_focus_ids": unassessed,
                "focal_records": focal_records,
                "direct_authored_relations": relations,
                "directly_linked_authored_claims": linked_claims,
                "truncated": any(group["truncated"] for group in (focal_records, relations, linked_claims)),
                "semantic_truth_established": False,
                "action_authorized": False,
                "explicit_limits": [
                    "All nominated IDs are projected before display limits; missing or non-authored on both sides is unassessed, not global absence.",
                    "The union of direct authored neighborhoods is compared once. Relations among focal claims remain incident edges; nominated claims are not also listed as external linked claims.",
                    "External linked claims carry the exact nominated IDs linked on each side, not inferred semantic association or transitive influence.",
                    "Added/removed describe indexed authored record presence; scope flags distinguish membership from record existence. Same ID is a comparison key, not semantic identity proof.",
                    "Before/after show normalized authored fields and source pointers; classification compares indexed fingerprints, not current validity.",
                    "Each delta category and returned link-ID list is independently bounded. Unchanged entries are counted, not returned; an absent delta is not a completeness or sufficiency verdict.",
                    "No ranking, multi-hop closure, unindexed coverage, causal effect, strategic revision, semantic truth or authority is inferred.",
                ],
            }
        assert focus is not None
        return {
            "scope": "one selected authored claim and direct authored neighborhood",
            "focus": focus_view(focus),
            "focal_records": focal_records,
            "direct_authored_relations": relations,
            "directly_linked_authored_claims": linked_claims,
            "truncated": any(group["truncated"] for group in (focal_records, relations, linked_claims)),
            "semantic_truth_established": False,
            "action_authorized": False,
            "explicit_limits": [
                "One exact authored claim at either indexed revision, all its direct authored incident edges and directly linked authored claims only; no multi-hop or unindexed coverage.",
                "Focus presence distinguishes authored, non-authored indexed and absent-from-index states. Same ID is a comparison key, not proof of semantic identity.",
                "Added/removed describe presence in the authored snapshots, not global creation, deletion or invalidation. Scope flags distinguish membership from record existence.",
                "Before/after show normalized authored fields and source pointers; existing classification compares indexed fingerprints, not current semantic validity.",
                "Authored and membership changes are presented ahead of provenance-only changes. Each delta category is independently bounded; unchanged entries are counted, not returned.",
                "Changes in linked claims or relations invite agent-owned reconsideration; no causal effect, truth, priority, decision revision or authority is inferred.",
            ],
        }
    focus_context = {}
    if focus is not None:
        before, after = old_claims.get(focus), new_claims.get(focus)
        presence = ("BOTH" if focus in old_foci and focus in new_foci else
                    "BASE_ONLY" if focus in old_foci else "TARGET_ONLY")
        focus_context = {
            "focus": {
                "id": focus, "opportunity_presence": presence,
                "before": record_view(before), "after": record_view(after),
                "classification": (
                    _classify_record_change(before, after)
                    if before is not None and after is not None and before != after else None
                ),
            },
            "scope": "one selected authored opportunity and direct authored neighborhood",
        }
    return {
        **focus_context,
        "opportunities": focal_records,
        "direct_authored_relations": relations,
        "directly_linked_authored_claims": linked_claims,
        "opportunity_count_before": len(old_foci),
        "opportunity_count_after": len(new_foci),
        "truncated": any(group["truncated"] for group in (focal_records, relations, linked_claims)),
        "explicit_limits": [
            "Only indexed Git-authored opportunities, incident authored relations and their directly linked authored claims are compared; no multi-hop or unindexed coverage.",
            "Added/removed mean record presence in these indexed authored snapshots, not discovery, realization, rejection or invalidation. Scope flags distinguish changing membership from record existence.",
            "Before/after show authored fields and original source pointers; classification reuses the indexed record/source fingerprint comparison.",
            "Changes in linked claims or relations are reconsideration candidates, not proof of premise necessity, enabling effects, semantic correspondence or new opportunities.",
            "Display order favors authored/membership/adjacency changes over pack-only fingerprint noise; no priority, feasibility, selection, causality or authority is inferred.",
            "Each category is independently limited; unchanged or absent records do not establish that a possibility remains warranted.",
            *([
                "Focus is explicit at either indexed revision and shown even when unchanged. Presence describes opportunity kind, not semantic validity.",
                "Only the selected opportunity's incident authored relations and directly linked authored claims (including other opportunities) are in scope. Counts and limits apply within this scope; unrelated records are NOT_ASSESSED here.",
            ] if focus is not None else []),
        ],
    }

def possibility_evolution(
    previous_claims: Mapping[str, dict], current_claims: Mapping[str, dict],
    previous_relations: Mapping[str, dict], current_relations: Mapping[str, dict],
    *, limit: int, focus: str | None = None,
) -> dict:
    """Compare authored opportunities and their direct authored context."""
    return _authored_neighborhood_evolution(
        previous_claims, current_claims, previous_relations, current_relations,
        limit=limit, focus=focus, opportunity_scope=True,
    )


def claim_evolution(
    previous_claims: Mapping[str, dict], current_claims: Mapping[str, dict],
    previous_relations: Mapping[str, dict], current_relations: Mapping[str, dict],
    *, limit: int, focus: str,
) -> dict:
    """Compare one exact authored claim regardless of claim kind."""
    return _authored_neighborhood_evolution(
        previous_claims, current_claims, previous_relations, current_relations,
        limit=limit, focus=focus, opportunity_scope=False,
    )


def claim_set_evolution(
    previous_claims: Mapping[str, dict], current_claims: Mapping[str, dict],
    previous_relations: Mapping[str, dict], current_relations: Mapping[str, dict],
    *, limit: int, focuses: tuple[str, ...],
) -> dict:
    """Compare the union of explicitly nominated direct authored neighborhoods."""
    if (not 1 <= len(focuses) <= 5 or len(set(focuses)) != len(focuses)
            or any(not isinstance(identifier, str) or not ID_PATTERN.fullmatch(identifier)
                   for identifier in focuses)):
        raise ValueError("claim set focus requires 1..5 distinct exact claim IDs")
    return _authored_neighborhood_evolution(
        previous_claims, current_claims, previous_relations, current_relations,
        limit=limit, focus=None, opportunity_scope=False, requested_foci=focuses,
    )


def _retained_required_capability_evolution(
    previous_claims: Mapping[str, dict], current_claims: Mapping[str, dict],
    previous_relations: Mapping[str, dict], current_relations: Mapping[str, dict],
    *, retained_ids: set[str], limit: int,
) -> dict:
    """Compare requirement routes of retained goal members, not inferred feasibility."""
    def operands(claims: Mapping[str, dict], relations: Mapping[str, dict]) -> dict:
        authored = {cid: row for cid, row in claims.items() if _authored_pack(row) is not None}
        routes = required_capability_route_operands(
            authored, (edge for edge in relations.values() if _authored_pack(edge) is not None),
            opportunity_ids=retained_ids,
        )
        return {
            (identifier, requirement["id"], requirement["object"]): {
                "requirement": requirement, "capability": authored[requirement["object"]],
                "implementations": {
                    (edge["id"], edge["object"]): (edge, authored[edge["object"]])
                    for edge in implementations
                },
            }
            for identifier, rows in routes.items()
            for requirement, implementations in rows
        }

    def view(record: dict) -> dict:
        return {**_authored_fields(record), "source_ref": record["source_ref"]}

    def changed(before: dict, after: dict) -> bool:
        return _authored_fields(before) != _authored_fields(after)

    def route_view(row: dict | None) -> dict | None:
        if row is None:
            return None
        return {
            "requirement": view(row["requirement"]), "capability": view(row["capability"]),
            "implementation_route_total": len(row["implementations"]),
            "implementation_link_not_assessed": not row["implementations"],
        }

    def implementation_view(pair: tuple[dict, dict] | None) -> dict | None:
        if pair is None:
            return None
        return {"relation": view(pair[0]), "component": view(pair[1])}

    old, new = operands(previous_claims, previous_relations), operands(current_claims, current_relations)
    groups: dict[str, list[dict]] = {"added": [], "removed": [], "changed": []}
    unchanged = 0
    nested_limit = min(limit, 8)
    for key in sorted(old.keys() | new.keys()):
        before, after = old.get(key), new.get(key)
        old_impl = before["implementations"] if before is not None else {}
        new_impl = after["implementations"] if after is not None else {}
        requirement_changed = (
            changed(before["requirement"], after["requirement"])
            if before is not None and after is not None else None
        )
        capability_changed = (
            changed(before["capability"], after["capability"])
            if before is not None and after is not None else None
        )
        impl_groups: dict[str, list[dict]] = {"added": [], "removed": [], "changed": []}
        impl_unchanged = 0
        for edge_key in sorted(old_impl.keys() | new_impl.keys()):
            a, b = old_impl.get(edge_key), new_impl.get(edge_key)
            relation_changed = changed(a[0], b[0]) if a is not None and b is not None else None
            component_changed = changed(a[1], b[1]) if a is not None and b is not None else None
            if a is not None and b is not None and not (relation_changed or component_changed):
                impl_unchanged += 1
                continue
            name = "added" if a is None else "removed" if b is None else "changed"
            impl_groups[name].append({
                "relation_id": edge_key[0], "component_id": edge_key[1],
                "before": implementation_view(a), "after": implementation_view(b),
                "relation_authored_fields_changed": relation_changed,
                "component_authored_fields_changed": component_changed,
            })
        if (before is not None and after is not None
                and not requirement_changed and not capability_changed
                and not any(impl_groups.values())):
            unchanged += 1
            continue
        name = "added" if before is None else "removed" if after is None else "changed"
        omitted = {kind: max(0, len(rows) - nested_limit) for kind, rows in impl_groups.items()}
        groups[name].append({
            "opportunity_id": key[0], "requires_relation_id": key[1], "capability_id": key[2],
            "before": route_view(before), "after": route_view(after),
            "requirement_authored_fields_changed": requirement_changed,
            "capability_authored_fields_changed": capability_changed,
            "implementation_route_deltas": {
                **{kind: rows[:nested_limit] for kind, rows in impl_groups.items()},
                "counts": {**{kind: len(rows) for kind, rows in impl_groups.items()},
                           "unchanged": impl_unchanged},
                "omitted": omitted, "truncated": bool(any(omitted.values())),
            },
        })
    visible = {name: rows[:limit] for name, rows in groups.items()}
    omitted = {name: len(rows) - len(visible[name]) for name, rows in groups.items()}
    affected = {row["opportunity_id"] for rows in groups.values() for row in rows}
    return {
        "scope": "RETAINED_GOAL_MEMBERS_EXPLICIT_REQUIRED_CAPABILITY_ROUTES",
        "retained_opportunity_total": len(retained_ids),
        "retained_opportunities_with_requirements": {
            "base": len({key[0] for key in old}), "target": len({key[0] for key in new}),
        },
        "affected_opportunity_total": len(affected),
        **visible,
        "counts": {"base_requirements": len(old), "target_requirements": len(new),
                   **{name: len(rows) for name, rows in groups.items()}, "unchanged": unchanged},
        "omitted": omitted,
        "truncated": bool(any(omitted.values()) or any(
            row["implementation_route_deltas"]["truncated"]
            for rows in visible.values() for row in rows
        )),
        "semantic_truth_established": False, "action_authorized": False,
        "explicit_limits": [
            "Only opportunities in the selected goal's authored route scope at both revisions are considered; entries and exits remain in the parent projection.",
            "Inspect explicit authored requires_capability edges to authored capabilities and their explicit implemented_by edges to authored components, using the same route acquisition as possibility ecology.",
            "Requirement identity is opportunity, relation ID and capability; implementation identity is relation ID and component. Deltas are scoped route membership or authored-field changes, not necessarily creation/deletion of claims or edges.",
            "No pack-fingerprint-only delta, code inspection, transitive dependency, actual necessity, implementation verification, readiness, enabling effect or selection is inferred. Missing links are not assessed, not proof of absence.",
            "All retained members and route operands are compared before independently bounding each delta group; nested implementation groups have at most eight entries (or the lower requested limit). Unchanged routes are counted.",
        ],
    }


def capability_opportunity_evolution(
    previous_claims: Mapping[str, dict], current_claims: Mapping[str, dict],
    previous_relations: Mapping[str, dict], current_relations: Mapping[str, dict],
    *, limit: int, capability: str,
) -> dict:
    """Compare one authored capability's explicit origin and prerequisite roles."""
    if not 1 <= limit <= 250 or not ID_PATTERN.fullmatch(capability):
        raise ValueError("capability opportunity evolution requires an exact capability ID and limit 1..250")

    def presence(records: Mapping[str, dict], identifier: str, kind: str) -> str:
        row = records.get(identifier)
        if row is None:
            return "ABSENT_FROM_INDEX"
        if _authored_pack(row) is None:
            return "NON_AUTHORED_INDEXED"
        return "AUTHORED_" + kind.upper() if row["kind"] == kind else "AUTHORED_OTHER_KIND"

    def record_view(records: Mapping[str, dict], identifier: str, kind: str) -> dict:
        state = presence(records, identifier, kind)
        return {"presence": state, "record": records[identifier] if state == "AUTHORED_" + kind.upper() else None}

    def roles(records: Mapping[str, dict], relations: Mapping[str, dict]) -> dict:
        if presence(records, capability, "capability") != "AUTHORED_CAPABILITY":
            return {}
        result: dict[str, dict[str, dict]] = {}
        for edge in relations.values():
            if (edge["predicate"] in {"derived_from", "requires_capability"}
                    and edge["object"] == capability and _authored_pack(edge) is not None
                    and presence(records, edge["subject"], "opportunity") == "AUTHORED_OPPORTUNITY"):
                result.setdefault(edge["subject"], {})[edge["id"]] = edge
        return result

    def role(edges: Mapping[str, dict]) -> str:
        predicates = {row["predicate"] for row in edges.values()}
        if predicates == {"derived_from", "requires_capability"}:
            return "BOTH"
        if "derived_from" in predicates:
            return "ORIGIN_ONLY"
        if "requires_capability" in predicates:
            return "PREREQUISITE_ONLY"
        return "OUTSIDE_CAPABILITY_SCOPE"

    def authored_change(old: dict | None, new: dict | None) -> bool | None:
        if old is None or new is None or _authored_pack(old) is None or _authored_pack(new) is None:
            return None
        return _authored_fields(old) != _authored_fields(new)

    def side(records: Mapping[str, dict], identifier: str, edges: Mapping[str, dict]) -> dict:
        view = {**record_view(records, identifier, "opportunity"), "role": role(edges)}
        for predicate, label in (("derived_from", "origin"), ("requires_capability", "prerequisite")):
            rows = [edge for _, edge in sorted(edges.items()) if edge["predicate"] == predicate]
            visible = rows[:min(limit, 8)]
            view[label + "_relations"] = visible
            view[label + "_relation_total"] = len(rows)
            view[label + "_relation_omitted"] = len(rows) - len(visible)
        return view

    before = record_view(previous_claims, capability, "capability")
    after = record_view(current_claims, capability, "capability")
    if "AUTHORED_CAPABILITY" not in {before["presence"], after["presence"]}:
        raise ValueError("capability opportunity focus must identify an authored capability at BASE or TARGET")
    old_members = roles(previous_claims, previous_relations)
    new_members = roles(current_claims, current_relations)
    groups: dict[str, list[dict]] = {"entered": [], "exited": [], "changed": []}
    unchanged = 0
    transition_counts: dict[str, dict[str, int]] = {}
    for identifier in sorted(old_members.keys() | new_members.keys()):
        old, new = old_members.get(identifier, {}), new_members.get(identifier, {})
        old_role, new_role = role(old), role(new)
        transitions = transition_counts.setdefault(old_role, {})
        transitions[new_role] = transitions.get(new_role, 0) + 1
        identity_changed = old.keys() != new.keys()
        shared_fields_changed = any(
            _authored_fields(old[key]) != _authored_fields(new[key])
            for key in old.keys() & new.keys()
        )
        record_changed = authored_change(previous_claims.get(identifier), current_claims.get(identifier))
        role_changed = old_role != new_role
        if old and new and not (role_changed or identity_changed or shared_fields_changed or record_changed):
            unchanged += 1
            continue
        group = "entered" if not old else "exited" if not new else "changed"
        groups[group].append({
            "claim_id": identifier,
            "before": side(previous_claims, identifier, old),
            "after": side(current_claims, identifier, new),
            "role_changed": role_changed,
            "relation_identity_changed": identity_changed,
            "shared_relation_authored_fields_changed": shared_fields_changed,
            "opportunity_authored_fields_changed": record_changed,
        })
    visible_groups = {name: rows[:limit] for name, rows in groups.items()}
    omitted = {name: len(rows) - len(visible_groups[name]) for name, rows in groups.items()}

    def role_counts(members: Mapping[str, dict]) -> dict:
        counts = {name: 0 for name in ("ORIGIN_ONLY", "PREREQUISITE_ONLY", "BOTH")}
        for edges in members.values():
            counts[role(edges)] += 1
        return counts

    witness_truncated = any(
        row[direction][label + "_relation_omitted"]
        for rows in visible_groups.values() for row in rows
        for direction in ("before", "after") for label in ("origin", "prerequisite")
    )
    return {
        "scope": "ONE_AUTHORED_CAPABILITY_EXPLICIT_OPPORTUNITY_ORIGIN_AND_PREREQUISITE_ROLES",
        "capability": {
            "id": capability, "before": before, "after": after,
            "authored_fields_changed": authored_change(before["record"], after["record"]),
        },
        **visible_groups,
        "counts": {
            "base_members": len(old_members), "target_members": len(new_members),
            **{name: len(rows) for name, rows in groups.items()}, "unchanged": unchanged,
        },
        "base_role_counts": role_counts(old_members),
        "target_role_counts": role_counts(new_members),
        "role_transitions": transition_counts,
        "omitted": omitted,
        "truncated": bool(any(omitted.values()) or witness_truncated),
        "semantic_truth_established": False, "implementation_verified": False,
        "action_authorized": False,
        "explicit_limits": [
            "Only Git-authored opportunity and capability records with explicit outgoing derived_from or requires_capability relations to the exact capability are included. Origin and prerequisite are different documentary roles; either or both may be authored.",
            "Entered/exited are role-scope membership changes, not global creation/deletion. Each side reports indexed authored record presence separately; OUTSIDE_CAPABILITY_SCOPE is not proof of global absence or lack of a dependency.",
            "Changed retained members differ in role, relation IDs, shared authored relation fields or authored opportunity fields. Pack fingerprint-only changes do not establish a delta; consult ordinary change classification for source drift.",
            "All membership and role transitions are counted before independently bounding entered/exited/changed lists. Each displayed side includes at most eight witnesses per role, or the smaller requested limit. Unchanged members are counted, not listed.",
            "No inferred emergence, causal enablement, necessity, semantic consequences, feasibility, ranking, realization, strategic revision or authorization.",
        ],
    }


def goal_opportunity_evolution(
    previous_claims: Mapping[str, dict], current_claims: Mapping[str, dict],
    previous_relations: Mapping[str, dict], current_relations: Mapping[str, dict],
    *, limit: int, goal: str, include_capability_evolution: bool = False,
) -> dict:
    """Compare explicit goal membership before bounding the displayed deltas.

    Direct candidate links and one explicit specialized-goal hop are the same
    documentary reach as possibility ecology. Preserve both routes when a
    candidate has both; scope entry is not necessarily record creation.
    """
    if not 1 <= limit <= 250 or not ID_PATTERN.fullmatch(goal):
        raise ValueError("goal opportunity evolution requires an exact goal ID and limit 1..250")

    def presence(records: Mapping[str, dict], identifier: str, kind: str) -> str:
        row = records.get(identifier)
        if row is None:
            return "ABSENT_FROM_INDEX"
        if _authored_pack(row) is None:
            return "NON_AUTHORED_INDEXED"
        return "AUTHORED_" + kind.upper() if row["kind"] == kind else "AUTHORED_OTHER_KIND"

    def routes(records: Mapping[str, dict], relations: Mapping[str, dict]) -> dict:
        if presence(records, goal, "goal") != "AUTHORED_GOAL":
            return {}
        children: dict[str, list[dict]] = {}
        for edge in relations.values():
            if (_authored_pack(edge) is not None and edge["predicate"] == "serves_goal"
                    and edge["object"] == goal and edge["subject"] != goal
                    and presence(records, edge["subject"], "goal") == "AUTHORED_GOAL"):
                children.setdefault(edge["subject"], []).append(edge)
        result: dict[str, dict] = {}
        for edge in relations.values():
            if (_authored_pack(edge) is None or edge["predicate"] != "candidate_opportunity_for"
                    or presence(records, edge["subject"], "opportunity") != "AUTHORED_OPPORTUNITY"):
                continue
            destination = edge["object"]
            if destination == goal:
                result.setdefault(edge["subject"], {})[("", edge["id"], "")] = (edge,)
            else:
                for via in children.get(destination, ()):
                    result.setdefault(edge["subject"], {})[(destination, edge["id"], via["id"])] = (edge, via)
        return result

    old_routes = routes(previous_claims, previous_relations)
    new_routes = routes(current_claims, current_relations)
    old_goal = presence(previous_claims, goal, "goal")
    new_goal = presence(current_claims, goal, "goal")
    if "AUTHORED_GOAL" not in {old_goal, new_goal}:
        raise ValueError("goal opportunity focus must identify an authored goal at BASE or TARGET")

    def record_view(records: Mapping[str, dict], identifier: str, kind: str) -> dict:
        status = presence(records, identifier, kind)
        if status != "AUTHORED_" + kind.upper():
            return {"presence": status, "record": None}
        row = records[identifier]
        return {
            "presence": status,
            "record": {
                "id": identifier, "statement": row["statement"],
                "epistemic_status": row["epistemic_status"],
                "authority_kind": row["authority_kind"], "authority_ref": row["authority_ref"],
                "source_ref": row["source_ref"], "evidence_refs": row["evidence_refs"],
                "realization": (row.get("attributes", {}).get("dimensions") or {}).get("realization"),
            },
        }

    def authored_change(old: dict | None, new: dict | None) -> bool | None:
        if old is None or new is None or _authored_pack(old) is None or _authored_pack(new) is None:
            return None
        return _authored_fields(old) != _authored_fields(new)

    def witness(edge: dict) -> dict:
        return {key: edge[key] for key in (
            "id", "subject", "predicate", "object", "epistemic_status", "source_ref", "evidence_refs",
        )}

    def side(records: Mapping[str, dict], identifier: str, selected: dict) -> dict:
        direct = any(not key[0] for key in selected)
        indirect = any(bool(key[0]) for key in selected)
        scope = ("DIRECT_AND_DESCENDANT" if direct and indirect else "DIRECT_ONLY" if direct
                 else "DESCENDANT_ONLY" if indirect else "OUTSIDE_GOAL_SCOPE")
        # Each returned route carries all of its exact authored edges. The
        # membership decision uses the entire route set, not this bounded list.
        visible = sorted(selected)[:min(limit, 8)]
        return {
            **record_view(records, identifier, "opportunity"), "scope": scope,
            "routes": [
                {"via_goal": key[0] or None, "relations": [witness(edge) for edge in selected[key]]}
                for key in visible
            ],
            "route_total": len(selected), "route_omitted": len(selected) - len(visible),
        }

    groups: dict[str, list[dict]] = {"entered": [], "exited": [], "changed": []}
    unchanged = 0
    for identifier in sorted(old_routes.keys() | new_routes.keys()):
        old, new = old_routes.get(identifier, {}), new_routes.get(identifier, {})
        route_identity_changed = old.keys() != new.keys()
        route_fields_changed = any(
            _authored_fields(a) != _authored_fields(b)
            for key in old.keys() & new.keys()
            for a, b in zip(old[key], new[key], strict=True)
        )
        record_changed = authored_change(previous_claims.get(identifier), current_claims.get(identifier))
        if old and new and not (route_identity_changed or route_fields_changed or record_changed):
            unchanged += 1
            continue
        group = "entered" if not old else "exited" if not new else "changed"
        groups[group].append({
            "claim_id": identifier,
            "before": side(previous_claims, identifier, old),
            "after": side(current_claims, identifier, new),
            "route_identity_changed": route_identity_changed,
            "shared_route_authored_fields_changed": route_fields_changed,
            "opportunity_authored_fields_changed": record_changed,
        })
    visible_groups = {name: rows[:limit] for name, rows in groups.items()}
    omitted = {name: len(rows) - len(visible_groups[name]) for name, rows in groups.items()}
    route_truncated = any(
        row[side_name]["route_omitted"]
        for rows in visible_groups.values() for row in rows for side_name in ("before", "after")
    )
    capability_evolution = (
        _retained_required_capability_evolution(
            previous_claims, current_claims, previous_relations, current_relations,
            retained_ids=set(old_routes) & set(new_routes), limit=limit,
        ) if include_capability_evolution else None
    )
    return {
        "scope": "ONE_AUTHORED_GOAL_AND_EXPLICIT_SPECIALIZED_GOAL_OPPORTUNITY_ROUTES",
        "goal": {
            "id": goal,
            "before": record_view(previous_claims, goal, "goal"),
            "after": record_view(current_claims, goal, "goal"),
            "authored_fields_changed": authored_change(previous_claims.get(goal), current_claims.get(goal)),
        },
        **visible_groups,
        "counts": {"base_members": len(old_routes), "target_members": len(new_routes),
                   **{name: len(rows) for name, rows in groups.items()}, "unchanged": unchanged},
        "omitted": omitted, "truncated": bool(
            any(omitted.values()) or route_truncated
            or (capability_evolution is not None and capability_evolution["truncated"])
        ),
        **({"required_capability_evolution": capability_evolution}
           if capability_evolution is not None else {}),
        "semantic_truth_established": False, "action_authorized": False,
        "explicit_limits": [
            "Only Git-authored goal/opportunity records and explicit candidate_opportunity_for links directly to the goal or through exactly one authored specialized-goal serves_goal link are in scope.",
            "Entered/exited describe membership in this documentary route scope, not creation/deletion of an opportunity. Each side reports authored record presence separately; a missing goal or opportunity is not global absence.",
            "Direct and descendant routes may coexist; each route retains original relation identities and evidence. No inferred or transitive hierarchy, causal relation, priority, feasibility or selection.",
            "Changed means route identity, shared route authored fields, or the member opportunity's authored fields differ; pack fingerprint-only changes do not create deltas. Inspect the ordinary change classification for source currency and other changed claims.",
            "Independent delta groups are limited after full membership comparison; each displayed side retains at most eight routes (or the smaller requested limit). Unchanged members are counted, not listed.",
            "No unindexed coverage, semantic impact, opportunity realization, authority or strategic revision is inferred.",
        ],
    }
