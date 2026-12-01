"""Contrast two explicit interventions against one exact developmental BASE.

Compose already verified disposable rehearsals. Never take user-authored
rehearsal JSON as evidence, reuse admission across candidates, or infer which
candidate should be chosen.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .patch_rehearsal import rehearse_patch


def _path_contrast(a: dict, b: dict) -> list[dict]:
    left = {row["path"]: row for row in a["files"]}
    right = {row["path"]: row for row in b["files"]}
    def source(row: dict | None) -> dict | None:
        if row is None:
            return None
        return {key: row[key] for key in ("before_sha256", "after_sha256", "python_syntax")}

    rows = []
    for path in sorted(left.keys() | right.keys()):
        x, y = left.get(path), right.get(path)
        if x is not None and y is not None:
            if x["before_sha256"] != y["before_sha256"]:
                raise ValueError("paired rehearsal BASE preimages disagree")
            contrast = ("SAME_CANDIDATE_BYTES" if x["after_sha256"] == y["after_sha256"]
                        else "DIFFERENT_CANDIDATE_BYTES")
        else:
            contrast = "A_ONLY_PATCH_PATH" if x is not None else "B_ONLY_PATCH_PATH"
        rows.append({"path": path, "contrast": contrast, "a": source(x), "b": source(y)})
    return rows


def _reference_contrast(a: dict, b: dict) -> list[dict]:
    left, right = a["structured_refs"], b["structured_refs"]
    def identity(row: dict) -> tuple[str, str, str]:
        return row["kind"], row["value"], row["raw"]

    if list(map(identity, left)) != list(map(identity, right)):
        raise ValueError("paired rehearsal parsed BASE revisit references disagree")
    rows = []
    for x, y in zip(left, right):
        if "NOT_ASSESSED" in (x["status"], y["status"]):
            comparison = "NOT_ASSESSED"
        elif x["status"] != y["status"]:
            comparison = "DIFFERENT_REFERENCE_STATUS"
        else:
            comparison = "SAME_REFERENCE_STATUS_ONLY"
        definition_a, definition_b = x["definition_pair"], y["definition_pair"]
        source_comparison = ast_comparison = "NOT_ASSESSED"
        if definition_a is not None and definition_b is not None:
            if definition_a["before"] != definition_b["before"]:
                raise ValueError("paired rehearsal BASE definition operands disagree")
            source_comparison = (
                "SAME_EXACT_SOURCE" if definition_a["after"]["source_sha256"] ==
                definition_b["after"]["source_sha256"] else "DIFFERENT_EXACT_SOURCE"
            )
            ast_comparison = (
                "SAME_AST_DIGEST" if definition_a["after"]["ast_sha256"] ==
                definition_b["after"]["ast_sha256"] else "DIFFERENT_AST_DIGEST"
            )
        rows.append({
            "kind": x["kind"], "value": x["value"], "raw": x["raw"],
            "status_contrast": comparison,
            "candidate_definition_source_contrast": source_comparison,
            "candidate_definition_ast_contrast": ast_comparison,
            "a": x, "b": y,
        })
    return rows


def rehearse_intervention_contrast(
    *, repo: str | Path, ref: str, patch_a: str | Path, patch_b: str | Path,
    possibility: str, decision_focus: str, claim_evidence_set: tuple[str, ...] = (),
    limit: int = 25,
) -> dict[str, Any]:
    """Return paired path/premise evidence, not a candidate ranking or verdict."""
    # Require an immutable commit address, not a moving branch resolved twice.
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", ref):
        raise ValueError("patch rehearsal contrast requires an exact committed BASE SHA")
    a, b = (
        rehearse_patch(
            repo=repo, ref=ref, patch_file=patch, possibility=possibility,
            decision_focus=decision_focus, include_possibility_revisit=True,
            claim_evidence_set=claim_evidence_set, limit=limit,
        )
        for patch in (patch_a, patch_b)
    )
    if a["base_ref"] != ref or b["base_ref"] != ref or a["repository"] != b["repository"]:
        raise ValueError("paired rehearsal BASE identity disagrees")
    if a["patch_sha256"] == b["patch_sha256"]:
        raise ValueError("patch rehearsal contrast requires distinct patch bytes")
    decision_a, decision_b = a["review"]["decision_focus"], b["review"]["decision_focus"]
    invariant_keys = ("working_source_overlap", "truncated")
    shared_decision = {k: v for k, v in decision_a.items() if k not in invariant_keys}
    if (shared_decision != {k: v for k, v in decision_b.items() if k not in invariant_keys}
            or shared_decision["decision"]["id"] != decision_focus):
        raise ValueError("paired rehearsal BASE decision operands disagree")
    possibility_a, possibility_b = a["possibility_context"], b["possibility_context"]
    ecology = possibility_a["possibility_ecology"]
    if (ecology != possibility_b["possibility_ecology"]
            or ecology["focus"]["claim_id"] != possibility):
        raise ValueError("paired rehearsal BASE possibility operands disagree")
    revisit_a, revisit_b = a["candidate_possibility_revisit"], b["candidate_possibility_revisit"]
    for report, revisit in ((a, revisit_a), (b, revisit_b)):
        if (revisit["base_ref"] != ref or revisit["patch_sha256"] != report["patch_sha256"]
                or revisit["possibility_id"] != possibility):
            raise ValueError("paired rehearsal revisit operand identity disagrees")
    condition_keys = ("possibility_id", "condition_source_ref", "revisit_when",
                      "unparsed_refs", "unstructured_text")
    condition = {key: revisit_a[key] for key in condition_keys}
    if condition != {key: revisit_b[key] for key in condition_keys}:
        raise ValueError("paired rehearsal BASE revisit condition disagrees")

    def candidate(report: dict, decision: dict, context: dict, revisit: dict) -> dict:
        claims = report.get("candidate_claim_set_evidence")
        if claim_evidence_set and (claims is None or claims["claim_ids"] != list(claim_evidence_set)):
            raise ValueError("paired rehearsal claim evidence nominations disagree")
        return {
            "patch_sha256": report["patch_sha256"], "patch_bytes": report["patch_bytes"],
            "application": report["application"],
            "review_scope": report["review"]["review_scope"],
            "review_truncated": report["review"]["truncated"],
            "decision_working_source_overlap": decision["working_source_overlap"],
            "decision_truncated": decision["truncated"],
            "possibility_patch_path_context": context["patch_path_context"],
            "possibility_context_truncated": context["truncated"],
            "revisit_assessment": revisit["assessment"],
            "revisit_coverage_status": revisit["coverage_status"],
            "revisit_truncated": revisit["truncated"],
            "claim_set_evidence": claims,
        }

    return {
        "code": "SEMANTIC_PATCH_REHEARSAL_CONTRAST",
        "base_ref": ref, "repository": a["repository"], "limit": limit,
        "shared_base_decision": shared_decision,
        "shared_base_possibility_ecology": ecology,
        "shared_base_revisit_condition": condition,
        "path_contrast": _path_contrast(a, b),
        "reference_contrast": _reference_contrast(revisit_a, revisit_b),
        "candidate_a": candidate(a, decision_a, possibility_a, revisit_a),
        "candidate_b": candidate(b, decision_b, possibility_b, revisit_b),
        "active_checkout_patch_applied": False, "target_code_executed": False,
        "tests_executed": False, "patched_bytes_indexed": False,
        "semantic_truth_established": False, "selection_performed": False,
        "action_authorized": False,
        "explicit_limits": [
            "Two distinct explicit ordinary text patches independently rehearse against one immutable BASE with the same nominations and bounds. No verification trust or candidate overlay is reused across rehearsals.",
            "Shared BASE operands must compare equal; candidate-specific path and working overlap evidence remains separate. Generic review records and ordinary definition inventories are not reproduced; run each ordinary rehearsal for those details.",
            "Both sides' patch-path digests and syntax observations are reported; an absent patch path is not a verified invariant source read. Reference contrast aligns only the original parsed structured condition references; unassessed or absent definition operands are not equality evidence.",
            "Claim sets, when nominated, retain each candidate's independent source observations, authored-entry assessments, omissions and read budget. Shared paths or equal reference statuses do not establish semantic equivalence or independent corroboration.",
            "Neither runtime effects, feasibility, adequacy, ranking, semantic reconsideration, acceptance nor authorization is established.",
        ],
    }
