"""Project explicit file-version mixtures over already observed call contracts.

This consumes verified patch bytes and the existing contract-set projection.
It does not apply a staged patch, inspect a repository, resolve imports,
infer an execution order or establish runtime compatibility.
"""
from __future__ import annotations

import hashlib
from typing import Any, Mapping


_BASE_ORIGIN = "COMMITTED_BASE"
_CANDIDATE_ORIGIN = "DISPOSABLE_CANDIDATE_OVERLAY"
_INVARIANT_ORIGIN = "BYTE_IDENTICAL_BASE_AND_OVERLAY"
_ASSESSMENTS = ("BINDABLE_BY_DECLARATION", "SHAPE_MISMATCH", "NOT_ASSESSED")


def _digest(raw: bytes | None) -> str | None:
    return hashlib.sha256(raw).hexdigest() if raw is not None else None


def project_call_contract_stage(
    contract_set: Mapping[str, Any],
    before: Mapping[str, bytes | None],
    after: Mapping[str, bytes],
    candidate_paths: tuple[str, ...], *,
    unchanged_sources: Mapping[str, bytes | None] | None = None,
) -> dict[str, Any]:
    """Select the declaration and caller sides using one explicit file assignment."""
    chosen = set(candidate_paths)
    if (not 1 <= len(candidate_paths) <= 8 or len(chosen) != len(candidate_paths)
            or set(before) != set(after) or not chosen <= set(after)
            or any(not path.endswith(".py") for path in after)):
        raise ValueError("contract stage requires distinct changed Python paths in the verified patch")

    versions = {
        path: {
            "path": path,
            "version": "CANDIDATE" if path in chosen else "BASE",
            "origin": _CANDIDATE_ORIGIN if path in chosen else _BASE_ORIGIN,
            "source_sha256": _digest(after[path] if path in chosen else before[path]),
            "source_present": path in chosen or before[path] is not None,
        }
        for path in sorted(after)
    }

    def matches(path: str, origin: str) -> bool:
        return path in versions and versions[path]["origin"] == origin

    def verify(path: str, digest: str | None) -> None:
        if digest != versions[path]["source_sha256"]:
            raise ValueError("contract stage source fingerprint disagrees with selected file bytes")

    if unchanged_sources is not None and set(unchanged_sources) & set(after):
        raise ValueError("unchanged contract evidence overlaps changed files")
    focuses = []
    totals = dict.fromkeys(_ASSESSMENTS, 0)
    for focus in contract_set["focuses"]:
        path, symbol = focus["path"], focus["symbol"]
        context = focus["context"]
        side = "candidate" if path in chosen else "base"
        signature = context["signatures"][side]
        verify(path, signature["source_sha256"])
        counts = dict.fromkeys(_ASSESSMENTS, 0)
        calls = []
        inventories = []
        for group in context["call_groups"]:
            origin = group["origin"]
            if group["scope"] == "SAME_FILE":
                if not matches(path, origin):
                    continue
                inventories.append({
                    "scope": group["scope"], "origin": origin,
                    "original_group_coverage": group["inventory"],
                    "path": path, "source_sha256": versions[path]["source_sha256"],
                })
            elif group["scope"] == "OTHER_CHANGED_FILES":
                selected = [
                    item for item in group["source_inventory"]["files"]
                    if matches(item["path"], origin)
                ]
                if not selected:
                    continue
                for item in selected:
                    verify(item["path"], item["source_sha256"])
                inventories.append({
                    "scope": group["scope"], "origin": origin,
                    "original_group_coverage": group["inventory"],
                    "selected_files": selected,
                })
            elif group["scope"] == "OTHER_UNCHANGED_FILES":
                if unchanged_sources is None or origin != _INVARIANT_ORIGIN:
                    raise ValueError("unchanged contract stage requires verified unchanged source bytes")
                verification = group["source_verification"]
                invariant_files = {}
                for item in verification["files"]:
                    other = item["path"]
                    if other not in unchanged_sources or item["overlay_sha256"] != _digest(unchanged_sources[other]):
                        raise ValueError("unchanged contract stage source fingerprint disagrees with overlay bytes")
                    invariant_files[other] = item
                inventories.append({
                    "scope": group["scope"], "origin": origin,
                    "original_group_coverage": group["inventory"],
                    "source_verification": verification,
                })
            else:
                raise ValueError("contract stage requires changed-file contract-set evidence")
            for call in group["calls"]:
                if group["scope"] == "OTHER_UNCHANGED_FILES":
                    item = invariant_files.get(call["path"])
                    digest = call["source_sha256"]
                    if (item is None or digest is None or digest != item["overlay_sha256"]
                            or digest not in item["base_call_source_sha256"]
                            or not item["verified_call_occurrences"]):
                        raise ValueError("contract stage requires a byte-verified unchanged call witness")
                else:
                    if not matches(call["path"], origin):
                        continue
                    if call["source_sha256"] is not None:
                        verify(call["path"], call["source_sha256"])
                assessment = call["against_" + side]
                counts[assessment["status"]] += 1
                calls.append({
                    "caller_path": call["path"], "caller_origin": origin,
                    "line": call["line"], "column": call["column"],
                    "source_sha256": call["source_sha256"],
                    "callee": call["callee"], "call_shape": call["call_shape"],
                    "evidence_refs": call["evidence_refs"],
                    "assessment": assessment,
                })
        for status in _ASSESSMENTS:
            totals[status] += counts[status]
        focuses.append({
            "path": path, "symbol": symbol,
            "declaration_origin": versions[path]["origin"],
            "declaration": signature,
            "selected_inventories": inventories,
            "reported_call_occurrences": len(calls),
            "assessment_counts": counts, "calls": calls,
        })
    return {
        "scope": "EXPLICIT_CHANGED_PYTHON_FILE_VERSION_MIXTURE",
        "candidate_paths": sorted(chosen),
        "file_versions": list(versions.values()),
        "focus_count": len(focuses), "focuses": focuses,
        "reported_focus_call_occurrences": sum(totals.values()),
        "assessment_counts": totals,
        "intermediate_patch_applied": False,
        "intermediate_syntax_validated": False,
        "intermediate_knowledge_preflight_established": False,
        "runtime_binding_established": False,
        "action_authorized": False,
        "limits": [
            ("Only nominated changed Python files select candidate bytes; all other changed Python files select BASE bytes. Explicit byte-verified unchanged caller witnesses are invariant across this selection; other unchanged and non-Python paths are outside the projection."
             if unchanged_sources is not None else
             "Only nominated changed Python files select candidate bytes; all other changed Python files select BASE bytes, including absent BASE files. Non-Python and unchanged paths are outside this projection."),
            "The full patch alone was applied and verified; this mixture is an evidence projection, not an intermediate checkout, build, preflight or executed migration.",
            "Each visible focus-call occurrence uses the selected caller and declaration versions; no pairing across revisions, unique-runtime-call counting or inference from missing declarations. An unavailable declaration remains NOT_ASSESSED.",
            "Selected inventories retain the original bounded group coverage and selected file disclosures. Truncated references cannot be recovered by filtering, and excluded, unreported or missing calls are not evidence of absence.",
            "No import resolution, re-exports, callbacks, default-expression binding, semantic behavior, aggregate safety, migration ordering or authorization is inferred.",
        ],
    }
