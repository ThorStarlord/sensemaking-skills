"""Pure prospective guard and consumer evidence from caller-verified bytes.

The rehearsal boundary owns patch application and byte identity. This module
does not read a checkout, index candidate bytes or execute target code.
"""
from __future__ import annotations

import ast
import hashlib
from typing import Any, Mapping

from .source_syntax import (
    _SYMBOL, _import_bindings, _match_guard_consumer_references,
    _module_for_path, _reference_nodes, _safe_path, _visible_call_sites,
)
from .verification_scenarios import build_guard_scenarios, compare_guard_scenarios

# Prospective-entrypoint bound is local for the same source-evidence contract.
_MAX_LIMIT = 250


def _overlay_guard_side(
    raw: bytes | None, path: str, symbol: str, limit: int, origin: str,
) -> dict[str, Any]:
    """Inspect only the caller-verified bytes of a single file, not a checkout."""
    result: dict[str, Any] = {
        "origin": origin,
        "source_sha256": hashlib.sha256(raw).hexdigest() if raw is not None else None,
        "status": "ABSENT" if raw is None else "NOT_ASSESSED",
        "reason": None,
        "verification_scenarios": None,
        "same_file_references": [],
        "same_file_reference_total": None,
    }
    if raw is None:
        return result
    try:
        source = raw.decode("utf-8-sig")
        tree = ast.parse(source, filename=path)
        guards = build_guard_scenarios(tree, source, path, symbol, limit=limit)
        references = _reference_nodes(tree, symbol, {symbol}, set())
        call_sites = _visible_call_sites(tree, references, limit, result["source_sha256"])
    except (UnicodeError, SyntaxError, ValueError, RecursionError) as exc:
        result["reason"] = str(exc)[:240]
        return result
    result.update({
        "status": "OBSERVED_SYNTAX",
        "verification_scenarios": guards,
        "same_file_reference_total": len(references),
        "same_file_references": [
            {
                "path": path, "line": line, "column": column, "kind": kind,
                "evidence_ref": f"file:{path}:line:{line}",
                **({"call_site": call_sites[(line, column)]}
                   if kind == "CALL" and (line, column) in call_sites else {}),
            }
            for line, column, kind in references[:limit]
        ],
    })
    return result


def build_overlay_guard_context(
    before: bytes | None, after: bytes, path: str, symbol: str, *, limit: int = 25,
) -> dict[str, Any]:
    """Compare one focal Python file's verified BASE and candidate overlay bytes.

    This pure projection does not index candidate bytes or read cross-file
    candidate consumers. The caller supplies the verified patch file identity.
    """
    if not 1 <= limit <= _MAX_LIMIT:
        raise ValueError("source relationship limit must be 1..250")
    if not _SYMBOL.fullmatch(symbol):
        raise ValueError("--source-symbol must be one Python identifier")
    path = _safe_path(path)
    if not path.endswith(".py"):
        raise ValueError("--source-path requires a repository-relative .py file")
    base = _overlay_guard_side(before, path, symbol, limit, "COMMITTED_BASE")
    target = _overlay_guard_side(after, path, symbol, limit, "DISPOSABLE_CANDIDATE_OVERLAY")
    comparison = compare_guard_scenarios(base["verification_scenarios"], target["verification_scenarios"])
    consumer_context: dict[str, Any] = {
        "scope": "SAME_FILE_ONLY",
        "status": "NOT_COMPARABLE",
        "base": None,
        "target": None,
    }
    if comparison["comparison_status"] != "NOT_COMPARABLE":
        for name, item in (("base", base), ("target", target)):
            refs = item["same_file_references"]
            consumer_context[name] = _match_guard_consumer_references(
                comparison, name, (("DIRECT", row) for row in refs),
                references_partial=item["same_file_reference_total"] != len(refs),
            )
        consumer_context["status"] = (
            "PARTIAL" if any(consumer_context[name]["status"] == "PARTIAL"
                             for name in ("base", "target")) else "OBSERVED_SYNTAX"
        )
    return {
        "path": path, "symbol": symbol,
        "base": base, "target": target,
        "symbol_guard_comparison": comparison,
        "symbol_guard_consumer_context": consumer_context,
        "candidate_bytes_indexed": False,
        "runtime_behavior_assessed": False,
        "action_authorized": False,
        "limits": [
            "The base and target objects bind file:line evidence to distinct byte digests. Target means disposable candidate overlay, not a committed revision.",
            "This focal guard and same-file witness projection examines only the selected file. Any changed-file consumer context is separate; unchanged cross-file candidate consumers and tests are NOT ASSESSED.",
            "Same-file name references and lexical containers are syntactic candidates; rebinding, runtime calls, positional/default/unpacked binding and value flow are NOT ASSESSED.",
            "Guard groups compare condition text, kind and exception name, not semantic equivalence, exception messages or reachability. Missing, class, ambiguous or unparseable definitions are NOT_COMPARABLE.",
            "No match is NOT ASSESSED, not absence of a consumer. No target code, tests, acceptance or change authorization is established.",
        ],
    }


def _changed_file_consumer_side(
    files: Mapping[str, bytes | None], path: str, symbol: str,
    comparison: Mapping[str, Any], side: str, limit: int,
) -> dict[str, Any]:
    """Inspect explicit direct-import syntax in the other changed Python files."""
    module = _module_for_path(path)
    origin = "COMMITTED_BASE" if side == "base" else "DISPOSABLE_CANDIDATE_OVERLAY"
    references: list[dict[str, Any]] = []
    examined = []
    total = 0
    partial = False
    for other, raw in sorted(files.items()):
        if other == path or not other.endswith(".py"):
            continue
        row: dict[str, Any] = {
            "path": other, "origin": origin,
            "source_sha256": hashlib.sha256(raw).hexdigest() if raw is not None else None,
            "status": "ABSENT" if raw is None else "NOT_ASSESSED",
        }
        examined.append(row)
        if raw is None:
            continue
        if other.startswith("tests/"):
            row["status"] = "EXCLUDED_TEST_PATH"
            continue
        try:
            tree = ast.parse(raw.decode("utf-8-sig"), filename=other)
            bindings: set[int] = set()
            names, modules, star = _import_bindings(
                other, tree, module, symbol, binding_lines=bindings,
            )
            refs = _reference_nodes(tree, symbol, names, modules)
            # Count all direct syntactic references; retain only the globally
            # bounded prefix and its call details.
            remaining = limit - len(references)
            calls = _visible_call_sites(tree, refs, remaining, row["source_sha256"])
        except (UnicodeError, SyntaxError, ValueError, RecursionError) as exc:
            row["reason"] = str(exc)[:240]
            partial = True
            continue
        lines = sorted(bindings)
        visible = refs[:remaining]
        total += len(refs)
        row.update({
            "status": "OBSERVED_SYNTAX",
            "consumer_import_lines": lines[:limit],
            "consumer_import_line_total": len(lines),
            "star_import_observed": star,
            "reference_total": len(refs),
            "reference_returned": len(visible),
            "reference_omitted": len(refs) - len(visible),
        })
        partial = partial or star or len(lines) > limit or len(refs) > len(visible)
        provenance = [f"file:{other}:line:{line}" for line in lines[:limit]]
        for line, column, kind in visible:
            references.append({
                "path": other, "line": line, "column": column, "kind": kind,
                "evidence_refs": list(dict.fromkeys([f"file:{other}:line:{line}", *provenance])),
                **({"call_site": calls[(line, column)]}
                   if kind == "CALL" and (line, column) in calls else {}),
            })
    matched = _match_guard_consumer_references(
        comparison, side, (("DIRECT_IMPORT_SYNTAX", row) for row in references),
        references_partial=partial,
    )
    return {
        **matched,
        "origin": origin,
        "files": examined,
        "reference_total": total,
        "reference_omitted": total - len(references),
        "references": references,
    }


def build_changed_file_guard_consumer_context(
    before: Mapping[str, bytes | None], after: Mapping[str, bytes],
    path: str, symbol: str, comparison: Mapping[str, Any], *, limit: int = 25,
) -> dict[str, Any]:
    """Compose focal guards with direct consumers in verified changed-file bytes.

    No other checkout bytes are read. The patch-rehearsal caller owns the
    verified changed-file scope; the derived module name is a syntax key,
    not a resolved Python module identity.
    """
    if not 1 <= limit <= _MAX_LIMIT or not _SYMBOL.fullmatch(symbol):
        raise ValueError("invalid changed-file guard consumer focus or limit")
    if set(before) != set(after) or path not in after or not path.endswith(".py"):
        raise ValueError("changed-file guard consumer scope must contain the focal Python path on both sides")
    context: dict[str, Any] = {
        "scope": "OTHER_CHANGED_PYTHON_FILES",
        "target_module_spelling": _module_for_path(path),
        "status": "NOT_COMPARABLE",
        "base": None, "target": None,
        "limits": [
            "Only other actual changed Python paths in the verified patch are inspected; tests/ paths are excluded. A missing BASE file is ABSENT, not an empty source observation.",
            "Direct import spelling and file-wide named/attribute references only; module resolution, import shadowing, package re-exports, dynamic imports, lexical rebinding and runtime calls are NOT ASSESSED.",
            "Returned references are bounded per side, import citations per file. File digests and origins qualify all returned source evidence. Missing or clipped syntax, star imports and omitted references make the view partial.",
            "Only explicit keyword mentions from differing focal guard groups are joined to call syntax. Positional/default/unpacked binding, argument values, test coverage, unchanged-file candidate consumers and transitive consequences are NOT ASSESSED.",
            "A zero match is not evidence of no dependency or safety; candidate bytes are not indexed, executed or accepted.",
        ],
    }
    if comparison["comparison_status"] == "NOT_COMPARABLE":
        return context
    for side, files in (("base", before), ("target", after)):
        context[side] = _changed_file_consumer_side(
            files, path, symbol, comparison, side, limit,
        )
    context["status"] = (
        "PARTIAL" if any(context[side]["status"] == "PARTIAL" for side in ("base", "target"))
        else "OBSERVED_SYNTAX"
    )
    return context


def build_unchanged_file_guard_consumer_context(
    base_symbol: Mapping[str, Any] | None,
    overlay_sources: Mapping[str, bytes | None],
    changed_paths: set[str],
    comparison: Mapping[str, Any],
) -> dict[str, Any]:
    """Reuse visible committed direct calls only after overlay byte verification.

    The caller owns exact patch scope and contained source reads. This projection
    does not search for new references, resolve bindings or execute source.
    """
    context: dict[str, Any] = {
        "scope": "OTHER_UNCHANGED_PYTHON_FILES_VISIBLE_BASE_DIRECT_CALLS",
        "status": "NOT_COMPARABLE",
        "base": None,
        "target": None,
        "files": [],
        "verified_call_occurrences": 0,
        "unverified_call_occurrences": 0,
        "base_direct_reference_inventory_partial": None,
        "limits": [
            "Only visible committed BASE direct non-test cross-file CALL references outside every verified changed path are eligible.",
            "The caller supplies contained overlay file bytes; each eligible CALL must have a committed source digest identical to the overlay digest before reuse.",
            "The same verified call syntax is joined separately to BASE and overlay changed guard occurrences. File bytes are invariant; guard evidence is not.",
            "This is not new overlay discovery: package re-exports, newly introduced bindings, changed import resolution, absent or hidden references and transitive consequences are NOT ASSESSED.",
            "Incomplete BASE inventory, unavailable bytes, missing call detail or digest mismatch are disclosed; no match is not proof of safety or absence.",
            "Positional/default/unpacked binding, expression values, runtime behavior and test coverage are NOT ASSESSED.",
        ],
    }
    if comparison["comparison_status"] == "NOT_COMPARABLE" or base_symbol is None:
        return context
    refs = base_symbol["direct_references"]
    counts = base_symbol["counts"]
    inventory_partial = bool(
        counts["direct_references"] != len(refs)
        or counts["parse_failures"] or base_symbol["star_import_observed"]
    )
    context["base_direct_reference_inventory_partial"] = inventory_partial
    candidates: dict[str, list[Mapping[str, Any]]] = {}
    for ref in refs:
        path = ref["path"]
        if (ref["kind"] != "CALL" or ref["is_target_file"]
                or path in changed_paths or path.startswith("tests/")
                or not path.endswith(".py")):
            continue
        candidates.setdefault(path, []).append(ref)
    verified = []
    unverified = 0
    for path, occurrences in sorted(candidates.items()):
        raw = overlay_sources.get(path)
        digest = hashlib.sha256(raw).hexdigest() if raw is not None else None
        accepted = []
        for ref in occurrences:
            call = ref.get("call_site")
            if digest is not None and call is not None and call.get("source_sha256") == digest:
                accepted.append(ref)
        rejected = len(occurrences) - len(accepted)
        verified.extend(accepted)
        unverified += rejected
        context["files"].append({
            "path": path,
            "origin": "COMMITTED_BASE_CALL_DIGEST_AND_OVERLAY_SOURCE_CHECK",
            "overlay_sha256": digest,
            "base_call_source_sha256": sorted({
                call["source_sha256"] for ref in occurrences
                if (call := ref.get("call_site")) is not None
                and isinstance(call.get("source_sha256"), str)
            }),
            "status": (
                "BYTE_IDENTICAL" if not rejected else
                "PARTIAL" if accepted else "NOT_ASSESSED"
            ),
            "reason": (
                None if not rejected else
                "OVERLAY_SOURCE_UNAVAILABLE" if raw is None else
                "MISSING_OR_MISMATCHED_BASE_CALL_DIGEST"
            ),
            "visible_call_occurrences": len(occurrences),
            "verified_call_occurrences": len(accepted),
            "unverified_call_occurrences": rejected,
        })
    context["verified_call_occurrences"] = len(verified)
    context["unverified_call_occurrences"] = unverified
    for side, origin in (
        ("base", "COMMITTED_BASE_GUARDS"),
        ("target", "DISPOSABLE_CANDIDATE_OVERLAY_GUARDS"),
    ):
        context[side] = {
            **_match_guard_consumer_references(
                comparison, side, (("BYTE_IDENTICAL_DIRECT", ref) for ref in verified),
                references_partial=bool(inventory_partial or unverified),
            ),
            "guard_origin": origin,
            "consumer_origin": "BYTE_IDENTICAL_BASE_AND_OVERLAY",
        }
    context["status"] = (
        "PARTIAL" if any(context[side]["status"] == "PARTIAL" for side in ("base", "target"))
        else "OBSERVED_SYNTAX"
    )
    return context
