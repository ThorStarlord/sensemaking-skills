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


def plan_call_migration(contract_set, before, after, unchanged_sources, patches):
    """Find one path through the subset lattice, retaining a bounded failure witness.

    The outcome of a file mixture depends only on its members. Memoizing each
    subset bounds the search at 255 nonempty mixtures for eight changed files.
    """
    from functools import lru_cache

    paths = tuple(sorted(after))
    if not 2 <= len(paths) <= 8 or set(patches) != set(paths):
        raise ValueError("migration planning requires 2..8 distinct modified Python files")
    reasons = []
    covered = set()
    for focus in contract_set["focuses"]:
        covered.add(focus["path"])
        ctx = focus["context"]
        covered.update(call["path"] for group in ctx["call_groups"]
                       if group["scope"] == "OTHER_CHANGED_FILES" for call in group["calls"])
        if (any(sig["status"] != "OBSERVED_DECLARATION" for sig in ctx["signatures"].values())
                or not any(g["scope"] == "OTHER_UNCHANGED_FILES" for g in ctx["call_groups"])
                or any(g["inventory"] != "REPORTED_INVENTORY" for g in ctx["call_groups"])):
            reasons.append(f"Incomplete declaration or caller inventory for {focus['path']}#{focus['symbol']}")
        if not any(g["calls"] for g in ctx["call_groups"] if g["scope"] == "OTHER_CHANGED_FILES"):
            reasons.append(f"No direct changed caller observed for {focus['path']}#{focus['symbol']}")
    for path in paths:
        if path.startswith("tests/") or path not in covered:
            reasons.append(f"Outside the nominated declaration and direct caller scope: {path}")
    result = {
        "status": "INSUFFICIENT_EVIDENCE", "steps": [], "blockers": [], "reasons": reasons,
        "runtime_binding_established": False, "action_authorized": False,
        "limits": [
            "Only nominated declarations and reported direct syntactic calls. Excludes tests/ consumers, dynamic imports, deployed clients and runtime behavior.",
            "Check other prerequisites, including newly imported helpers, before using any step. Patches include original context and removed lines.",
            "A matching shape does not preserve policy, defaults or effects. Test every prefix and replan on a changed base.",
            "A blocked order may need a joint release or a temporary bridge. Remove a bridge only after support obligations expire.",
        ],
    }

    @lru_cache(maxsize=255)
    def inspect(selected):
        mixture = project_call_contract_stage(
            contract_set, before, after, tuple(sorted(selected)), unchanged_sources=unchanged_sources,
        )
        for status in ("SHAPE_MISMATCH", "NOT_ASSESSED"):
            for focus in mixture["focuses"]:
                for call in focus["calls"]:
                    if call["assessment"]["status"] == status:
                        return {"declaration": focus["path"], "symbol": focus["symbol"],
                                "caller_path": call["caller_path"], "line": call["line"],
                                "assessment": call["assessment"]}
        return None

    final = inspect(frozenset(paths))
    if final:
        if final["assessment"]["status"] == "SHAPE_MISMATCH":
            result["status"] = "FINAL_MISMATCH"
        result["blockers"].append({"candidate_paths": list(paths), "witness": final})
        return result

    if reasons:
        return result

    unknown = False

    @lru_cache(maxsize=256)
    def search(selected):
        nonlocal unknown
        if len(selected) == len(paths):
            return ()
        for path in paths:
            if path in selected:
                continue
            following = selected | {path}
            failure = inspect(following)
            if failure:
                unknown |= failure["assessment"]["status"] == "NOT_ASSESSED"
                if len(result["blockers"]) < 8:
                    result["blockers"].append({"candidate_paths": sorted(selected),
                                               "next_path": path, "witness": failure})
                continue
            tail = search(following)
            if tail is not None:
                return (path, *tail)
        return None

    order = search(frozenset())
    result["mixtures_checked"] = inspect.cache_info().misses
    result["blocker_examples_limit"] = 8
    if order:
        result["status"] = "ORDER_FOUND"
        result["steps"] = [{"path": path, "patch": patches[path].decode("utf-8"),
                            "before_sha256": _digest(before[path]), "after_sha256": _digest(after[path])}
                           for path in order]
    elif not unknown:
        result["status"] = "NO_SINGLE_FILE_ORDER"
    return result
