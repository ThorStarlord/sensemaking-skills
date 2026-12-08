"""Explicit two-tree developmental re-entry over selected historical evidence.

A valid receipt is a historical assertion. Compare its declared end commit
with the sampled target only when its current committed bytes match the
validated receipt. This does not establish historical completion, current
applicability, verification, strategic precedence or permission.
"""
from __future__ import annotations

import hashlib
from contextlib import ExitStack
import json
import os
from pathlib import Path
import re
from typing import Any

from .reentry_context import selected_committed_claims
from .semantic_architecture.source_access import (
    _local_evidence_path, commit_ancestry_status, committed_file_entries,
    history_has_graft_override, read_committed_blob, require_unredirected_git_environment,
)
from .semantic_architecture.worktree_context import guarded_git_text

_MAX_PATHS = 40
_MAX_RECEIPT_BYTES = 256 * 1024
_COMMIT = re.compile(r"[0-9a-f]{40}\Z")
_ABSENT_AT_ADDRESS = {"ABSENT_FROM_TREE", "CLAIM_NOT_FOUND"}
_LIMITS = (
    "Receipt validation is against the target working tree; comparison requires identical bytes at sampled TARGET.",
    "The receipt's declared end_ref identifies the BASE operand, not proof that its assertions describe that revision.",
    "Ancestry and two-tree entry comparison are independent. Missing or shallow history is not a negative ancestry witness.",
    "Only selected receipt references and explicitly nominated claim evidence/authority paths are compared.",
    "Entry identity compares literal committed Git object IDs and file modes with replacement objects disabled, not file contents, diff meaning or runtime behavior.",
    "Ancestry ignores replacement objects and is unavailable under a detected legacy graft override (except identical commit IDs).",
    "Claim comparison uses the same literal pack#ID address. Absence there is not repository-wide removal or relocation evidence.",
    "Unreturned receipt fields, paths beyond the bound, unsupported references, nonregular entries and unavailable source are not assessed.",
    "No automatic selection, re-warrant, current applicability, historical verification, semantic truth or action authorization.",
)


def _receipt_anchor(root: Path, target_ref: str, receipt: dict[str, Any]) -> str:
    if receipt["validation"] != "VALID" or receipt["projection_status"] != "AVAILABLE":
        return "RECEIPT_NOT_VALIDATED"
    try:
        entry = committed_file_entries(root, target_ref, (receipt["path"],), literal_objects=True)[receipt["path"]]
        if entry["status"] != "REGULAR_FILE":
            return str(entry["status"])
        oid = entry["git_object"]
        if oid is None:
            return "COMMITTED_RECEIPT_NOT_INSPECTABLE"
        size = int(guarded_git_text(root, "--no-replace-objects", "cat-file", "-s", oid).strip())
        if size > _MAX_RECEIPT_BYTES:
            return "COMMITTED_RECEIPT_EXCEEDS_BOUND"
        raw = read_committed_blob(root, oid, max_bytes=_MAX_RECEIPT_BYTES)
        raw.decode("utf-8", "strict")
        return "MATCH" if hashlib.sha256(raw).hexdigest() == receipt["sha256"] else "MISMATCH"
    except (OSError, ValueError, UnicodeError):
        return "NOT_ASSESSED"


def _literal_reference(value: Any, *, authored_evidence: bool = False) -> str | None:
    from .semantic_architecture.knowledge_architecture import is_repository_file_path

    if not isinstance(value, str):
        return None
    if value.startswith("file:"):
        path = _local_evidence_path(value)
    elif authored_evidence:
        return None
    else:
        path = value
    if (not path or len(path) > 1024 or not is_repository_file_path(path)
            or any(ord(ch) < 32 or 0xD800 <= ord(ch) <= 0xDFFF for ch in path)
            or "#" in path):
        return None
    return path


def _compare_claim(before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
    status = "NOT_ASSESSED"
    fields = None
    if before["status"] == after["status"] == "PROJECTED":
        old, new = before["claim"], after["claim"]
        # Compare JSON representations, including type and missing-field
        # distinctions; do not confuse a pack digest with a focal record.
        fields = [
            key for key in sorted(set(old) | set(new))
            if key not in old or key not in new
            or json.dumps(old[key], sort_keys=True) != json.dumps(new[key], sort_keys=True)
        ]
        status = "AUTHORED_FIELDS_CHANGED" if fields else "AUTHORED_FIELDS_UNCHANGED"
    elif before["status"] == "PROJECTED" and after["reason"] in _ABSENT_AT_ADDRESS:
        status = "BASE_ONLY_AT_ADDRESS"
    elif after["status"] == "PROJECTED" and before["reason"] in _ABSENT_AT_ADDRESS:
        status = "TARGET_ONLY_AT_ADDRESS"
    return {
        "address": after["path"] + "#" + after["claim_id"],
        "status": status, "changed_authored_fields": fields,
        "base": before,
        "target": {key: after[key] for key in (
            "target_ref", "git_blob", "sha256", "status", "reason",
        )},
    }


def _reference_inventory(
    projection: dict[str, Any], claim_rows: list[tuple[str, dict[str, Any]]],
) -> tuple[dict[str, list[dict[str, str]]], list[dict[str, Any]], dict[str, Any]]:
    paths: dict[str, list[dict[str, str]]] = {}
    unsupported: list[dict[str, Any]] = []

    def add(value: Any, origin: str, *, authored_evidence: bool = False) -> None:
        if value is None:
            return
        path = _literal_reference(value, authored_evidence=authored_evidence)
        if path is None:
            unsupported.append({"origin": origin, "reference": value})
            return
        witness = {"origin": origin, "reference": value}
        group = paths.setdefault(path, [])
        if witness not in group:
            group.append(witness)

    # Explicit nominated records receive the first slots. Preserve both
    # versions' cited paths, even when the current record drops a reference.
    for side, row in claim_rows:
        if row["status"] != "PROJECTED":
            continue
        claim = row["claim"]
        origin = side + ":" + row["claim_id"]
        for ref in claim.get("evidence_refs", []):
            add(ref, origin + ":evidence_ref", authored_evidence=True)
        if claim.get("authority_kind") in {"policy", "code", "test"}:
            add(claim.get("authority_ref"), origin + ":authority_ref")

    omissions = {
        key: projection.get(key + "_omitted", 0)
        for key in ("responsibilities", "findings", "open_questions")
    }
    omissions["responsibility_artifact_refs"] = 0
    omissions["finding_evidence_refs"] = 0
    for row in projection["responsibilities"]:
        omissions["responsibility_artifact_refs"] += row["artifact_refs_omitted"]
        for ref in row["artifact_refs"]:
            add(ref, "responsibility:" + str(row["id"]))
    for row in projection["findings"]:
        omissions["finding_evidence_refs"] += row["evidence_refs_omitted"]
        for ref in row["evidence_refs"]:
            add(ref, "finding:" + str(row["id"]))
    for row in projection["open_questions"]:
        add(row["durable_ref"], "question:" + str(row["id"]))
    # goal.source_ref can be an issue or other source rather than a path.
    # Do not guess its interpretation or include it in this path inventory.
    return paths, unsupported, omissions


def _path_comparison(
    path: str, origins: list[dict[str, str]], before: dict[str, Any], after: dict[str, Any],
) -> dict[str, Any]:
    status = "NOT_ASSESSED"
    blob_changed = mode_changed = None
    old, new = before["status"], after["status"]
    if old == new == "REGULAR_FILE":
        blob_changed = before["git_object"] != after["git_object"]
        mode_changed = before["mode"] != after["mode"]
        status = "CHANGED_AT_PATH" if blob_changed or mode_changed else "UNCHANGED_AT_PATH"
    elif old == "REGULAR_FILE" and new == "ABSENT_FROM_TREE":
        status = "BASE_ONLY_AT_PATH"
    elif new == "REGULAR_FILE" and old == "ABSENT_FROM_TREE":
        status = "TARGET_ONLY_AT_PATH"
    elif old == new == "ABSENT_FROM_TREE":
        status = "ABSENT_FROM_BOTH_TREES"
    return {
        "path": path, "origins": origins, "status": status,
        "base": before, "target": after,
        "blob_changed": blob_changed, "mode_changed": mode_changed,
    }


def _attach_question_evidence(
    receipts: list[dict[str, Any]], results: list[dict[str, Any]],
) -> None:
    """Connect historical questions to actual compared paths and declared answers.

    Use only the already validated, explicitly selected receipt projections
    and their committed TARGET anchors. Do not discover successors, infer
    chronology, judge an answer or treat a missing link as an open question.
    """
    anchored = []
    for receipt, result in zip(receipts, results, strict=True):
        projection = receipt["historical_projection"]
        if (result["receipt_at_target"] == "MATCH" and projection is not None
                and projection["state"] == "final"):
            anchored.append((receipt, projection))

    for receipt, result in zip(receipts, results, strict=True):
        projection = receipt["historical_projection"]
        by_path = {row["path"]: row["status"] for row in result["path_comparisons"]}
        questions = []
        omitted = None
        if projection is not None:
            omitted = projection["open_questions_omitted"]
            session = projection["session_ref"]
            repository = projection["target_repository"]
            origin_matches = [
                other for other, record in anchored
                if record["session_ref"] == session and record["target_repository"] == repository
            ]
            origin_bound = (
                len(origin_matches) == 1 and origin_matches[0]["path"] == receipt["path"]
                and isinstance(session, str) and isinstance(repository, str)
            )
            for question in projection["open_questions"]:
                identifier = question["id"]
                question_ref = f"{session}#{identifier}" if isinstance(
                    session, str
                ) and isinstance(identifier, str) else None
                durable_ref = question["durable_ref"]
                path = _literal_reference(durable_ref)
                status = by_path.get(path, "NOT_ASSESSED")
                reason = None
                if durable_ref is None:
                    reason = "NO_DURABLE_REF"
                elif path is None:
                    reason = "UNSUPPORTED_DURABLE_REF"
                elif result["status"] != "OBSERVED":
                    reason = "RECEIPT_COMPARISON_UNAVAILABLE"
                elif path not in by_path:
                    reason = "PATH_COMPARISON_OMITTED"
                elif status == "NOT_ASSESSED":
                    reason = "PATH_ENTRY_NOT_ASSESSED"
                declarations = []
                if origin_bound and question_ref is not None:
                    for other, record in anchored:
                        if (other["path"] == receipt["path"]
                                or record["target_repository"] != repository
                                or record["session_ref"] == session):
                            continue
                        if question_ref in record["continuity"].get("resolves_questions", []):
                            declarations.append({
                                "receipt_path": other["path"],
                                "session_ref": record["session_ref"],
                                "receipt_sha256": other["sha256"],
                                "declared_resolution_ref": question_ref,
                            })
                questions.append({
                    "question_ref": question_ref,
                    "question_id": identifier,
                    "historical_blocking": question["blocking"],
                    "durable_ref": durable_ref,
                    "compared_path": path,
                    "path_status": status,
                    "path_reason": reason,
                    "resolution_reference_scope": (
                        "SELECTED_ANCHORED_FINAL_RECEIPTS_ONLY"
                        if origin_bound and question_ref is not None else "NOT_ASSESSED"
                    ),
                    "declared_resolution_receipts": declarations,
                    "current_question_resolution_established": False,
                })
        result["question_evidence"] = {
            "historical_projection_available": projection is not None,
            "questions": questions,
            "questions_omitted": omitted,
            "resolution_reference_search_complete": False,
            "limits": [
                "Historical question rows are not a current task or blocker list.",
                "The cited path status comes from this receipt's existing bounded two-tree comparison, not an independent reread or semantic judgment.",
                "Only explicit resolution references in selected validated final receipts matching committed TARGET bytes and the same declared repository are linked. No chronology or answer verification is inferred.",
                "Missing declarations are not evidence that a question is unanswered; unselected receipts and bounded resolution-reference omissions are not searched.",
            ],
        }


def compare_selected_receipts(
    root: Path, target_ref: str, receipts: list[dict[str, Any]],
    claims: list[dict[str, Any]],
) -> dict[str, Any]:
    """Compose selected receipt, claim and source-entry evidence without an index."""
    require_unredirected_git_environment("receipt continuation comparison")
    if not isinstance(target_ref, str) or not _COMMIT.fullmatch(target_ref):
        raise ValueError("resume comparison requires an exact target Git HEAD")
    if Path(guarded_git_text(root, "rev-parse", "--show-toplevel").strip()).resolve() != root:
        raise ValueError("resume comparison requires the target checkout root")
    results = []
    for receipt in receipts:
        anchor = _receipt_anchor(root, target_ref, receipt)
        projection = receipt["historical_projection"]
        base = (projection or {}).get("source_identity", {}).get("end_ref")
        result: dict[str, Any] = {
            "receipt_path": receipt["path"], "receipt_sha256": receipt["sha256"],
            "receipt_at_target": anchor, "base_ref": base, "target_ref": target_ref,
            "ancestry_status": "UNAVAILABLE", "status": "NOT_ASSESSED",
            "reason": None, "claim_comparisons": [], "path_comparisons": [],
        }
        results.append(result)
        if anchor != "MATCH":
            result["reason"] = "RECEIPT_COMMITTED_ANCHOR_UNAVAILABLE"
            continue
        if (projection["state"] != "final" or not isinstance(base, str)
                or not _COMMIT.fullmatch(base)):
            result["reason"] = "FINAL_RECEIPT_END_REF_REQUIRED"
            continue
        try:
            if guarded_git_text(root, "--no-replace-objects", "cat-file", "-t", base).strip() != "commit":
                raise ValueError("historical ref is not a commit")
        except (ValueError, OSError):
            result["reason"] = "HISTORICAL_COMMIT_UNAVAILABLE"
            continue
        result["ancestry_status"] = (
            "SAME_COMMIT" if base == target_ref else commit_ancestry_status(root, base, target_ref, literal_objects=True)
        )
        prior_claims: list[dict[str, Any]] = []
        claim_status = "NOT_REQUESTED"
        if claims:
            addresses = tuple(row["path"] + "#" + row["claim_id"] for row in claims)
            try:
                prior_claims = claims if base == target_ref else selected_committed_claims(root, base, addresses)
                result["claim_comparisons"] = [
                    _compare_claim(before, after)
                    for before, after in zip(prior_claims, claims, strict=True)
                ]
                claim_status = "OBSERVED"
            except (ValueError, OSError, UnicodeError):
                claim_status = "NOT_ASSESSED"
        result["claim_comparison_status"] = claim_status
        paths, unsupported, omissions = _reference_inventory(
            projection, [("BASE", row) for row in prior_claims]
            + [("TARGET", row) for row in claims],
        )
        selected = tuple(paths)[:_MAX_PATHS]
        result["reference_scope"] = {
            "path_total": len(paths), "returned_path_count": len(selected),
            "omitted_path_count": len(paths) - len(selected),
            "omitted_path_sample": list(paths)[_MAX_PATHS:_MAX_PATHS + 12],
            "unsupported_reference_count": len(unsupported),
            "unsupported_reference_sample": unsupported[:12],
            "receipt_projection_omissions": omissions,
            "selection_order": "NOMINATED_CLAIM_REFERENCES_THEN_RECEIPT_REFERENCES",
        }
        try:
            before = committed_file_entries(root, base, selected, literal_objects=True)
            after = before if base == target_ref else committed_file_entries(root, target_ref, selected, literal_objects=True)
        except (ValueError, OSError, UnicodeError):
            result["reason"] = "COMMITTED_ENTRY_COMPARISON_UNAVAILABLE"
            continue
        rows = [_path_comparison(path, paths[path], before[path], after[path]) for path in selected]
        result["path_comparisons"] = rows
        counts: dict[str, int] = {}
        for row in rows:
            counts[row["status"]] = counts.get(row["status"], 0) + 1
        result["path_status_counts"] = counts
        result["status"] = "OBSERVED"
        # Successful inspection does not imply complete historical evidence.
        result["partial"] = bool(
            any(omissions.values()) or len(paths) > len(selected) or unsupported
            or any(row["status"] == "NOT_ASSESSED" for row in rows)
            or claim_status == "NOT_ASSESSED"
            or any(row["status"] == "NOT_ASSESSED" for row in result["claim_comparisons"])
        )
    _attach_question_evidence(receipts, results)
    return {
        "basis": "EXPLICIT_RECEIPT_END_REF_AND_SAMPLED_TARGET_COMMITTED_TREES",
        "target_ref": target_ref, "receipts": results,
        "semantic_currentness_established": False,
        "historical_verification_established": False,
        "action_authorized": False,
        "limits": list(_LIMITS),
    }


def _require_indexed_history_compatible(root: Path) -> None:
    """The existing derived-index builder has a different acquisition contract."""
    require_unredirected_git_environment("indexed continuation comparison")
    if ("GIT_REPLACE_REF_BASE" in os.environ
            or guarded_git_text(root, "replace", "-l").strip()
            or history_has_graft_override(root)):
        raise ValueError("indexed continuation comparison unavailable with Git replacements or grafts; use literal receipt and claim evidence")


def compare_selected_knowledge(
    root: Path, comparison: dict[str, Any], claims: list[dict[str, Any]],
    *, goal_opportunity_focus: str | None = None,
    capability_opportunity_focus: str | None = None,
) -> dict[str, Any]:
    """Optional indexed enrichment of already anchored historical comparisons.

    One existing workspace-changes call per distinct committed pair. Reuse
    a checked TARGET only within this request; verify each different BASE.
    Do not require indexed knowledge for the literal source/receipt comparison.
    """
    from .workspace_knowledge import _SharedWorkspaceChangesTarget, run_workspace_changes

    identifiers = tuple(dict.fromkeys(row["claim_id"] for row in claims))
    if goal_opportunity_focus is not None and not any(
        row["claim_id"] == goal_opportunity_focus and row["status"] == "PROJECTED"
        and (row.get("claim") or {}).get("kind") == "goal" for row in claims
    ):
        raise ValueError("resume goal opportunity focus requires an explicitly nominated committed goal claim")
    if capability_opportunity_focus is not None and not any(
        row["claim_id"] == capability_opportunity_focus and row["status"] == "PROJECTED"
        and (row.get("claim") or {}).get("kind") == "capability" for row in claims
    ):
        raise ValueError("resume capability opportunity focus requires an explicitly nominated committed capability claim")
    target = comparison["target_ref"]
    grouped: dict[str, list[str]] = {}
    skipped = []
    for row in comparison["receipts"]:
        # Entry comparison can fail independently of the exact operand
        # anchors. Permit indexed recovery when those anchors were available.
        if row["status"] == "OBSERVED" or row["reason"] == "COMMITTED_ENTRY_COMPARISON_UNAVAILABLE":
            grouped.setdefault(row["base_ref"], []).append(row["receipt_path"])
        else:
            skipped.append({"receipt_path": row["receipt_path"], "reason": row["reason"]})
    pairs = []
    with ExitStack() as stack:
        shared_target = _SharedWorkspaceChangesTarget(stack) if len(grouped) > 1 else None
        for base, receipt_paths in grouped.items():
            item: dict[str, Any] = {
                "base_ref": base, "target_ref": target,
                "receipt_paths": receipt_paths, "status": "NOT_ASSESSED",
                "evolution": None,
            }
            pairs.append(item)
            try:
                _require_indexed_history_compatible(root)
                payload = run_workspace_changes(
                    repo=root, base_ref=base, ref=target,
                    claim_set_focus=identifiers, limit=25,
                    **({"_shared_target": shared_target} if shared_target is not None else {}),
                    **({"capability_opportunity_focus": capability_opportunity_focus}
                       if capability_opportunity_focus is not None else {}),
                    **({"goal_opportunity_focus": goal_opportunity_focus,
                        "include_goal_capability_evolution": True}
                       if goal_opportunity_focus is not None else {}),
                )
                _require_indexed_history_compatible(root)
                if (payload["workspace_comparison"]["base_ref"] != base
                        or payload["workspace_comparison"]["target_ref"] != target):
                    raise ValueError("indexed comparison operand identity mismatch")
                item.update(
                    status="OBSERVED", evolution=payload["claim_set_evolution"],
                    base_index=payload["workspace_base_index"],
                    target_index=payload["workspace_index"],
                    partial=bool(payload["claim_set_evolution"]["truncated"]
                                 or payload["claim_set_evolution"]["unassessed_focus_ids"]),
                )
                if goal_opportunity_focus is not None:
                    item["goal_opportunity_evolution"] = payload["goal_opportunity_evolution"]
                    item["partial"] = bool(item["partial"] or item["goal_opportunity_evolution"]["truncated"])
                if capability_opportunity_focus is not None:
                    item["capability_opportunity_evolution"] = payload["capability_opportunity_evolution"]
                    item["partial"] = bool(item["partial"] or item["capability_opportunity_evolution"]["truncated"])
            except (ValueError, OSError, UnicodeError) as exc:
                item.update(reason="INDEXED_COMPARISON_UNAVAILABLE", detail=str(exc)[:240])
    return {
        "basis": "EXPLICIT_CLAIM_IDS_OVER_ANCHORED_COMMITTED_INDEX_PAIRS",
        "requested_claim_ids": list(identifiers),
        **({"goal_opportunity_focus": goal_opportunity_focus}
           if goal_opportunity_focus is not None else {}),
        **({"capability_opportunity_focus": capability_opportunity_focus}
           if capability_opportunity_focus is not None else {}),
        "per_delta_limit": 25, "comparisons": pairs, "skipped_receipts": skipped,
        "semantic_truth_established": False, "action_authorized": False,
        "limits": [
            "Optional full committed semantic index build/reuse; independent of the no-index literal source comparison. Detected Git replacement or graft configurations leave indexed enrichment unassessed; existing cache/source contracts otherwise remain unchanged.",
            "Same nominated ID is compared across the indexed repository, not restricted to its original pack address.",
            "Selected receipt anchors supply operand identities, not proof of chronological continuity or historical correctness.",
            "Union of direct authored neighborhoods only. Changed links and supporting sources invite re-inspection, not automatic invalidation.",
            "Unassessed IDs, skipped receipts, unavailable indexes and omitted rows are not clearance. No worktree source bytes are indexed.",
            "No semantic truth, current applicability, automatic selection or action authority is established.",
        ] + ([
            "Explicitly nominated goal: additionally compare authored direct and one-specialized-goal opportunity membership and retained-member required-capability routes within the same indexed pair.",
            "Membership and documentary route changes are distinct reinspection signals, not creation, feasibility, enabling effect, realization or selection verdicts. Read the scoped counts, omissions and limits separately.",
        ] if goal_opportunity_focus is not None else []) + ([
            "Explicitly nominated capability: additionally compare the authored origin and prerequisite roles of linked opportunities within the same indexed pair.",
            "Role membership, authored field changes, and capability/record presence are distinct reinspection signals, not inferred emergence, causal enablement, necessity, feasibility, realization or authority.",
        ] if capability_opportunity_focus is not None else []),
    }
