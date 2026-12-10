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
from .semantic_architecture.source_relationships import (
    _compare_route_observations, validate_candidate_route_pairs,
)


def _base_snapshot_comparison(a: dict, b: dict) -> dict[str, Any]:
    """Compare the actual verified review operands, not checkout trees or truth."""

    def operand(report: dict) -> dict:
        review = report["review"]
        index = review.get("workspace_index") or {}
        return {
            **{key: index.get(key) for key in (
                "repository", "indexed_ref", "snapshot_digest", "index_state",
                "build_source", "stored_build_source", "build_provenance",
                "build_provenance_note",
            )},
            "source_scope": review.get("source_scope"),
        }

    left, right = operand(a), operand(b)
    comparable = all(
        item["repository"] == report["repository"]
        and item["indexed_ref"] == report["base_ref"]
        and isinstance(item["snapshot_digest"], str)
        and re.fullmatch(r"[0-9a-f]{64}", item["snapshot_digest"])
        for item, report in ((left, a), (right, b))
    )
    assessment = "NOT_ASSESSED"
    if comparable:
        assessment = (
            "SAME_SNAPSHOT_DIGEST" if left["snapshot_digest"] == right["snapshot_digest"]
            else "DIFFERENT_SNAPSHOT_DIGEST"
        )
    # Preserve each producer's acquisition statement. Equal digests alone
    # cannot establish independent acquisition or equal worktree preimages.
    return {
        "a": left, "b": right,
        "assessment": assessment,
        "independent_corroboration_established": False,
        "checkout_wide_byte_equivalence_established": False,
        "semantic_truth_established": False,
        "note": (
            "Compares the checked BASE semantic snapshot digests from the two "
            "review transactions. The digest covers bounded indexed records, "
            "scope and limits, not all committed or materialized source bytes "
            "or acquisition provenance. A difference warrants inspecting the "
            "actual source/profile and configuration; no cause is inferred. "
            "Missing or unbound digest evidence is NOT_ASSESSED. Existing "
            "nominated BASE equality and candidate preimage checks still apply."
        ),
    }


def _path_contrast(a: dict, b: dict) -> list[dict]:
    left = {row["path"]: row for row in a["files"]}
    right = {row["path"]: row for row in b["files"]}
    def source(row: dict | None) -> dict | None:
        if row is None:
            return None
        return {
            **{key: row[key] for key in ("before_sha256", "after_sha256", "python_syntax")},
            **({"change_kind": row["change_kind"]} if "change_kind" in row else {}),
        }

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


def _claim_evidence_contrast(
    a: dict, b: dict, nominations: tuple[str, ...],
) -> dict[str, Any]:
    """Align returned source witnesses, not the semantic standing of claims.

    Both inputs are the reports produced by this invocation's independent
    rehearsals. Do not compare unbound evidence or fill missing operands from
    the other candidate. The original per-candidate reports retain their limits.
    """
    def operands(report: dict) -> tuple[dict, dict]:
        evidence = report.get("candidate_claim_set_evidence")
        if (evidence is None or evidence["base_ref"] != report["base_ref"]
                or evidence["patch_sha256"] != report["patch_sha256"]
                or evidence["claim_ids"] != list(nominations)
                or [row["claim_id"] for row in evidence["claims"]] != list(nominations)):
            raise ValueError("paired rehearsal claim evidence operands disagree")
        return (
            {row["claim_id"]: row for row in evidence["claims"]},
            {row["path"]: row for row in report["files"]},
        )

    left, files_a = operands(a)
    right, files_b = operands(b)

    def digest(value: Any) -> bool:
        return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None

    def observation(row: dict | None) -> dict:
        if row is None:
            return {"status": "NOT_RETURNED", "role": None,
                    "base_sha256": None, "overlay_sha256": None}
        return {key: row[key] for key in (
            "status", "role", "base_sha256", "overlay_sha256", "basis", "reason",
        )}

    # Retain definition evidence from the *same* verified candidate files
    # rather than performing another rehearsal or guessing from change status.
    definition_context: dict[str, dict] = {}

    def retain_definition(
        path: str, claim_id: str, side: str, row: dict | None, files: dict,
    ) -> None:
        changed = files.get(path)
        if (row is None or row["status"] != "CHANGED" or changed is None
                or not digest(row["base_sha256"]) or not digest(row["overlay_sha256"])
                or row["base_sha256"] != changed["before_sha256"]
                or row["overlay_sha256"] != changed["after_sha256"]
                or "definition_changes" not in changed):
            return
        entry = definition_context.setdefault(path, {
            "path": path, "a": None, "b": None,
        })
        if entry[side] is None:
            entry[side] = {
                "claim_ids": [],
                "before_sha256": changed["before_sha256"],
                "after_sha256": changed["after_sha256"],
                "definition_changes": changed["definition_changes"],
            }
        if claim_id not in entry[side]["claim_ids"]:
            entry[side]["claim_ids"].append(claim_id)

    claims = []
    for claim_id in nominations:
        x, y = left[claim_id], right[claim_id]
        base_comparison = "NOT_ASSESSED"
        if (x["base_claim"] is not None and y["base_claim"] is not None
                and x["authored_pack"] is not None and y["authored_pack"] is not None):
            base_comparison = (
                "SAME_RETURNED_BASE_CLAIM_PROJECTION"
                if x["base_claim"] == y["base_claim"] and x["authored_pack"] == y["authored_pack"]
                else "DIFFERENT_RETURNED_BASE_CLAIM_PROJECTION"
            )
        sx = {row["path"]: row for row in x["sources"]}
        sy = {row["path"]: row for row in y["sources"]}
        rows = []
        for path in sorted(sx.keys() | sy.keys()):
            u, v = sx.get(path), sy.get(path)
            before = after = "NOT_ASSESSED"
            if (base_comparison == "SAME_RETURNED_BASE_CLAIM_PROJECTION"
                    and u is not None and v is not None and u["role"] == v["role"]
                    and digest(u["base_sha256"]) and digest(v["base_sha256"])):
                before = (
                    "SAME_BASE_FINGERPRINT" if u["base_sha256"] == v["base_sha256"]
                    else "DIFFERENT_BASE_FINGERPRINT"
                )
                if (before == "SAME_BASE_FINGERPRINT"
                        and u["status"] in {"CHANGED", "BYTE_IDENTICAL"}
                        and v["status"] in {"CHANGED", "BYTE_IDENTICAL"}
                        and digest(u["overlay_sha256"]) and digest(v["overlay_sha256"])):
                    after = (
                        "SAME_OBSERVED_CANDIDATE_BYTES"
                        if u["overlay_sha256"] == v["overlay_sha256"]
                        else "DIFFERENT_OBSERVED_CANDIDATE_BYTES"
                    )
            rows.append({
                "path": path, "base_fingerprint_comparison": before,
                "candidate_byte_comparison": after,
                "a": observation(u), "b": observation(v),
            })
            retain_definition(path, claim_id, "a", u, files_a)
            retain_definition(path, claim_id, "b", v, files_b)
        claims.append({
            "claim_id": claim_id, "base_claim_projection_comparison": base_comparison,
            "a": {
                "status": x["status"], "authored_pack": x["authored_pack"],
                "authored_record_assessment": x["authored_record_assessment"],
                "source_path_total": x["source_path_total"],
                "source_paths_omitted": x["source_paths_omitted"],
                "complete_for_indexed_local_sources": x["complete_for_indexed_local_sources"],
            },
            "b": {
                "status": y["status"], "authored_pack": y["authored_pack"],
                "authored_record_assessment": y["authored_record_assessment"],
                "source_path_total": y["source_path_total"],
                "source_paths_omitted": y["source_paths_omitted"],
                "complete_for_indexed_local_sources": y["complete_for_indexed_local_sources"],
            },
            "returned_source_comparisons": rows,
        })
    return {
        "scope": "PAIRED_NOMINATED_BASE_CLAIM_RETURNED_SOURCE_WITNESSES",
        "base_ref": a["base_ref"],
        "patch_sha256_a": a["patch_sha256"], "patch_sha256_b": b["patch_sha256"],
        "claim_ids": list(nominations), "claims": claims,
        "changed_support_definition_context": [
            definition_context[path] for path in sorted(definition_context)
        ],
        "semantic_truth_established": False, "selection_performed": False,
        "action_authorized": False,
        "limits": [
            "Aligns only the nominated claims' returned local source paths. A missing row is NOT_RETURNED, not an invariant or absent source. Inspect each candidate's original claim context and omissions.",
            "Candidate bytes compare only for equal returned BASE claim projections, source roles and BASE fingerprints with two verified byte observations. Equal projection fields are not equality of full authored records or BASE snapshots.",
            "Authored-record assessments remain separate; equal change flags do not compare candidate authored-entry contents. A changed supporting source is not changed claim meaning, value or truth.",
            "Definition context is reused only from matching changed-file evidence in the same candidate. It retains bounded per-side top-level observations, not an exhaustive or paired definition comparison. Null is not absence of a definition or proof of invariance.",
        ],
    }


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


def _default_literal_contrast(a: dict, b: dict) -> dict[str, Any]:
    """Align explicit parameter names and compare only observed literal syntax."""
    if (a["status"] != "OBSERVED_DECLARATION" or b["status"] != "OBSERVED_DECLARATION"
            or "authored_default_literals" not in a or "authored_default_literals" not in b):
        return {"assessment": "NOT_ASSESSED", "parameters": []}
    left, right = ({row["parameter"]: row for row in side["authored_default_literals"]}
                   for side in (a, b))
    parameters_a, parameters_b = ({row["name"] for key in ("positional", "keyword_only") for row in side[key]}
                                   for side in (a, b))
    rows = []
    for name in sorted(left.keys() | right.keys()):
        x, y = left.get(name), right.get(name)
        assessment = "NOT_COMPARABLE"
        if name in parameters_a and name in parameters_b:
            if x is None or y is None:
                assessment = "DEFAULT_ONLY_A" if x is not None else "DEFAULT_ONLY_B"
            elif x["status"] == y["status"] == "OBSERVED_LITERAL":
                assessment = ("SAME_LITERAL_SYNTAX" if x["literal_expression"] == y["literal_expression"]
                              else "DIFFERENT_LITERAL_SYNTAX")
        rows.append({"parameter": name, "assessment": assessment,
                     "a": x, "b": y, "parameter_present_a": name in parameters_a,
                     "parameter_present_b": name in parameters_b})
    return {"assessment": "OBSERVED_DECLARATIONS", "parameters": rows}


def _contract_focus_contrast(
    a: dict, b: dict, focuses_a: tuple[str, ...], focuses_b: tuple[str, ...],
) -> list[dict]:
    """Align only identical nominated declarations, never distinct roles or calls."""
    def by_focus(report: dict, nominations: tuple[str, ...]) -> dict:
        observed = report.get("candidate_call_contract_set")
        if not nominations:
            if observed is not None:
                raise ValueError("unexpected paired rehearsal contract set")
            return {}
        if (observed is None or observed["base_ref"] != report["base_ref"]
                or observed["patch_sha256"] != report["patch_sha256"]):
            raise ValueError("paired rehearsal contract operand identity disagrees")
        rows = observed["focuses"]
        if [row["path"] + "#" + row["symbol"] for row in rows] != list(nominations):
            raise ValueError("paired rehearsal contract nominations disagree")
        return {(row["path"], row["symbol"]): row["context"]["signatures"] for row in rows}

    left, right = by_focus(a, focuses_a), by_focus(b, focuses_b)
    rows = []
    shape_keys = ("positional", "keyword_only", "variadic_positional", "variadic_keyword")
    for path, symbol in sorted(left.keys() | right.keys()):
        x, y = left.get((path, symbol)), right.get((path, symbol))
        base_comparison = shape_comparison = "NOT_ASSESSED"
        default_comparison: dict[str, Any] = {"assessment": "NOT_ASSESSED", "parameters": []}
        if x is not None and y is not None:
            if x["base"] != y["base"]:
                raise ValueError("paired rehearsal BASE contract operands disagree")
            base_comparison = "SAME_BASE_OPERAND"
            default_comparison = _default_literal_contrast(x["candidate"], y["candidate"])
            if x["candidate"]["status"] == y["candidate"]["status"] == "OBSERVED_DECLARATION":
                shape_comparison = (
                    "SAME_REPORTED_DECLARATION_SHAPE"
                    if all(x["candidate"][key] == y["candidate"][key] for key in shape_keys)
                    else "DIFFERENT_REPORTED_DECLARATION_SHAPE"
                )
        rows.append({
            "path": path, "symbol": symbol,
            "a": x["candidate"]["status"] if x is not None else "NOT_NOMINATED",
            "b": y["candidate"]["status"] if y is not None else "NOT_NOMINATED",
            "base_operand_comparison": base_comparison,
            "candidate_declaration_shape_contrast": shape_comparison,
            "candidate_default_literal_contrast": default_comparison,
        })
    return rows


def compare_component_contracts(
    component: dict, joint: dict, focuses: tuple[str, ...],
    component_files: dict[str, dict], joint_files: dict[str, dict],
) -> list[dict]:
    """Compare independently observed calls in identical contributed file versions.

    Unlike BASE-to-overlay reference comparison, the exact candidate file
    version is retained in the union. Match only unique reported syntactic
    locations within that verified contribution; do not infer missing calls.
    """
    if (component["base_ref"] != joint["base_ref"]
            or component["repository"] != joint["repository"]
            or any(path not in joint_files
                   or row["after_sha256"] != joint_files[path]["after_sha256"]
                   for path, row in component_files.items())):
        raise ValueError("component contract comparison requires verified joint source correspondence")
    rows = _contract_focus_contrast(component, joint, focuses, focuses)
    left = {(r["path"], r["symbol"]): r["context"]
            for r in component["candidate_call_contract_set"]["focuses"]}
    right = {(r["path"], r["symbol"]): r["context"]
             for r in joint["candidate_call_contract_set"]["focuses"]}

    def occurrences(context: dict) -> tuple[dict, int, int]:
        indexed: dict[tuple[str, int, int], list[dict]] = {}
        unavailable = 0
        for group in context["call_groups"]:
            if (group["scope"] not in ("SAME_FILE", "OTHER_CHANGED_FILES")
                    or group["origin"] != "DISPOSABLE_CANDIDATE_OVERLAY"):
                continue
            for call in group["calls"]:
                path = call["path"]
                if path not in component_files:
                    continue
                digest = call["source_sha256"]
                if digest is None or call["call_shape"] is None:
                    unavailable += 1
                    continue
                if digest != component_files[path]["after_sha256"]:
                    raise ValueError("component call witness source does not match verified candidate file")
                key = (path, call["line"], call["column"])
                indexed.setdefault(key, []).append(call)
        ambiguous = sum(len(calls) for calls in indexed.values() if len(calls) != 1)
        return ({key: calls[0] for key, calls in indexed.items() if len(calls) == 1},
                unavailable, ambiguous)

    for row in rows:
        key = (row["path"], row["symbol"])
        a, a_unavailable, a_ambiguous = occurrences(left[key])
        b, b_unavailable, b_ambiguous = occurrences(right[key])
        matches = []
        for occurrence in sorted(a.keys() & b.keys()):
            x, y = a[occurrence], b[occurrence]
            if any(x[field] != y[field] for field in ("source_sha256", "callee", "call_shape")):
                raise ValueError("identical contributed source has inconsistent reported call syntax")
            matches.append({
                "path": x["path"], "line": x["line"], "column": x["column"],
                "source_sha256": x["source_sha256"], "callee": x["callee"],
                "call_shape": x["call_shape"],
                "component_evidence_refs": x["evidence_refs"],
                "joint_evidence_refs": y["evidence_refs"],
                "component_assessment": x["against_candidate"],
                "joint_assessment": y["against_candidate"],
                "assessment_changed": x["against_candidate"] != y["against_candidate"],
            })
        # A/B are the component and the independently rehearsed union here.
        # Retain the existing declaration comparison while identifying its roles.
        row["component_declaration_status"] = row.pop("a")
        row["joint_declaration_status"] = row.pop("b")
        row["same_contributed_call_witnesses"] = {
            "matched_count": len(matches), "matches": matches,
            "component_unmatched_unique_count": len(a.keys() - b.keys()),
            "joint_unmatched_unique_count": len(b.keys() - a.keys()),
            "component_unavailable_count": a_unavailable,
            "joint_unavailable_count": b_unavailable,
            "component_ambiguous_count": a_ambiguous,
            "joint_ambiguous_count": b_ambiguous,
        }
    return rows


def _source_route_contrast(
    a: dict, b: dict, pairs: tuple[tuple[str, str], ...],
) -> list[dict]:
    """Compare independently rehearsed candidate witnesses, not dependencies."""
    left, right = a["candidate_source_routes"], b["candidate_source_routes"]
    for report, routes in ((a, left), (b, right)):
        if (routes["base_ref"] != report["base_ref"]
                or routes["patch_sha256"] != report["patch_sha256"]
                or (routes["max_hops_per_side"], routes["max_files_per_side"]) != (6, 80)
                or tuple((row["from_path"], row["to_path"]) for row in routes["routes"]) != pairs):
            raise ValueError("paired candidate source route operands disagree")
    rows = []
    for x, y in zip(left["routes"], right["routes"]):
        if x["base"] != y["base"]:
            raise ValueError("paired source route BASE observations disagree")
        status, same_sequence, hop_delta = _compare_route_observations(
            x["candidate"], y["candidate"],
        )
        rows.append({
            "from_path": x["from_path"], "to_path": x["to_path"],
            "a_status": x["candidate"]["status"], "b_status": y["candidate"]["status"],
            "comparison_status": status.replace("BASE_WITNESS", "A_WITNESS")
                .replace("TARGET_WITNESS", "B_WITNESS")
                .replace("BASE_NO_WITNESS", "A_NO_WITNESS")
                .replace("TARGET_NO_WITNESS", "B_NO_WITNESS"),
            "same_witness_path_sequence": same_sequence,
            "b_minus_a_witness_hop_count": hop_delta,
        })
    return rows


def rehearse_intervention_contrast(
    *, repo: str | Path, ref: str, patch_a: str | Path, patch_b: str | Path,
    possibility: str | None = None, decision_focus: str | None = None,
    claim_evidence_set: tuple[str, ...] = (),
    limit: int = 25,
    knowledge_proposal_a: str | None = None, knowledge_proposal_b: str | None = None,
    knowledge_update_a: str | None = None, knowledge_update_b: str | None = None,
    knowledge_pack_set_a: tuple[str, ...] = (), knowledge_pack_set_b: tuple[str, ...] = (),
    allow_source_additions_a: bool = False, allow_source_additions_b: bool = False,
    call_contract_focuses_a: tuple[str, ...] = (),
    call_contract_focuses_b: tuple[str, ...] = (),
    include_unchanged_contract_consumers_a: bool = False,
    include_unchanged_contract_consumers_b: bool = False,
    source_route_pairs: tuple[tuple[str, str], ...] = (),
    scene_focuses: tuple[str, ...] = (), scene_resource: str | None = None,
    scene_node_properties: tuple[str, ...] = (), scene_project_root: str = ".",
    design_claims: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Return paired path evidence and explicitly requested premise context, not a ranking.

    Each side independently nominates its structural admission and preflight
    mode; the other side's knowledge or staged evidence is never borrowed.
    """
    # Require an immutable commit address, not a moving branch resolved twice.
    if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", ref):
        raise ValueError("patch rehearsal contrast requires an exact committed BASE SHA")
    if scene_focuses or scene_resource is not None or scene_node_properties or scene_project_root != ".":
        from .semantic_architecture.godot_scene import validate_scene_rehearsal
        validate_scene_rehearsal(scene_focuses, scene_resource, scene_node_properties, scene_project_root)
    if source_route_pairs:
        validate_candidate_route_pairs(source_route_pairs)
    def mode(
        proposal: str | None, update: str | None, packs: tuple[str, ...],
        additions: bool,
    ) -> dict[str, Any]:
        # Rehearsal owns path, pack and structural admission. Reject competing
        # modes before either candidate begins materialization.
        if sum((proposal is not None, update is not None, bool(packs), additions)) > 1:
            raise ValueError("each contrast side requires at most one structural rehearsal mode")
        if proposal is not None:
            return {"knowledge_proposal": proposal}
        if update is not None:
            return {"knowledge_update": update}
        if packs:
            return {"knowledge_pack_set": packs}
        if additions:
            return {"allow_source_additions": True}
        return {}

    mode_a = mode(
        knowledge_proposal_a, knowledge_update_a, knowledge_pack_set_a, allow_source_additions_a,
    )
    mode_b = mode(
        knowledge_proposal_b, knowledge_update_b, knowledge_pack_set_b, allow_source_additions_b,
    )
    if design_claims:
        from .semantic_architecture.prospective_knowledge import validate_design_claims
        validate_design_claims(design_claims)
        if not all(any(key in side for key in ("knowledge_proposal", "knowledge_update", "knowledge_pack_set"))
                   for side in (mode_a, mode_b)):
            raise ValueError("--design-claim requires knowledge co-design on both sides")
    if ((include_unchanged_contract_consumers_a and not call_contract_focuses_a)
            or (include_unchanged_contract_consumers_b and not call_contract_focuses_b)):
        raise ValueError("unchanged contract consumers require contract nominations on that contrast side")
    # Common question and BASE do not imply common implementation foci.
    a, b = (
        rehearse_patch(
            repo=repo, ref=ref, patch_file=patch, possibility=possibility,
            decision_focus=decision_focus, include_possibility_revisit=possibility is not None,
            claim_evidence_set=claim_evidence_set, limit=limit, **options,
            **({"source_route_pairs": source_route_pairs} if source_route_pairs else {}),
            **({"design_claims": design_claims} if design_claims else {}),
            **({"scene_focuses": scene_focuses, "scene_resource": scene_resource,
                "scene_node_properties": scene_node_properties, "scene_project_root": scene_project_root}
               if scene_focuses else {}),
            **({"call_contract_focuses": focuses,
                "include_unchanged_contract_consumers": unchanged} if focuses else {}),
        )
        for patch, options, focuses, unchanged in (
            (patch_a, mode_a, call_contract_focuses_a, include_unchanged_contract_consumers_a),
            (patch_b, mode_b, call_contract_focuses_b, include_unchanged_contract_consumers_b),
        )
    )
    if a["base_ref"] != ref or b["base_ref"] != ref or a["repository"] != b["repository"]:
        raise ValueError("paired rehearsal BASE identity disagrees")
    if a["patch_sha256"] == b["patch_sha256"]:
        raise ValueError("patch rehearsal contrast requires distinct patch bytes")
    if design_claims:
        for report in (a, b):
            context = report["candidate_design_context"]
            if "candidate_knowledge_set" in report:
                preflight = report["candidate_knowledge_set"]
                expected = [{key: row[key] for key in ("proposal", "proposal_sha256")}
                            for row in preflight["proposals"]]
                same_scope = context.get("selected_packs") == expected
            else:
                preflight = report["candidate_knowledge"]
                same_scope = (context.get("selected_pack") == preflight["proposal"]
                              and context.get("proposal_sha256") == preflight["proposal_sha256"])
            if (context["base_ref"] != ref or context["patch_sha256"] != report["patch_sha256"]
                    or not same_scope
                    or context["candidate_preflight_status"] != preflight["status"]
                    or [row["claim_id"] for row in context["nominations"]] != list(design_claims)):
                raise ValueError("paired candidate design operands disagree")
    shared_scene_base = None
    if scene_focuses:
        scene_a, scene_b = a["candidate_scene_context"], b["candidate_scene_context"]
        keys = ("base_ref", "project_root", "project_marker", "requested_scene_paths",
                "requested_resource_path", "requested_node_properties", "base_scenes")
        if "base_script_defaults" in scene_a or "base_script_defaults" in scene_b:
            if not all("base_script_defaults" in context for context in (scene_a, scene_b)):
                raise ValueError("paired rehearsal script BASE operands disagree")
            keys += ("base_script_defaults",)
        shared_scene_base = {key: scene_a[key] for key in keys}
        if (shared_scene_base != {key: scene_b[key] for key in keys}
                or any(context["base_ref"] != ref or context["patch_sha256"] != report["patch_sha256"]
                       for context, report in ((scene_a, a), (scene_b, b)))):
            raise ValueError("paired rehearsal scene BASE operands disagree")
    # An exact shared BASE is necessary for a structural comparison; a
    # recorded opportunity or decision is useful context, not a prerequisite.
    # When supplied, keep the original exact-operand equality requirements.
    decision_a = decision_b = shared_decision = None
    if decision_focus is not None:
        decision_a, decision_b = a["review"]["decision_focus"], b["review"]["decision_focus"]
        invariant_keys = ("working_source_overlap", "truncated")
        shared_decision = {k: v for k, v in decision_a.items() if k not in invariant_keys}
        if (shared_decision != {k: v for k, v in decision_b.items() if k not in invariant_keys}
                or shared_decision["decision"]["id"] != decision_focus):
            raise ValueError("paired rehearsal BASE decision operands disagree")

    possibility_a = possibility_b = ecology = revisit_a = revisit_b = condition = None
    reference_contrast = None
    if possibility is not None:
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
        reference_contrast = _reference_contrast(revisit_a, revisit_b)

    def candidate(
        report: dict, decision: dict | None, context: dict | None, revisit: dict | None,
    ) -> dict:
        claims = report.get("candidate_claim_set_evidence")
        if claim_evidence_set and (claims is None or claims["claim_ids"] != list(claim_evidence_set)):
            raise ValueError("paired rehearsal claim evidence nominations disagree")
        return {
            "patch_sha256": report["patch_sha256"], "patch_bytes": report["patch_bytes"],
            "application": report["application"],
            "review_scope": report["review"]["review_scope"],
            "review_truncated": report["review"]["truncated"],
            "decision_working_source_overlap": decision["working_source_overlap"] if decision is not None else None,
            "decision_truncated": decision["truncated"] if decision is not None else None,
            "possibility_patch_path_context": context["patch_path_context"] if context is not None else None,
            "possibility_context_truncated": context["truncated"] if context is not None else None,
            "revisit_assessment": revisit["assessment"] if revisit is not None else None,
            "revisit_coverage_status": revisit["coverage_status"] if revisit is not None else None,
            "revisit_condition_coverage": revisit["condition_coverage"] if revisit is not None else None,
            "revisit_truncated": revisit["truncated"] if revisit is not None else None,
            "claim_set_evidence": claims,
            **{key: report[key] for key in (
                "candidate_knowledge", "candidate_knowledge_set", "candidate_source_additions",
                "candidate_call_contract_set", "candidate_source_routes", "candidate_scene_context",
                "candidate_design_context",
                "disposable_index_used", "candidate_objects_may_remain_in_shared_git_store",
            ) if key in report},
        }

    return {
        "code": "SEMANTIC_PATCH_REHEARSAL_CONTRAST",
        "base_ref": ref, "repository": a["repository"], "limit": limit,
        "shared_base_decision": shared_decision,
        "shared_base_possibility_ecology": ecology,
        "shared_base_revisit_condition": condition,
        "base_snapshot_comparison": _base_snapshot_comparison(a, b),
        **({"shared_base_scene_context": shared_scene_base} if shared_scene_base is not None else {}),
        **({"design_claim_ids": list(design_claims)} if design_claims else {}),
        "path_contrast": _path_contrast(a, b),
        "reference_contrast": reference_contrast,
        **({"claim_evidence_contrast": _claim_evidence_contrast(a, b, claim_evidence_set)}
           if claim_evidence_set else {}),
        **({"source_route_contrast": _source_route_contrast(a, b, source_route_pairs)}
           if source_route_pairs else {}),
        **({"contract_focus_contrast": _contract_focus_contrast(
            a, b, call_contract_focuses_a, call_contract_focuses_b,
        )} if call_contract_focuses_a or call_contract_focuses_b else {}),
        "candidate_a": candidate(a, decision_a, possibility_a, revisit_a),
        "candidate_b": candidate(b, decision_b, possibility_b, revisit_b),
        "active_checkout_patch_applied": False, "target_code_executed": False,
        "tests_executed": False, "patched_bytes_indexed": False,
        "semantic_truth_established": False, "selection_performed": False,
        "action_authorized": False,
        "explicit_limits": [
            ("Two distinct explicit patches independently rehearse against one immutable BASE with the same BASE nominations and bounds; structural modes and pack nominations are candidate-local. No verification trust or candidate overlay is reused across rehearsals."
             if mode_a or mode_b else
             "Two distinct explicit ordinary text patches independently rehearse against one immutable BASE with the same nominations and bounds. No verification trust or candidate overlay is reused across rehearsals."),
            *(["A null decision, possibility or revisit projection means that context was not nominated, not an observed absence or a failed assessment. No knowledge record is required merely to compare interventions."]
              if decision_focus is None or possibility is None else []),
            "Shared nominated BASE operands must compare equal; candidate-specific path and working overlap evidence remains separate. The base_snapshot_comparison separately reports equality or difference of the verified bounded BASE snapshot digests and each acquisition statement; it is not checkout-wide byte equivalence or independent corroboration. Generic review records and ordinary definition inventories are not reproduced; run each ordinary rehearsal for those details.",
            "Both sides' patch-path digests and syntax observations are reported; an absent patch path is not a verified invariant source read. Reference contrast aligns only the original parsed structured condition references; unassessed or absent definition operands are not equality evidence.",
            "Claim sets, when nominated, retain each candidate's independent source observations, authored-entry assessments, omissions and read budget. Shared paths or equal reference statuses do not establish semantic equivalence or independent corroboration.",
            *(["The claim_evidence_contrast additionally aligns returned claim-source witnesses under matched BASE projections and fingerprints, and preserves matching changed-source definition observations as a bounded exception to the ordinary definition-inventory omission. No semantic equivalence follows."]
              if claim_evidence_set else []),
            *(["Structural sides retain their own source-addition or knowledge preflight result, including failed/unavailable validation and disposable-index disclosures. Missing preflight is not a failed preflight. Different scopes or equal statuses do not establish equivalence; no candidate pack is accepted or indexed. Git candidate objects may remain in the shared store."]
              if mode_a or mode_b else []),
            *(["Each nominated contract set retains its own verified patch identity, declarations, direct call witnesses and omissions. Only identical path#symbol nominations align; NOT_NOMINATED is not absence of a declaration or failure. Equal BASE operands or reported candidate parameter shapes do not establish equivalent behavior. The separate default-literal contrast aligns named parameters and compares bounded authored syntax, not evaluated defaults or their use by a caller. No call occurrence pairing, cross-symbol equivalence, complete consumer coverage or migration order is inferred."]
              if call_contract_focuses_a or call_contract_focuses_b else []),
            *(["Identical explicit route questions use independently verified candidate Python overlays and equal literal BASE observations. Inspect candidate_a and candidate_b for patch identity, complete bounded observations and edge origins. Unavailable endpoints and incomplete negatives are NOT_COMPARABLE; witness differences do not establish dependency removal, behavior or a preferred design."]
              if source_route_pairs else []),
            *(["Scene contexts use one matched literal BASE question and separately verified candidate bytes; inspect the candidate-specific authored expressions, source origins and limits alongside changed paths. Shared expressions do not establish effective configuration or equivalent behavior."] if scene_focuses else []),
            *(["Design contexts retain independently preflighted candidate-local records and incident relations for the same explicit ID nominations. An equal ID does not establish equal meaning, and no match in the selected pack or pack set is not a global absence."] if design_claims else []),
            "Neither runtime effects, feasibility, adequacy, ranking, semantic reconsideration, acceptance nor authorization is established.",
        ],
    }
