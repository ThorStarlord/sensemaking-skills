"""Bounded source evidence partitions for nominated indexed authored BASE claims.

The caller owns exact BASE retrieval, verified patch digests and contained
overlay reads. This projection does not index candidate source or assess truth.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Callable, Mapping

from .knowledge import (
    AUTHORED_SCHEMA_VERSIONS, ID_PATTERN, read_authored_claim, read_authored_relation, record_dict,
)
from .source_access import _local_evidence_path
from .knowledge_retrieval import (
    _authored_pack, _expected_local_fingerprints, _source_fingerprints,
    assess_current_authored_record,
)


def build_candidate_claim_evidence(
    claim_id: str, record: dict | None, changed_files: Mapping[str, dict],
    read_overlay: Callable[[str], bytes | None], *, limit: int,
) -> dict[str, Any]:
    """Partition the selected BASE claim's local source evidence, not validity."""
    result: dict[str, Any] = {
        "claim_id": claim_id,
        "scope": "EXACT_BASE_AUTHORED_CLAIM_LOCAL_SOURCE_FINGERPRINTS",
        "status": "NOT_ASSESSED",
        "reason": None,
        "base_claim": None,
        "authored_pack": None,
        "authored_record_assessment": {
            "assessment_status": "NOT_ASSESSED", "authored_fields_changed": None,
            "record_at_original_path": None, "basis": "NOT_ASSESSED",
        },
        "sources": [],
        "source_path_total": None,
        "source_paths_omitted": None,
        "complete_for_indexed_local_sources": False,
        "counts": {"byte_identical": 0, "changed": 0, "not_assessed": 0},
        "candidate_bytes_indexed": False,
        "semantic_truth_established": False,
        "action_authorized": False,
        "limits": [
            "Only the exact indexed BASE claim and its original local fingerprints are examined; new or external evidence and unindexed consequences are NOT ASSESSED.",
            "Changed paths reuse already verified patch pre/post digests only when the indexed BASE digest matches the preimage. Unchanged paths require a contained overlay read matching the indexed digest.",
            "The original authored pack is distinct from supporting sources. A verified identical pack preserves the indexed representation; a changed pack is compared at its original path only, using the existing authored-record comparator.",
            "The source list is bounded by the review limit, with the original pack first. Overlay reads are bounded by the caller; unavailable or mismatched bytes are NOT ASSESSED.",
            "Unchanged bytes or authored fields do not establish unchanged meaning, currency, sufficiency, semantic truth, acceptance or safe change.",
        ],
    }
    if record is None:
        result["reason"] = "EXACT_CLAIM_NOT_FOUND_AT_BASE"
        return result
    result["base_claim"] = {key: record.get(key) for key in (
        "id", "kind", "statement", "epistemic_status", "authority_ref", "source_ref",
    )}
    pack = _authored_pack(record)
    result["authored_pack"] = pack
    if pack is None:
        result["reason"] = "NOT_A_SUPPORTED_INDEXED_AUTHORED_CLAIM"
        return result
    fingerprints = _source_fingerprints(record)
    expected = _expected_local_fingerprints(record)
    if fingerprints is None or expected is None:
        result["reason"] = "BASE_SOURCE_FINGERPRINTS_UNAVAILABLE"
        return result
    owned = record["attributes"].get("owned_paths", [])
    if not isinstance(owned, list) or any(not isinstance(p, str) for p in owned):
        result["reason"] = "BASE_OWNED_PATHS_UNAVAILABLE"
        return result
    paths = [pack, *sorted((set(fingerprints) | expected | set(owned)) - {pack})]
    result["source_path_total"] = len(paths)
    result["source_paths_omitted"] = max(0, len(paths) - limit)
    for path in paths[:limit]:
        expected_digest = fingerprints.get(path)
        change = changed_files.get(path)
        row = {
            "path": path,
            "role": "AUTHORED_CONTAINER" if path == pack else "SUPPORTING_SOURCE",
            "base_sha256": expected_digest,
            "overlay_sha256": None,
            "status": "NOT_ASSESSED",
            "basis": "NOT_ASSESSED",
            "reason": None,
        }
        if expected_digest is None:
            row["reason"] = "BASE_FINGERPRINT_MISSING"
        elif change is not None:
            if change["before_sha256"] != expected_digest:
                row["reason"] = "PATCH_PREIMAGE_DOES_NOT_MATCH_INDEXED_BASE"
            else:
                row.update({
                    "overlay_sha256": change["after_sha256"], "status": "CHANGED",
                    "basis": "VERIFIED_PATCH_PREIMAGE_AND_OVERLAY",
                })
        else:
            raw = read_overlay(path)
            if raw is None:
                row["reason"] = "OVERLAY_SOURCE_UNAVAILABLE_OR_READ_BOUND"
            else:
                digest = hashlib.sha256(raw).hexdigest()
                row["overlay_sha256"] = digest
                if digest == expected_digest:
                    row.update({"status": "BYTE_IDENTICAL", "basis": "VERIFIED_INVARIANT_OVERLAY_BYTES"})
                else:
                    row["reason"] = "UNEXPECTED_DIGEST_OUTSIDE_VERIFIED_PATCH_SCOPE"
        result["sources"].append(row)
        result["counts"][row["status"].lower()] += 1

    # The original pack always has priority in the bounded list.
    container = result["sources"][0]
    if container["status"] == "BYTE_IDENTICAL":
        result["authored_record_assessment"] = {
            "assessment_status": "ASSESSED", "authored_fields_changed": False,
            "record_at_original_path": True, "basis": "BYTE_IDENTICAL_INDEXED_PACK",
        }
    elif container["status"] == "CHANGED":
        raw = read_overlay(pack)
        if raw is None or hashlib.sha256(raw).hexdigest() != container["overlay_sha256"]:
            result["authored_record_assessment"]["unassessed_reason"] = "CHANGED_PACK_BYTES_UNAVAILABLE_OR_MISMATCHED"
        else:
            try:
                current_pack = json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeError, RecursionError):
                current_pack = None
            result["authored_record_assessment"] = {
                **assess_current_authored_record(record, record_type="claim", current_pack=current_pack),
                "basis": "VERIFIED_CHANGED_PACK_ENTRY_COMPARISON",
            }
    result["complete_for_indexed_local_sources"] = not (
        result["source_paths_omitted"] or result["counts"]["not_assessed"]
    )
    result["status"] = (
        "OBSERVED_SOURCE_BYTES" if result["complete_for_indexed_local_sources"]
        and result["authored_record_assessment"]["assessment_status"] == "ASSESSED"
        else "PARTIAL"
    )
    return result


def build_candidate_claim_set_evidence(
    contexts: list[dict[str, Any]], read_stats: Mapping[str, int],
) -> dict[str, Any]:
    """Join visible shared paths without combining independent claim judgments."""
    paths: dict[str, list[dict[str, Any]]] = {}
    for context in contexts:
        for source in context["sources"]:
            paths.setdefault(source["path"], []).append({
                "claim_id": context["claim_id"],
                **{key: source[key] for key in (
                    "role", "status", "basis", "base_sha256", "overlay_sha256", "reason",
                )},
            })
    shared = [
        {"path": path, "observations": observations}
        for path, observations in sorted(paths.items()) if len(observations) > 1
    ]
    complete = all(context["complete_for_indexed_local_sources"] for context in contexts)
    if all(context["status"] == "OBSERVED_SOURCE_BYTES" for context in contexts):
        status = "OBSERVED_SOURCE_BYTES"
    elif all(context["status"] == "NOT_ASSESSED" for context in contexts):
        status = "NOT_ASSESSED"
    else:
        status = "PARTIAL"
    return {
        "scope": "NOMINATED_BASE_AUTHORED_CLAIMS_VISIBLE_LOCAL_SOURCE_FINGERPRINTS",
        "status": status,
        "claim_ids": [context["claim_id"] for context in contexts],
        "claims": contexts,
        "complete_for_nominated_indexed_local_sources": complete,
        "shared_returned_source_path_total": len(shared),
        "shared_returned_sources": shared,
        "overlay_read_requests": dict(read_stats),
        "candidate_bytes_indexed": False,
        "semantic_truth_established": False,
        "action_authorized": False,
        "limits": [
            "Only explicitly nominated exact BASE records are assessed. No affected-claim or relation inventory completeness is established.",
            "Each claim retains its original fingerprint, source role, authored-entry assessment and omissions; one shared path is not one shared judgment.",
            "Shared paths include only returned rows; omitted sources and unavailable claims may hide other shared evidence.",
            "Contained reads share one bounded path cache and byte budget in nomination order; cached unavailable bytes are not retried within this rehearsal.",
            "No candidate knowledge indexing, current validity, causal impact, acceptance or authorization is established.",
        ],
    }


_MAX_RELATION_PACK_BYTES = 512 * 1024


def _normalized_pack_relations(path: str, raw: bytes | None) -> dict[str, dict]:
    """Read normalized authored relation entries, not a candidate knowledge index."""
    if raw is None:
        return {}
    if len(raw) > _MAX_RELATION_PACK_BYTES:
        raise ValueError("relation pack exceeds byte bound")
    data = json.loads(raw.decode("utf-8"))
    if (not isinstance(data, dict) or set(data) != {"schema_version", "claims", "relations"}
            or type(data["schema_version"]) is not int
            or data["schema_version"] not in AUTHORED_SCHEMA_VERSIONS
            or not isinstance(data["claims"], list) or len(data["claims"]) > 500
            or not isinstance(data["relations"], list) or len(data["relations"]) > 1000):
        raise ValueError("unsupported or oversized relation pack")
    result = {}
    for item in data["relations"]:
        relation = read_authored_relation(
            item, source_ref=f"file:{path}", schema_version=data["schema_version"],
        )
        if (not isinstance(relation.id, str) or not ID_PATTERN.fullmatch(relation.id)
                or relation.id in result
                or not isinstance(relation.subject, str) or not isinstance(relation.object, str)):
            raise ValueError("invalid or duplicate authored relation identity")
        result[relation.id] = record_dict(relation)
    return result


def build_candidate_claim_relation_delta(
    path: str, before: bytes | None, after: bytes, contexts: list[dict[str, Any]],
    *, preflight_status: str, limit: int,
) -> dict[str, Any]:
    """Compare direct authored relations in one verified co-design pack only."""
    counts_template = {"added": 0, "removed": 0, "changed": 0, "unchanged": 0}
    nominations = []
    for context in contexts:
        supported = context["base_claim"] is not None and context["authored_pack"] is not None
        nominations.append({
            "claim_id": context["claim_id"], "status": "NOT_ASSESSED",
            "reason": None if supported else (
                context["reason"] or "NOT_A_SUPPORTED_INDEXED_AUTHORED_CLAIM"
            ),
            "counts": None,
        })
    result: dict[str, Any] = {
        "scope": "NOMINATED_BASE_CLAIM_DIRECT_RELATIONS_IN_SELECTED_PACK",
        "status": "NOT_ASSESSED", "reason": None, "selected_pack": path,
        "base_pack_state": "ABSENT_AT_BASE" if before is None else "PRESENT_AT_BASE",
        "base_pack_sha256": hashlib.sha256(before).hexdigest() if before is not None else None,
        "overlay_pack_sha256": hashlib.sha256(after).hexdigest(),
        "candidate_preflight_status": preflight_status,
        "nominations": nominations, "counts": None,
        "changed_relation_total": None, "changed_relations_omitted": None,
        "relation_changes": [], "complete_for_nominated_selected_pack": False,
        "candidate_bytes_indexed": False, "semantic_truth_established": False,
        "action_authorized": False,
        "limits": [
            "Only normalized direct authored relation entries in the one selected co-design pack are compared, not the BASE or candidate graph neighborhood.",
            "An added or removed entry means present or absent in this selected pack only; global addition, deletion, movement, dependency closure and causal effects are NOT ASSESSED.",
            "Both endpoint fields and incident nominated IDs are explicit on each side. Candidate entries are proposals regardless of authored epistemic status.",
            "Unchanged entries are counted, not returned. Changed rows are ordered by relation ID and bounded by the review limit; omitted rows and unsupported nominations remain explicit.",
            "Mechanical pack preflight is required; no candidate indexing, acceptance, adequacy, semantic truth or authorization is established.",
        ],
    }
    if preflight_status != "MECHANICALLY_VALID":
        result["reason"] = "CANDIDATE_PACK_PREFLIGHT_NOT_VALIDATED"
        return result
    supported = {row["claim_id"]: row for row in nominations if row["reason"] is None}
    if not supported:
        result["reason"] = "NO_SUPPORTED_EXACT_BASE_CLAIM_NOMINATIONS"
        return result
    try:
        old = _normalized_pack_relations(path, before)
        new = _normalized_pack_relations(path, after)
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
        result["reason"] = "AUTHORED_RELATION_PACK_UNAVAILABLE_OR_INVALID"
        return result
    counts = dict(counts_template)
    for row in supported.values():
        row["status"] = "OBSERVED_SELECTED_PACK_RELATIONS"
        row["counts"] = dict(counts_template)

    def incident(record: dict | None) -> list[str]:
        if record is None:
            return []
        return [claim_id for claim_id in supported
                if claim_id in (record["subject"], record["object"])]

    changed_rows = []
    for relation_id in sorted(set(old) | set(new)):
        previous, current = old.get(relation_id), new.get(relation_id)
        old_ids, new_ids = incident(previous), incident(current)
        matched = set(old_ids) | set(new_ids)
        if not matched:
            continue
        if previous is None:
            kind = "added"
        elif current is None:
            kind = "removed"
        elif previous != current:
            kind = "changed"
        else:
            kind = "unchanged"
        counts[kind] += 1
        for claim_id in matched:
            supported[claim_id]["counts"][kind] += 1
        if kind != "unchanged":
            changed_rows.append({
                "relation_id": relation_id,
                "change": {"added": "ADDED_TO_SELECTED_PACK",
                           "removed": "REMOVED_FROM_SELECTED_PACK",
                           "changed": "AUTHORED_FIELDS_CHANGED"}[kind],
                "before_incident_claim_ids": old_ids,
                "after_incident_claim_ids": new_ids,
                "before": previous, "candidate": current,
            })
    omitted = max(0, len(changed_rows) - limit)
    complete = len(supported) == len(nominations) and not omitted
    result.update({
        "status": "OBSERVED_AUTHORED_RELATION_DELTA" if complete else "PARTIAL",
        "counts": counts, "changed_relation_total": len(changed_rows),
        "changed_relations_omitted": omitted, "relation_changes": changed_rows[:limit],
        "complete_for_nominated_selected_pack": complete,
    })
    return result


def build_candidate_composition_witnesses(
    pack_bytes: Mapping[str, tuple[bytes | None, bytes]],
    a_paths: set[str], files: Mapping[str, dict[str, Any]], *,
    preflight_status: str, limit: int,
) -> dict[str, Any]:
    """Project authored cross-partition witnesses, not causal dependencies."""
    result: dict[str, Any] = {
        "status": "NOT_ASSESSED", "reason": None, "counts": None,
        "witnesses": [], "omitted": None, "omitted_by_kind": None,
        "complete_within_scope": False,
        "semantic_truth_established": False, "action_authorized": False,
        "limits": [
            "Only nominated candidate packs and changed paths are inspected.",
            "New endpoint means absent from all nominated BASE authored packs, not absent from every possible structural identity.",
            "Cross-partition references are authored witnesses, not proof of causal necessity, runtime behavior or developmental benefit.",
            "Only direct relation endpoints (including flows_to carries) and explicit local evidence references are projected.",
            "Detail order is new authored endpoints, new evidence paths, then modified evidence paths; omissions are counted by kind. This is a structural display order, not semantic priority or a causal assessment.",
        ],
    }
    if preflight_status != "MECHANICALLY_VALID":
        result["reason"] = "JOINT_PREFLIGHT_NOT_VALIDATED"
        return result
    base_ids: set[str] = set()
    candidate_ids: dict[str, str] = {}
    records = []
    try:
        for path, (before, after) in sorted(pack_bytes.items()):
            for raw, is_candidate in ((before, False), (after, True)):
                if raw is None:
                    continue
                if len(raw) > _MAX_RELATION_PACK_BYTES:
                    raise ValueError("pack exceeds byte bound")
                data = json.loads(raw.decode("utf-8"))
                if (not isinstance(data, dict)
                        or set(data) != {"schema_version", "claims", "relations"}
                        or type(data["schema_version"]) is not int
                        or data["schema_version"] not in AUTHORED_SCHEMA_VERSIONS
                        or not isinstance(data["claims"], list) or len(data["claims"]) > 500
                        or not isinstance(data["relations"], list) or len(data["relations"]) > 1000):
                    raise ValueError("unsupported pack")
                claims = [read_authored_claim(
                    item, source_ref=f"file:{path}", schema_version=data["schema_version"],
                ) for item in data["claims"]]
                if not is_candidate:
                    base_ids.update(item.id for item in claims)
                    continue
                for item in claims:
                    if item.id in candidate_ids:
                        raise ValueError("ambiguous candidate claim identity")
                    candidate_ids[item.id] = path
                    records.append((path, "CLAIM", item))
                records.extend((path, "RELATION", read_authored_relation(
                    item, source_ref=f"file:{path}", schema_version=data["schema_version"],
                )) for item in data["relations"])
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
        result["reason"] = "AUTHORED_PACK_UNAVAILABLE_OR_INVALID"
        return result

    def side(path: str) -> str:
        return "A" if path in a_paths else "B"

    witnesses = []
    for path, kind, record in records:
        common = {
            "record_id": record.id, "record_kind": kind,
            "source_pack": path, "source_side": side(path),
            "source_pack_sha256": files[path]["after_sha256"],
        }
        if kind == "RELATION":
            fields = [("subject", record.subject), ("object", record.object)]
            if record.predicate == "flows_to":
                fields.append(("carries", record.attributes.get("carries")))
            for field, endpoint in fields:
                provider = candidate_ids.get(endpoint)
                if provider is not None and endpoint not in base_ids and side(provider) != side(path):
                    witnesses.append({
                        **common, "kind": "NEW_AUTHORED_ENDPOINT",
                        "field": field, "target_claim_id": endpoint,
                        "target_path": provider, "target_side": side(provider),
                        "target_sha256": files[provider]["after_sha256"],
                    })
        for evidence in sorted(set(record.evidence_refs)):
            target = _local_evidence_path(evidence)
            if target in files and side(target) != side(path):
                witnesses.append({
                    **common, "kind": ("NEW_EVIDENCE_PATH" if files[target]["before_sha256"] is None
                                       else "CHANGED_EVIDENCE_PATH"),
                    "evidence_ref": evidence, "target_path": target,
                    "target_side": side(target), "target_sha256": files[target]["after_sha256"],
                })
    # New required identities and absent-at-BASE evidence are more useful
    # structural witnesses of a separated intervention's missing operands.
    # Preserve deterministic within-kind order; do not infer importance.
    kinds = ("NEW_AUTHORED_ENDPOINT", "NEW_EVIDENCE_PATH", "CHANGED_EVIDENCE_PATH")
    order = {kind: index for index, kind in enumerate(kinds)}
    witnesses.sort(key=lambda row: (
        order[row["kind"]], row["source_pack"], row["record_id"], row["target_path"],
        row.get("field", row.get("evidence_ref", "")),
    ))
    counts = {kind: sum(row["kind"] == kind for row in witnesses) for kind in kinds}
    visible = witnesses[:limit]
    omitted_by_kind = {
        kind: counts[kind] - sum(row["kind"] == kind for row in visible)
        for kind in kinds
    }
    omitted = sum(omitted_by_kind.values())
    result.update({
        "status": "PARTIAL" if omitted else "OBSERVED_AUTHORED_COMPOSITION_WITNESSES",
        "counts": counts, "witnesses": visible, "omitted": omitted,
        "omitted_by_kind": omitted_by_kind, "complete_within_scope": not omitted,
    })
    return result

def validate_design_claims(claim_ids: tuple[str, ...]) -> None:
    if (not 1 <= len(claim_ids) <= 8 or len(set(claim_ids)) != len(claim_ids)
            or any(not ID_PATTERN.fullmatch(item) for item in claim_ids)):
        raise ValueError("--design-claim requires 1..8 distinct exact claim IDs")


def build_candidate_design_context(
    path: str, raw: bytes, claim_ids: tuple[str, ...], *,
    preflight_status: str, limit: int,
) -> dict[str, Any]:
    """Inspect one verified proposed pack, never an admitted candidate graph."""
    return _build_design_context({path: raw}, claim_ids,
                                 preflight_status=preflight_status, limit=limit)


def build_candidate_design_set_context(
    packs: Mapping[str, bytes], claim_ids: tuple[str, ...], *,
    preflight_status: str, limit: int,
) -> dict[str, Any]:
    """Inspect one argument across an explicitly preflighted pack set."""
    if not 2 <= len(packs) <= 8:
        raise ValueError("candidate design set requires 2..8 nominated packs")
    return _build_design_context(packs, claim_ids,
                                 preflight_status=preflight_status, limit=limit)


def _build_design_context(
    packs: Mapping[str, bytes], claim_ids: tuple[str, ...], *,
    preflight_status: str, limit: int,
) -> dict[str, Any]:
    validate_design_claims(claim_ids)
    if not 1 <= limit <= 100:
        raise ValueError("candidate design context requires limit 1..100")
    multi = len(packs) > 1
    digests = {path: hashlib.sha256(raw).hexdigest() for path, raw in packs.items()}
    scope = "selected_pack_set" if multi else "selected_pack"
    path = next(iter(packs))
    identity = ({"selected_packs": [{"proposal": name, "proposal_sha256": digest}
                                    for name, digest in digests.items()]}
                if multi else {"selected_pack": path, "proposal_sha256": digests[path]})
    rows = [{"claim_id": claim_id, "record_status": "NOT_ASSESSED", "record": None,
             "direct_relation_total": None} for claim_id in claim_ids]
    result: dict[str, Any] = {
        **identity,
        "candidate_preflight_status": preflight_status, "nominations": rows,
        "status": "NOT_ASSESSED", "reason": None, "direct_relations": [],
        "direct_relation_total": None, "direct_relations_omitted": None,
        f"complete_for_{scope}_focus": False,
        "candidate_bytes_indexed": False, "semantic_truth_established": False,
        "action_authorized": False,
        "limits": [
            ("Only explicitly nominated records and incident direct relations across the jointly preflighted proposed packs are projected. No BASE or whole-candidate neighborhood is constructed."
             if multi else
             "Only explicitly nominated records and incident direct relations in one mechanically preflighted proposed pack are projected. No BASE or whole-candidate neighborhood is constructed."),
            ("NOT_IN_SELECTED_PACK_SET is not global absence. Each record and relation retains its source pack and digest. All records and relations are candidate proposals regardless of their declared status."
             if multi else
             "NOT_IN_SELECTED_PACK is not global absence. A claim can be an endpoint without being authored in this pack. All records and relations are candidate proposals regardless of their declared status."),
            "Relation rows are ordered by ID and bounded by limit, with exact omission counts. No causal necessity, concept identity across candidates, semantic equivalence, feasibility, ranking or acceptance is established.",
        ],
    }
    if preflight_status != "MECHANICALLY_VALID":
        result["reason"] = ("CANDIDATE_PACK_SET_PREFLIGHT_NOT_VALIDATED" if multi
                            else "CANDIDATE_PACK_PREFLIGHT_NOT_VALIDATED")
        return result
    try:
        relations = {}
        records = {}
        claim_sources = {}
        relation_sources = {}
        for name, raw in packs.items():
            for identifier, relation in _normalized_pack_relations(name, raw).items():
                if identifier in relations:
                    raise ValueError("duplicate candidate relation across packs")
                relations[identifier] = relation
                relation_sources[identifier] = name
            data = json.loads(raw.decode("utf-8"))
            for item in data["claims"]:
                claim = read_authored_claim(item, source_ref=f"file:{name}",
                                            schema_version=data["schema_version"])
                if claim.id in records:
                    raise ValueError("duplicate candidate claim")
                records[claim.id] = record_dict(claim)
                claim_sources[claim.id] = name
    except (ValueError, TypeError, KeyError, AttributeError, RecursionError):
        result["reason"] = ("AUTHORED_DESIGN_PACK_SET_UNAVAILABLE_OR_INVALID" if multi
                            else "AUTHORED_DESIGN_PACK_UNAVAILABLE_OR_INVALID")
        return result

    def source_fields(name: str | None) -> dict[str, Any]:
        return ({"source_pack": name, "source_pack_sha256": digests.get(name)}
                if multi else {})

    counts = dict.fromkeys(claim_ids, 0)
    selected = []
    for relation_id, relation in sorted(relations.items()):
        incident = [item for item in claim_ids if item in (relation["subject"], relation["object"])]
        if not incident:
            continue
        for item in incident:
            counts[item] += 1
        selected.append({"relation_id": relation_id, "incident_claim_ids": incident, "record": relation,
                         **source_fields(relation_sources[relation_id])})
    for row in rows:
        claim_id = row["claim_id"]
        prefix = "PRESENT_IN_" if claim_id in records else "NOT_IN_"
        row.update({"record_status": prefix + scope.upper(), "record": records.get(claim_id),
                    "direct_relation_total": counts[claim_id], **source_fields(claim_sources.get(claim_id))})
    omitted = max(0, len(selected) - limit)
    result.update({"status": "PARTIAL" if omitted else "OBSERVED_PROPOSED_DESIGN",
                   "direct_relations": selected[:limit], "direct_relation_total": len(selected),
                   "direct_relations_omitted": omitted, f"complete_for_{scope}_focus": not omitted})
    return result
