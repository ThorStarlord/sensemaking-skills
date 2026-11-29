"""Bounded source evidence partitions for nominated indexed authored BASE claims.

The caller owns exact BASE retrieval, verified patch digests and contained
overlay reads. This projection does not index candidate source or assess truth.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Callable, Mapping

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
