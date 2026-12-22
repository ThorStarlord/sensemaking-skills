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
    _module_for_path, _parse_python_source, _reference_nodes, _safe_path, _visible_call_sites,
)
from .verification_scenarios import build_guard_scenarios, compare_guard_scenarios

# Prospective-entrypoint bound is local for the same source-evidence contract.
_MAX_LIMIT = 250

# Only one contract-set composition owns this cache. Key by exact bytes and
# path, not symbol, digest alone or moving repository state.
_ParsedSourceCache = dict[tuple[str, bytes], tuple[str, ast.Module]]


def _parse_source(
    raw: bytes, path: str, parse_cache: _ParsedSourceCache | None,
) -> tuple[str, ast.Module]:
    if parse_cache is None:
        return _parse_python_source(raw, path)
    key = (path, raw)
    if key not in parse_cache:
        parse_cache[key] = _parse_python_source(raw, path)
    return parse_cache[key]


def _overlay_guard_side(
    raw: bytes | None, path: str, symbol: str, limit: int, origin: str,
    *, include_guards: bool = True,
    parse_cache: _ParsedSourceCache | None = None,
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
        source, tree = _parse_source(raw, path, parse_cache)
        guards = (
            build_guard_scenarios(tree, source, path, symbol, limit=limit)
            if include_guards else None
        )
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


def _changed_file_reference_side(
    files: Mapping[str, bytes | None], path: str, symbol: str,
    side: str, limit: int, *, parse_cache: _ParsedSourceCache | None = None,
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
            _, tree = _parse_source(raw, other, parse_cache)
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
    return {
        "origin": origin,
        "files": examined,
        "reference_total": total,
        "reference_omitted": total - len(references),
        "references": references,
        "inventory_partial": partial,
    }


def _changed_file_consumer_side(
    files: Mapping[str, bytes | None], path: str, symbol: str,
    comparison: Mapping[str, Any], side: str, limit: int,
) -> dict[str, Any]:
    inventory = _changed_file_reference_side(files, path, symbol, side, limit)
    matched = _match_guard_consumer_references(
        comparison, side, (("DIRECT_IMPORT_SYNTAX", row) for row in inventory["references"]),
        references_partial=inventory.pop("inventory_partial"),
    )
    return {**matched, **inventory}


def build_changed_file_reference_context(
    before: Mapping[str, bytes | None], after: Mapping[str, bytes],
    path: str, symbol: str, *, limit: int = 25,
) -> dict[str, Any]:
    """Collect the bounded explicit caller syntax without requiring comparable guards."""
    return _build_changed_file_reference_context(before, after, path, symbol, limit=limit)


def _build_changed_file_reference_context(
    before: Mapping[str, bytes | None], after: Mapping[str, bytes],
    path: str, symbol: str, *, limit: int,
    parse_cache: _ParsedSourceCache | None = None,
) -> dict[str, Any]:
    if not 1 <= limit <= _MAX_LIMIT or not _SYMBOL.fullmatch(symbol):
        raise ValueError("invalid changed-file call focus or limit")
    if set(before) != set(after) or path not in after or not path.endswith(".py"):
        raise ValueError("changed-file call scope must contain the focal Python path on both sides")
    return {
        side: _changed_file_reference_side(files, path, symbol, side, limit, parse_cache=parse_cache)
        for side, files in (("base", before), ("target", after))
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


def build_unchanged_call_reference_context(
    base_symbol: Mapping[str, Any] | None,
    overlay_sources: Mapping[str, bytes | None],
    changed_paths: set[str],
) -> dict[str, Any] | None:
    """Qualify visible BASE call syntax by overlay byte identity, independently of guards."""
    if base_symbol is None:
        return None
    context: dict[str, Any] = {"files": []}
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
    context["verified_call_references"] = verified
    return context


def build_unchanged_file_guard_consumer_context(
    base_symbol: Mapping[str, Any] | None,
    overlay_sources: Mapping[str, bytes | None],
    changed_paths: set[str],
    comparison: Mapping[str, Any], *, include_verified_references: bool = False,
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
    inventory = build_unchanged_call_reference_context(base_symbol, overlay_sources, changed_paths)
    assert inventory is not None
    verified = inventory.pop("verified_call_references")
    context.update(inventory)
    inventory_partial = context["base_direct_reference_inventory_partial"]
    unverified = context["unverified_call_occurrences"]
    if include_verified_references:
        context["verified_call_references"] = verified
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


def _default_literal(source: str, path: str, parameter: str, node: ast.expr) -> dict[str, Any]:
    """Observe bounded numeric/bool/None syntax; never evaluate or expose strings."""
    row: dict[str, Any] = {
        "parameter": parameter, "status": "NOT_ASSESSED",
        "literal_expression": None, "reason": "UNSUPPORTED_DEFAULT_EXPRESSION",
        "evidence_ref": f"file:{path}:line:{node.lineno}",
    }
    value = node
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = node.operand
        if not isinstance(value, ast.Constant) or type(value.value) not in (int, float):
            return row
    if not isinstance(value, ast.Constant) or type(value.value) not in (int, float, bool, type(None)):
        return row
    if node.end_lineno != node.lineno or node.end_col_offset - node.col_offset > 128:
        return {**row, "reason": "DEFAULT_LITERAL_BOUND_EXCEEDED"}
    expression = ast.get_source_segment(source, node)
    if expression is None:
        return {**row, "reason": "SOURCE_SEGMENT_UNAVAILABLE"}
    return {**row, "status": "OBSERVED_LITERAL", "literal_expression": expression, "reason": None}


def _declared_signature(
    raw: bytes | None, path: str, symbol: str, *,
    parse_cache: _ParsedSourceCache | None = None,
) -> dict[str, Any]:
    """Read a bounded, unevaluated signature from a unique top-level function."""
    result: dict[str, Any] = {
        "source_sha256": hashlib.sha256(raw).hexdigest() if raw is not None else None,
        "status": "NOT_ASSESSED", "reason": None,
    }
    if raw is None:
        return {**result, "reason": "ABSENT_SOURCE"}
    try:
        source, tree = _parse_source(raw, path, parse_cache)
    except (UnicodeError, SyntaxError, ValueError, RecursionError):
        return {**result, "reason": "UNPARSEABLE_SOURCE"}
    definitions = [
        node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and node.name == symbol
    ]
    if len(definitions) != 1:
        return {**result, "reason": "NONUNIQUE_OR_ABSENT_DEFINITION"}
    node = definitions[0]
    if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or node.decorator_list:
        return {**result, "reason": "DECORATED_OR_NONFUNCTION_DEFINITION"}
    args = node.args
    positional = [*args.posonlyargs, *args.args]
    if len(positional) + len(args.kwonlyargs) > 128:
        return {**result, "reason": "SIGNATURE_PARAMETER_BOUND_EXCEEDED"}
    required_positional = len(positional) - len(args.defaults)
    return {
        **result, "status": "OBSERVED_DECLARATION",
        "definition_evidence_ref": f"file:{path}:line:{node.lineno}",
        "positional": [
            {"name": arg.arg, "positional_only": i < len(args.posonlyargs),
             "required": i < required_positional}
            for i, arg in enumerate(positional)
        ],
        "keyword_only": [
            {"name": arg.arg, "required": default is None}
            for arg, default in zip(args.kwonlyargs, args.kw_defaults, strict=True)
        ],
        "variadic_positional": args.vararg.arg if args.vararg else None,
        "variadic_keyword": args.kwarg.arg if args.kwarg else None,
        "authored_default_literals": [
            _default_literal(source, path, arg.arg, default)
            for arg, default in [
                *zip(positional[required_positional:], args.defaults, strict=True),
                *zip(args.kwonlyargs, args.kw_defaults, strict=True),
            ] if default is not None
        ],
    }


def _declared_call_shape(signature: Mapping[str, Any], call: Mapping[str, Any] | None) -> dict[str, Any]:
    """Compare explicit argument shape only; never evaluate expressions."""
    if signature["status"] != "OBSERVED_DECLARATION":
        return {"status": "NOT_ASSESSED", "reason": "DECLARATION_UNAVAILABLE"}
    if call is None:
        return {"status": "NOT_ASSESSED", "reason": "CALL_DETAILS_UNAVAILABLE"}
    if call["starred_positional_count"] or call["keyword_unpacking_count"]:
        return {"status": "NOT_ASSESSED", "reason": "UNPACKED_ARGUMENTS"}
    names = [item["name"] for item in call["keyword_arguments"]]
    if (call["keywords_omitted"] or len(names) != call["keyword_argument_count"]
            or any(not isinstance(name, str) for name in names)):
        return {"status": "NOT_ASSESSED", "reason": "KEYWORD_NAMES_INCOMPLETE"}
    count = call["positional_argument_count"]
    positional = signature["positional"]
    keyword_only = signature["keyword_only"]
    accepted = {item["name"] for item in positional if not item["positional_only"]}
    accepted.update(item["name"] for item in keyword_only)
    positional_only = {item["name"] for item in positional if item["positional_only"]}
    supplied = {item["name"] for item in positional[:count]}
    issues: list[dict[str, Any]] = []
    if count > len(positional) and signature["variadic_positional"] is None:
        issues.append({"kind": "EXCESS_POSITIONAL_ARGUMENTS", "count": count - len(positional)})
    seen: set[str] = set()
    for name in names:
        if name in seen:
            issues.append({"kind": "DUPLICATE_KEYWORD", "parameter": name})
            continue
        seen.add(name)
        if name in accepted:
            if name in supplied:
                issues.append({"kind": "MULTIPLE_VALUES", "parameter": name})
            supplied.add(name)
        elif signature["variadic_keyword"] is None:
            issues.append({
                "kind": "POSITIONAL_ONLY_AS_KEYWORD" if name in positional_only else "UNEXPECTED_KEYWORD",
                "parameter": name,
            })
        # With **kwargs a positional-only name can be a separate keyword;
        # it still does not satisfy a required positional-only parameter.
    for item in [*positional, *keyword_only]:
        if item["required"] and item["name"] not in supplied:
            issues.append({"kind": "MISSING_REQUIRED_PARAMETER", "parameter": item["name"]})
    return {
        "status": "SHAPE_MISMATCH" if issues else "BINDABLE_BY_DECLARATION",
        "issues": issues,
    }


def build_overlay_call_contract_context(
    before: bytes | None, after: bytes, path: str, symbol: str,
    behavior: Mapping[str, Any], *,
    changed_reference_context: Mapping[str, Any] | None = None,
    invariant_reference_context: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Cross observed call shapes with both declarations, not inferred call identity."""
    return _build_overlay_call_contract_context(
        before, after, path, symbol, behavior,
        changed_reference_context=changed_reference_context,
        invariant_reference_context=invariant_reference_context,
    )


def _build_overlay_call_contract_context(
    before: bytes | None, after: bytes, path: str, symbol: str,
    behavior: Mapping[str, Any], *,
    changed_reference_context: Mapping[str, Any] | None = None,
    invariant_reference_context: Mapping[str, Any] | None = None,
    parse_cache: _ParsedSourceCache | None = None,
) -> dict[str, Any]:
    signatures = {
        "base": _declared_signature(before, path, symbol, parse_cache=parse_cache),
        "candidate": _declared_signature(after, path, symbol, parse_cache=parse_cache),
    }
    groups = []

    def add_group(name: str, origin: str, refs: list, coverage: str) -> None:
        rows = []
        for ref in refs:
            if ref["kind"] != "CALL":
                continue
            call = ref.get("call_site")
            rows.append({
                "path": ref["path"], "line": ref["line"], "column": ref["column"],
                "evidence_refs": ref.get("evidence_refs") or [ref["evidence_ref"]],
                "source_sha256": call["source_sha256"] if call is not None else None,
                "callee": call["callee"] if call is not None else None,
                "call_shape": ({
                    "positional_argument_count": call["positional_argument_count"],
                    "starred_positional_count": call["starred_positional_count"],
                    "keyword_argument_count": call["keyword_argument_count"],
                    "keyword_unpacking_count": call["keyword_unpacking_count"],
                    "keyword_names": [item["name"] for item in call["keyword_arguments"]],
                    "keywords_omitted": call["keywords_omitted"],
                } if call is not None else None),
                "against_base": _declared_call_shape(signatures["base"], call),
                "against_candidate": _declared_call_shape(signatures["candidate"], call),
            })
        groups.append({
            "scope": name, "origin": origin, "inventory": coverage,
            "reported_calls": len(rows), "calls": rows,
        })

    changed = (
        changed_reference_context if changed_reference_context is not None
        else behavior["changed_file_guard_consumer_context"]
    )
    for side in ("base", "target"):
        origin = behavior[side]["origin"]
        same = behavior[side]
        refs = same["same_file_references"]
        coverage = (
            "NOT_ASSESSED" if same["status"] != "OBSERVED_SYNTAX" else
            "VISIBLE_ONLY" if same["same_file_reference_total"] != len(refs) else "REPORTED_INVENTORY"
        )
        add_group("SAME_FILE", origin, refs, coverage)
        item = changed[side]
        # Declaration provenance and caller provenance are independent.
        # An invariant focal declaration does not make patched callers invariant.
        changed_origin = "COMMITTED_BASE" if side == "base" else "DISPOSABLE_CANDIDATE_OVERLAY"
        if item is None:
            add_group("OTHER_CHANGED_FILES", changed_origin, [], "NOT_ASSESSED")
        else:
            partial = item["reference_omitted"] or any(
                row["status"] == "NOT_ASSESSED" or row.get("star_import_observed")
                or row.get("reference_omitted") for row in item["files"]
            )
            add_group("OTHER_CHANGED_FILES", changed_origin, item["references"],
                      "VISIBLE_ONLY" if partial else "REPORTED_INVENTORY")
            if changed_reference_context is not None:
                groups[-1]["source_inventory"] = {
                    key: value for key, value in item.items() if key != "references"
                }

    invariant = (
        invariant_reference_context if invariant_reference_context is not None
        else behavior.get("unchanged_file_guard_consumer_context")
    )
    if invariant is not None:
        refs = invariant.get("verified_call_references")
        coverage = (
            "NOT_ASSESSED" if refs is None else
            "VISIBLE_ONLY" if invariant["base_direct_reference_inventory_partial"]
            or invariant["unverified_call_occurrences"] else "REPORTED_INVENTORY"
        )
        add_group("OTHER_UNCHANGED_FILES", "BYTE_IDENTICAL_BASE_AND_OVERLAY", refs or [], coverage)
        if invariant_reference_context is not None:
            groups[-1]["source_verification"] = {
                key: value for key, value in invariant.items() if key != "verified_call_references"
            }

    return {
        "scope": "FOCAL_DECLARATION_AND_VISIBLE_CALL_SHAPES",
        "signatures": signatures, "call_groups": groups,
        "runtime_binding_established": False, "action_authorized": False,
        "limits": [
            "Each reported call occurrence is independently compared with both exact declarations; BASE and candidate calls are not paired by identity or line.",
            "Binding is conditional on the syntactic reference actually targeting the unique undecorated top-level function; no import resolution, lexical rebinding, dynamic dispatch, types, values, decorator semantics or execution.",
            "Explicit positional/keyword shape, defaults by presence, positional-only, keyword-only and variadic declarations only; unpacking, omitted names and unavailable or bounded declarations remain NOT_ASSESSED.",
            "Authored default literals separately expose bounded single-line numeric, bool and None expressions; strings and other expressions remain NOT_ASSESSED. No default evaluation or application to calls; equal syntax is not runtime equivalence.",
            "Reuse existing bounded same-file/changed-file direct references and optionally byte-verified unchanged BASE direct calls. Excluded tests, package re-exports, unreported calls and unscanned paths remain outside the assessment.",
            "A shape mismatch is not an observed runtime failure; a bindable shape is not proof of compatibility, safety, completeness or migration authority.",
        ],
    }



def build_overlay_call_contract_set(
    before: Mapping[str, bytes | None], after: Mapping[str, bytes],
    focuses: list[tuple[str, str]], *, limit: int = 25, allow_single: bool = False,
    invariant_reference_contexts: Mapping[tuple[str, str], Mapping[str, Any]] | None = None,
    unchanged_focus_sources: Mapping[str, bytes] | None = None,
) -> dict[str, Any]:
    """Compose changed or byte-verified unchanged declarations with changed callers."""
    if not (1 if allow_single else 2) <= len(focuses) <= 8 or len(set(focuses)) != len(focuses):
        raise ValueError("call-contract set requires 2..8 distinct path#symbol focuses")
    if not 1 <= limit <= _MAX_LIMIT or set(before) != set(after):
        raise ValueError("invalid call-contract set scope or limit")
    if invariant_reference_contexts is not None and set(invariant_reference_contexts) != set(focuses):
        raise ValueError("unchanged call-contract evidence must cover the nominated focuses")
    invariant = unchanged_focus_sources or {}
    if set(invariant) != {path for path, _ in focuses if path not in after}:
        raise ValueError("unchanged declaration sources must exactly cover unchanged focuses")
    results = []
    parse_cache: _ParsedSourceCache = {}
    for path, symbol in focuses:
        if path != _safe_path(path) or not path.endswith(".py") or not _SYMBOL.fullmatch(symbol):
            raise ValueError("call-contract set requires contained Python path#symbol focuses")
        unchanged = path in invariant
        base_raw = invariant[path] if unchanged else before[path]
        candidate_raw = invariant[path] if unchanged else after[path]
        # For one invariant focal declaration, add only that source to the
        # inventory inputs. The inventory excludes the focus itself; all
        # other input files remain actual changed files.
        base_files = {**before, path: base_raw} if unchanged else before
        candidate_files = {**after, path: candidate_raw} if unchanged else after
        sides = {
            "base": _overlay_guard_side(
                base_raw, path, symbol, limit, "COMMITTED_BASE",
                include_guards=False, parse_cache=parse_cache,
            ),
            "target": _overlay_guard_side(
                candidate_raw, path, symbol, limit,
                "BYTE_IDENTICAL_BASE_AND_OVERLAY" if unchanged else "DISPOSABLE_CANDIDATE_OVERLAY",
                include_guards=False, parse_cache=parse_cache,
            ),
        }
        inventory = _build_changed_file_reference_context(
            base_files, candidate_files, path, symbol, limit=limit, parse_cache=parse_cache,
        )
        context = _build_overlay_call_contract_context(
            base_raw, candidate_raw, path, symbol, sides,
            changed_reference_context=inventory, parse_cache=parse_cache,
            invariant_reference_context=(
                invariant_reference_contexts[(path, symbol)]
                if invariant_reference_contexts is not None else None
            ),
        )
        results.append({
            "path": path, "symbol": symbol,
            **({"declaration_origin": "BYTE_IDENTICAL_BASE_AND_OVERLAY"} if unchanged else {}),
            "context": context,
        })
    return {
        "scope": ("EXPLICIT_PYTHON_CONTRACT_SET" if invariant else
                  "EXPLICIT_CHANGED_PYTHON_CONTRACT_SET"),
        "per_focus_reference_limit": limit,
        "focus_count": len(results),
        "focuses": results,
        "runtime_binding_established": False,
        "action_authorized": False,
        "limits": [
            ("One verified patch and committed BASE; distinct nominated changed or byte-verified unchanged Python declaration focuses. Unchanged declaration bytes are identical on both sides; other changed-file inventories contain only actual patch paths."
             if invariant else
             "One verified patch and committed BASE; distinct nominated changed Python declarations. Each focus retains its own bounded same-file and other changed-file direct syntactic caller context."),
            ("Each nominated focus also retains bounded BASE direct-call references verified against unchanged overlay bytes; unavailable inventories and omitted or unverified calls remain disclosed. No package re-exports or transitive calls are resolved."
             if invariant_reference_contexts is not None else
             ("Only explicitly nominated invariant declaration files are read outside the changed-file scope; other unchanged consumers, package re-exports and transitive calls remain outside this assessment."
              if invariant else
              "This set does not scan unchanged files or resolve package re-exports or transitive calls. Use a single focal review with unchanged-consumer opt-in when needed.")),
            "A missing or unsupported declaration leaves that side NOT_ASSESSED; a readable declaration can still be compared with independently observed call shape. No guard comparability prerequisite.",
            "No identity matching between different declarations or call occurrences, aggregate compatibility, migration order, runtime behavior or authorization is inferred.",
        ],
    }
