"""Mechanical source relationships for one committed Python path.

This module answers a bounded pre-change question: which tracked Python files
import the target, which tests reference it, what public symbols does it
define, and which repository files does it import? A selected symbol can also
carry a behavioral surface and direct guard-derived verification scenarios. It
reads a clean temporary checkout of one exact Git revision and parses bytes
with ``ast``. Narrow definition and directional route inquiries instead read
literal committed blobs through the shared source-access boundary.

It does not establish runtime dependency, call order, test coverage, semantic
impact or change authorization. Dynamic imports, reflection, non-Python
references and runtime-only coupling are not assessed.
"""

from __future__ import annotations

import ast
import hashlib
import re
from collections import deque
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

from .source_access import (
    COMMITTED_PYTHON_MAX_SOURCE_BYTES, _source, committed_file_entries,
    committed_python_entries, committed_regular_file_status, read_committed_blob,
    temporary_commit_checkout, verified_tracked_sources,
)
from .source_syntax import (
    _SYMBOL, _import_bindings, _import_from_base,
    _match_guard_consumer_references, _module_for_path,
    _package_for_path as _package_for_path,
    _parse_python_source, _reference_nodes, _safe_path, _visible_call_sites,
)
from .verification_scenarios import build_guard_scenarios, compare_guard_scenarios

# Committed-entrypoint bound is local so static guard evidence retains its
# literal boundary hints without resolving imported values.
_MAX_LIMIT = 250
_LIMITS = (
    "Python AST import syntax and top-level definitions only; runtime imports, "
    "reflection and call order are NOT ASSESSED.",
    "Importer and test entries are syntactic references, not proof of runtime use "
    "or test coverage.",
    "Only tracked Python files at the exact revision are inspected; symlink "
    "sources are refused, and non-Python references and untracked bytes are not represented.",
    "A missing relationship is NOT ASSESSED, not evidence that no relationship exists.",
    "The top-level-symbol leading_underscore and in_module_all markers are syntax "
    "and name conventions only; they are not export or stable-API claims.",
    "Test references are file-level and do not show which symbol or behavior is exercised.",
    "Direct relationships do not resolve re-exports. A selected symbol may have separate one-hop package import-syntax candidates, not resolved bindings.",
    "An importer line is the first matching import; evidence_refs lists the matching lines.",
)


def _import_candidates(path: str, node: ast.AST) -> list[tuple[str, int, tuple[str, ...]]]:
    """Return absolute module candidates, line and imported names for an import node."""

    candidates: list[tuple[str, int, tuple[str, ...]]] = []
    if isinstance(node, ast.Import):
        for alias in node.names:
            candidates.append((alias.name, node.lineno, ()))
    elif isinstance(node, ast.ImportFrom):
        base = _import_from_base(path, node)
        if base is None:
            return []
        if not node.module:
            for alias in node.names:
                if alias.name != "*":
                    candidates.append((".".join(filter(None, [base, alias.name])), node.lineno, (alias.name,)))
            return candidates
        if base:
            candidates.append((base, node.lineno, tuple(a.name for a in node.names if a.name != "*")))
        for alias in node.names:
            if alias.name != "*":
                candidates.append((".".join(filter(None, [base, alias.name])), node.lineno, (alias.name,)))
    return candidates


def _module_index(tracked: Iterable[str]) -> dict[str, str]:
    index: dict[str, str] = {}
    for path in tracked:
        if path.endswith(".py"):
            index.setdefault(_module_for_path(path), path)
    return index


def _matches_target(module: str, target_module: str, target_is_package: bool) -> bool:
    return module == target_module or (
        target_is_package and module.startswith(target_module + ".")
    )


def _parse(
    checkout: Path, tracked: set[str], relative: str,
) -> tuple[ast.AST | None, str | None, bytes | None, str | None]:
    try:
        raw = _source(checkout, tracked, relative).read_bytes()
    except (OSError, ValueError, RuntimeError) as exc:
        return None, None, None, f"{relative}: source could not be read: {exc}"
    try:
        source = raw.decode("utf-8-sig")
    except UnicodeError as exc:
        return None, None, raw, f"{relative}: source is not UTF-8: {exc}"
    try:
        return ast.parse(source, filename=relative), source, raw, None
    except SyntaxError as exc:
        return None, source, raw, f"{relative}: Python syntax error at line {exc.lineno}"


def _module_all(tree: ast.AST) -> set[str] | None:
    """Return a literal module-level __all__ set, or None when absent/dynamic."""

    for node in tree.body:
        value = None
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "__all__"
            for target in node.targets
        ):
            value = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "__all__":
            value = node.value
        if value is None:
            continue
        if isinstance(value, (ast.List, ast.Tuple, ast.Set)):
            names = {
                element.value for element in value.elts
                if isinstance(element, ast.Constant) and isinstance(element.value, str)
            }
            if len(names) == len(value.elts):
                return names
        return None
    return None


def _top_level_symbols(
    tree: ast.AST, limit: int, exported: set[str] | None,
) -> tuple[list[dict[str, Any]], int]:
    symbols: list[dict[str, Any]] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            symbols.append({
                "name": node.name,
                "kind": "class" if isinstance(node, ast.ClassDef) else "function",
                "line": node.lineno,
                "leading_underscore": node.name.startswith("_"),
                "in_module_all": (
                    node.name in exported if exported is not None else None
                ),
            })
    return symbols[:limit], len(symbols)


def _direct_imports(
    tree: ast.AST, path: str, module_paths: Mapping[str, str], limit: int,
) -> tuple[list[dict[str, Any]], int]:
    items: list[dict[str, Any]] = []
    total = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                total += 1
                if len(items) < limit:
                    resolved = module_paths.get(alias.name)
                    items.append({
                        "module": alias.name,
                        "line": node.lineno,
                        "resolved_path": resolved,
                        "resolution": "TRACKED" if resolved else "EXTERNAL_OR_UNRESOLVED",
                        "imported_names": [],
                        "evidence_ref": f"file:{path}:line:{node.lineno}",
                    })
        elif isinstance(node, ast.ImportFrom):
            base = _import_from_base(path, node)
            if base is None:
                total += 1
                continue
            total += 1
            if len(items) < limit:
                resolved = module_paths.get(base)
                items.append({
                    "module": base,
                    "line": node.lineno,
                    "resolved_path": resolved,
                    "resolution": "TRACKED" if resolved else "EXTERNAL_OR_UNRESOLVED",
                    "imported_names": [a.name for a in node.names if a.name != "*"],
                    "evidence_ref": f"file:{path}:line:{node.lineno}",
                })
    return items, total


def _test_scopes(tree: ast.AST) -> list[tuple[str, str, int, int]]:
    scopes: list[tuple[str, str, int, int]] = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
            scopes.append(("FUNCTION", node.name, node.lineno, node.end_lineno or node.lineno))
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            for child in node.body:
                if isinstance(child, ast.FunctionDef) and child.name.startswith("test_"):
                    scopes.append((
                        "METHOD", f"{node.name}::{child.name}",
                        child.lineno, child.end_lineno or child.lineno,
                    ))
    return scopes


def _direct_behavior_nodes(node: ast.AST) -> Iterable[ast.AST]:
    """Yield nodes inside one definition without entering nested functions/classes."""

    stack = list(ast.iter_child_nodes(node))
    while stack:
        child = stack.pop()
        yield child
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        stack.extend(ast.iter_child_nodes(child))


def _signature(node: ast.AST) -> str:
    if isinstance(node, ast.ClassDef):
        parts = [ast.unparse(base) for base in node.bases]
        parts.extend(f"{keyword.arg}={ast.unparse(keyword.value)}" for keyword in node.keywords)
        return "class " + node.name + "(" + ", ".join(parts) + ")"
    prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
    result = prefix + "(" + ast.unparse(node.args) + ")"
    if getattr(node, "returns", None) is not None:
        result += " -> " + ast.unparse(node.returns)
    return result


def _behavior_surface(
    node: ast.AST, source: str, path: str, limit: int,
) -> dict[str, Any]:
    """Return a source-level behavioral surface for one definition.

    This is a bounded reading aid: signature, decorators, docstring summary,
    direct raise/assert statements and an exact source-body hash. It is not a
    semantic behavior model or a runtime contract.
    """

    docstring = ast.get_docstring(node, clean=True) if isinstance(
        node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
    ) else None
    summary = None
    if docstring:
        summary = " ".join(docstring.strip().split("\n\n", 1)[0].split())
        summary = summary[:400]
    raises: list[dict[str, Any]] = []
    assertions: list[dict[str, Any]] = []
    raises_total = 0
    assertions_total = 0
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        for child in _direct_behavior_nodes(node):
            if isinstance(child, ast.Raise):
                raises_total += 1
                if len(raises) < limit:
                    if child.exc is None:
                        name = "bare raise"
                    elif isinstance(child.exc, ast.Call):
                        name = ast.unparse(child.exc.func)
                    else:
                        name = ast.unparse(child.exc)
                    raises.append({"type": name, "line": child.lineno})
            elif isinstance(child, ast.Assert):
                assertions_total += 1
                if len(assertions) < limit:
                    assertions.append({"test": ast.unparse(child.test)[:240], "line": child.lineno})
    segment = ast.get_source_segment(source, node)
    if segment is None:
        segment = ast.unparse(node)
    return {
        "kind": (
            "class" if isinstance(node, ast.ClassDef)
            else "async_function" if isinstance(node, ast.AsyncFunctionDef)
            else "function"
        ),
        "signature": _signature(node),
        "decorators": [ast.unparse(item) for item in node.decorator_list][:limit],
        "docstring_summary": summary,
        "docstring_sha256": hashlib.sha256(docstring.encode("utf-8")).hexdigest() if docstring else None,
        "raises": raises,
        "assertions": assertions,
        "source_sha256": hashlib.sha256(segment.encode("utf-8")).hexdigest(),
        "line": node.lineno,
        "end_line": node.end_lineno or node.lineno,
        "path": path,
        "truncated": (
            raises_total > len(raises)
            or assertions_total > len(assertions)
            or len(node.decorator_list) > limit
        ),
    }


def _test_reference_candidates(
    path: str, tree: ast.AST, references: list[tuple[int, int, str]],
) -> list[dict[str, Any]]:
    """Group syntactic references by their existing pytest function/method scope."""
    scopes = _test_scopes(tree)
    by_scope: dict[str, dict[str, Any]] = {}
    for line, column, kind in references:
        containing = [scope for scope in scopes if scope[2] <= line <= scope[3]]
        if not containing:
            continue
        scope = min(containing, key=lambda item: item[3] - item[2])
        key = scope[1]
        item = by_scope.setdefault(key, {
            "path": path,
            "test_name": scope[1],
            "test_kind": scope[0],
            "line": scope[2],
            "reference_lines": [],
            "kinds": [],
            "evidence_refs": [],
        })
        if line not in item["reference_lines"]:
            item["reference_lines"].append(line)
        if kind not in item["kinds"]:
            item["kinds"].append(kind)
        item["evidence_refs"].append(f"file:{path}:line:{line}")
    return list(by_scope.values())


def build_changed_test_reference_set(
    before: Mapping[str, bytes | None], after: Mapping[str, bytes],
    focuses: Iterable[tuple[str, str]], *, limit: int,
) -> dict[str, Any]:
    """Inspect direct test syntax in supplied, verified changed Python files only.

    Reuse the committed test-scope grouping and import/reference primitives.
    No repository acquisition, indexing, collection or execution is performed.
    BASE and candidate observations are independent, not inferred coverage.
    """
    if not 1 <= limit <= _MAX_LIMIT or set(before) != set(after):
        raise ValueError("changed test evidence requires matching bounded source operands")
    selected = list(focuses)
    if (not 1 <= len(selected) <= 8 or len(set(selected)) != len(selected)
            or any(path not in after or not _SYMBOL.fullmatch(symbol)
                   for path, symbol in selected)):
        raise ValueError("changed test evidence requires distinct changed source focuses")
    test_paths = sorted(path for path in after if path.startswith("tests/") and path.endswith(".py"))
    cache: dict[tuple[str, bytes], tuple[ast.Module | None, str | None]] = {}

    def parsed(path: str, raw: bytes) -> tuple[ast.Module | None, str | None]:
        key = (path, raw)
        if key not in cache:
            try:
                _, tree = _parse_python_source(raw, path)
            except (UnicodeError, SyntaxError, ValueError, RecursionError) as exc:
                cache[key] = (None, str(exc)[:240])
            else:
                cache[key] = (tree, None)
        return cache[key]

    def side(files: Mapping[str, bytes | None], path: str, symbol: str,
             origin: str) -> dict[str, Any]:
        raw = files[path]
        target_status = "ABSENT_SOURCE"
        target_reason = None
        module = _module_for_path(path)
        if raw is not None:
            tree, target_reason = parsed(path, raw)
            if tree is None:
                target_status = "NOT_ASSESSED"
            elif not module or sum(
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
                and node.name == symbol for node in tree.body
            ) != 1:
                target_status = "TARGET_DEFINITION_NOT_UNIQUE"
            else:
                target_status = "OBSERVED_SYNTAX"
        candidates: list[dict[str, Any]] = []
        inventory: list[dict[str, Any]] = []
        total = 0
        partial = False
        for other in test_paths:
            test_raw = files[other]
            digest = hashlib.sha256(test_raw).hexdigest() if test_raw is not None else None
            row: dict[str, Any] = {"path": other, "source_sha256": digest}
            inventory.append(row)
            if test_raw is None:
                row["status"] = "ABSENT_SOURCE"
                continue
            if other == path:
                row["status"] = "FOCAL_FILE_EXCLUDED"
                continue
            if target_status != "OBSERVED_SYNTAX":
                row["status"] = "TARGET_NOT_ASSESSED"
                continue
            test_tree, reason = parsed(other, test_raw)
            if test_tree is None:
                row.update(status="NOT_ASSESSED", reason=reason)
                partial = True
                continue
            bindings: set[int] = set()
            names, modules, star = _import_bindings(
                other, test_tree, module, symbol, binding_lines=bindings,
            )
            refs = _reference_nodes(test_tree, symbol, names, modules)
            found = _test_reference_candidates(other, test_tree, refs)
            total += len(found)
            row.update(
                status="OBSERVED_SYNTAX", star_import_observed=star,
                consumer_import_lines=sorted(bindings)[:limit],
                consumer_import_line_total=len(bindings),
                test_candidate_total=len(found),
            )
            partial = partial or star or len(bindings) > limit
            for item in found[:max(0, limit - len(candidates))]:
                lines = item["reference_lines"]
                evidence = list(dict.fromkeys(item["evidence_refs"]))
                clipped = len(lines) > limit or len(evidence) > limit
                partial = partial or clipped
                candidates.append({
                    **item,
                    "reference_lines": lines[:limit],
                    "evidence_refs": evidence[:limit],
                    "reference_line_total": len(lines),
                    "truncated": clipped,
                    "source_sha256": digest,
                    "origin": origin,
                    "pytest_target": f'{other}::{item["test_name"]}',
                    "execution_status": "NOT_RUN",
                })
        truncated = total > len(candidates)
        partial = partial or truncated
        status = ("NOT_ASSESSED" if target_status != "OBSERVED_SYNTAX" else
                  "PARTIAL" if partial else "OBSERVED_SYNTAX")
        return {
            "origin": origin,
            "target_source_sha256": hashlib.sha256(raw).hexdigest() if raw is not None else None,
            "target_status": target_status, "target_reason": target_reason,
            "status": status, "files": inventory, "test_candidates": candidates,
            "test_candidate_total": total if target_status == "OBSERVED_SYNTAX" else None,
            "test_candidate_omitted": total - len(candidates) if target_status == "OBSERVED_SYNTAX" else None,
            "truncated": truncated or any(item["truncated"] for item in candidates),
        }

    return {
        "scope": "NOMINATED_FOCUSES_CHANGED_TEST_FILE_SYNTAX",
        "changed_test_paths": test_paths,
        "focuses": [
            {"path": path, "symbol": symbol,
             "base": side(before, path, symbol, "COMMITTED_BASE"),
             "candidate": side(after, path, symbol, "DISPOSABLE_CANDIDATE_OVERLAY")}
            for path, symbol in selected
        ],
        "tests_executed": False, "coverage_established": False,
        "candidate_bytes_indexed": False, "action_authorized": False,
        "limits": [
            "Only supplied changed tests/*.py descendants and distinct nominated changed Python source definitions are inspected; unchanged tests are outside this projection.",
            "Named imports and simple alias references grouped within existing lexical test function/method ranges are syntactic candidates, not pytest collection, runtime binding or behavior.",
            "No package re-export, star-import resolution, fixture, helper, parameterization, dynamic dispatch or guard-to-test mapping is established; missing candidates are not evidence of no verification obligation.",
            "Each side retains its own target and test-file fingerprints. No inference of equivalence, removal, coverage or sufficient verification across sides.",
            "Candidate pytest node labels are inspection pointers only; the existing BASE verification invocation is unchanged. No tests or candidate code are executed.",
        ],
    }


def _package_reexport_routes(
    target_path: str, target_module: str, symbol: str, definitions_total: int,
    tracked: set[str], checkout: Path, limit: int,
) -> dict[str, Any]:
    """Read one explicit top-level package ImportFrom, never resolve runtime binding."""
    by_module: dict[str, list[str]] = {}
    for path in sorted(tracked):
        if path.endswith(".py"):
            by_module.setdefault(_module_for_path(path), []).append(path)
    routes: list[dict[str, Any]] = []
    skipped: list[str] = []
    total = 0
    route_limit = min(limit, 20)
    eligible = bool(
        definitions_total == 1 and target_module
        and by_module.get(target_module) == [target_path]
    )
    if eligible:
        for path in sorted(tracked):
            if path == target_path or not path.endswith("/__init__.py"):
                continue
            module = _module_for_path(path)
            if not module or by_module.get(module) != [path]:
                skipped.append(path)
                continue
            tree, _, raw, error = _parse(checkout, tracked, path)
            if error or tree is None or raw is None:
                skipped.append(path)
                continue
            exported = _module_all(tree)
            for node in tree.body:
                if not isinstance(node, ast.ImportFrom):
                    continue
                if _import_from_base(path, node) != target_module:
                    continue
                for alias in node.names:
                    if alias.name != symbol:
                        continue
                    total += 1
                    if len(routes) < route_limit:
                        name = alias.asname or alias.name
                        routes.append({
                            "package_path": path,
                            "package_module": module,
                            "line": node.lineno,
                            "imported_name": symbol,
                            "exported_name": name,
                            "in_module_all": name in exported if exported is not None else None,
                            "source_sha256": hashlib.sha256(raw).hexdigest(),
                            "evidence_ref": f"file:{path}:line:{node.lineno}",
                        })
    return {
        "status": (
            "NOT_ASSESSED" if not eligible else
            "PARTIAL" if skipped or total > len(routes) else "OBSERVED_SYNTAX"
        ),
        "routes": routes,
        "route_total": total,
        "route_omitted": total - len(routes),
        "skipped_package_paths": skipped[:limit],
        "skipped_package_total": len(skipped),
        "route_limit": route_limit,
        "consumer_references": [],
        "test_candidates": [],
        "consumer_reference_total": 0,
        "test_candidate_total": 0,
        "truncated": bool(total > len(routes) or len(skipped) > limit),
        "limits": [
            "Only one explicit top-level ImportFrom in a uniquely mapped tracked package initializer, from a uniquely mapped module and one selected top-level definition.",
            "Exported name means the syntactic local import name; __all__ membership is literal syntax, not proof of public API or runtime binding.",
            "Consumer aliases and reference nodes are syntactic file-wide candidates; rebinding, scope, star imports, dynamic exports, multi-hop re-exports, and runtime use are NOT ASSESSED.",
            "A test candidate is a syntactic reference inside a test scope, not coverage or a test result.",
        ],
    }


def _collect_package_reexport_uses(
    context: dict[str, Any], path: str, tree: ast.AST, limit: int, source_sha256: str,
) -> None:
    """Collect bounded consumer candidates, retaining the distinct import route."""
    for route in context["routes"]:
        if path == route["package_path"]:
            continue
        lines: set[int] = set()
        names, modules, _ = _import_bindings(
            path, tree, route["package_module"], route["exported_name"],
            binding_lines=lines,
        )
        if not names and not modules:
            continue
        references = _reference_nodes(tree, route["exported_name"], names, modules)
        if not references:
            continue
        binding = sorted(lines)
        provenance = [route["evidence_ref"], *(
            f"file:{path}:line:{line}" for line in binding[:limit]
        )]
        extra = {
            "package_reexport": route,
            "consumer_import_lines": binding[:limit],
            "consumer_import_line_total": len(binding),
        }
        if len(binding) > limit:
            context["truncated"] = True
        if path.startswith("tests/"):
            for item in _test_reference_candidates(path, tree, references):
                context["test_candidate_total"] += 1
                if len(context["test_candidates"]) < limit:
                    item["evidence_refs"] = list(dict.fromkeys(
                        [*item["evidence_refs"], *provenance]
                    ))
                    context["test_candidates"].append({**item, **extra})
        else:
            call_sites = _visible_call_sites(
                tree, references, limit - len(context["consumer_references"]), source_sha256,
            )
            for line, column, kind in references:
                context["consumer_reference_total"] += 1
                if len(context["consumer_references"]) < limit:
                    context["consumer_references"].append({
                        "path": path, "line": line, "column": column, "kind": kind,
                        "evidence_refs": [f"file:{path}:line:{line}", *provenance],
                        **extra,
                        **({"call_site": call_sites[(line, column)]}
                           if (line, column) in call_sites and kind == "CALL" else {}),
                    })


def _append_direct_reference_rows(
    rows: list[dict[str, Any]], tree: ast.AST, path: str,
    references: list[tuple[int, int, str]], limit: int, source_sha256: str,
    *, is_target: bool,
) -> int:
    """Retain the existing bounded reference order and source-hashed call witnesses."""
    remaining = limit - len(rows)
    call_sites = _visible_call_sites(tree, references, remaining, source_sha256)
    for line, column, kind in references[:remaining]:
        rows.append({
            "path": path,
            "line": line,
            "column": column,
            "kind": kind,
            "is_target_file": is_target,
            "evidence_ref": f"file:{path}:line:{line}",
            **({"call_site": call_sites[(line, column)]}
               if (line, column) in call_sites and kind == "CALL" else {}),
        })
    return len(references)


def _symbol_context(
    target_path: str, target_tree: ast.AST, target_source: str, target_module: str,
    target_exported: set[str] | None, tracked: set[str], checkout: Path,
    symbol: str, limit: int, target_sha256: str,
) -> tuple[Callable[..., None], Callable[[], dict[str, Any]]]:
    definitions: list[dict[str, Any]] = []
    definitions_total = 0
    for node in target_tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        if node.name != symbol:
            continue
        definitions_total += 1
        if len(definitions) < limit:
            definitions.append({
                "path": target_path,
                "line": node.lineno,
                "kind": "class" if isinstance(node, ast.ClassDef) else "function",
                "leading_underscore": node.name.startswith("_"),
                "in_module_all": node.name in target_exported if target_exported is not None else None,
                "evidence_ref": f"file:{target_path}:line:{node.lineno}",
                "behavior": _behavior_surface(node, target_source, target_path, limit),
            })

    direct_references: list[dict[str, Any]] = []
    test_candidates: list[dict[str, Any]] = []
    direct_total = 0
    test_total = 0
    star_import = False
    parse_failures: list[str] = []

    package_reexports = _package_reexport_routes(
        target_path, target_module, symbol, definitions_total, tracked, checkout, limit,
    )
    target_refs = _reference_nodes(target_tree, symbol, {symbol}, set())
    direct_total += _append_direct_reference_rows(
        direct_references, target_tree, target_path, target_refs, limit, target_sha256,
        is_target=True,
    )

    def observe(candidate: str, tree: ast.AST | None, raw: bytes | None, error: str | None) -> None:
        nonlocal direct_total, test_total, star_import
        if error or tree is None or raw is None:
            parse_failures.append(error or f"{candidate}: source could not be parsed")
            return
        source_sha256 = hashlib.sha256(raw).hexdigest()
        _collect_package_reexport_uses(package_reexports, candidate, tree, limit, source_sha256)
        symbol_aliases, module_aliases, candidate_star = _import_bindings(
            candidate, tree, target_module, symbol,
        )
        star_import = star_import or candidate_star
        references = _reference_nodes(tree, symbol, symbol_aliases, module_aliases)
        if not references:
            return
        if candidate.startswith("tests/"):
            for item in _test_reference_candidates(candidate, tree, references):
                test_total += 1
                if len(test_candidates) < limit:
                    test_candidates.append(item)
        else:
            direct_total += _append_direct_reference_rows(
                direct_references, tree, candidate, references, limit, source_sha256,
                is_target=False,
            )

    def finish() -> dict[str, Any]:
        package_reexports["consumer_reference_omitted"] = (
            package_reexports["consumer_reference_total"] - len(package_reexports["consumer_references"])
        )
        package_reexports["test_candidate_omitted"] = (
            package_reexports["test_candidate_total"] - len(package_reexports["test_candidates"])
        )
        package_reexports["consumer_parse_failures"] = len(parse_failures)
        package_reexports["truncated"] = bool(
            package_reexports["truncated"] or package_reexports["consumer_reference_omitted"]
            or package_reexports["test_candidate_omitted"]
        )
        if package_reexports["status"] == "OBSERVED_SYNTAX" and (
            package_reexports["truncated"] or parse_failures
        ):
            package_reexports["status"] = "PARTIAL"

        behavior_truncated = any(
            item["behavior"].get("truncated") for item in definitions
        )
        scenario_context = build_guard_scenarios(
            target_tree, target_source, target_path, symbol, limit=limit,
        )
        truncated = (
            definitions_total > len(definitions)
            or direct_total > len(direct_references)
            or test_total > len(test_candidates)
            or behavior_truncated
            or scenario_context["truncated"]
            or package_reexports["truncated"]
        )
        return {
            "symbol": symbol,
            "defined_in_target": definitions_total > 0,
            "definitions": definitions,
            "direct_references": direct_references,
            "test_candidates": test_candidates,
            "package_reexport_context": package_reexports,
            "counts": {
                "definitions": definitions_total,
                "direct_references": direct_total,
                "test_candidates": test_total,
                "parse_failures": len(parse_failures),
                "behavior_truncated": behavior_truncated,
                "verification_scenarios": scenario_context["counts"]["scenarios"],
            },
            "star_import_observed": star_import,
            "test_candidate_scope": "TEST_FUNCTION_LEVEL",
            "verification_scenarios": scenario_context,
            "truncated": truncated,
            "limits": [
                *scenario_context["limits"],
                "Symbol references are direct syntactic names/attributes only; dotted import chains without an alias, star imports, dynamic dispatch, inheritance and runtime calls are NOT ASSESSED.",
                "Test candidates are test functions/methods that directly mention the symbol in their own body; fixture, helper and indirect coverage is NOT ASSESSED.",
                "Aliases are collected across each file; lexical scope and rebinding are NOT ASSESSED.",
                "A reference is not proof of execution, and a test candidate is not proof that the test covers the symbol.",
                "One-hop package re-export syntax candidates are separate from direct references; no transitive closure or impact verdict is produced.",
                "Non-test CALL references may retain source-hashed call_site syntax: lexical container, argument counts and at most 20 keyword expressions of 240 characters each. A lexical container is not a runtime caller. Positional/default/** binding and expression values are NOT ASSESSED.",
            ],
        }

    return observe, finish


def _prepare_file_relationship_projection(
    target_path: str, target_ref: str, target_tree: ast.AST | None,
    target_source: str | None, target_raw: bytes, target_error: str | None,
    tracked: set[str], checkout: Path, module_paths: dict[str, str],
    limit: int, symbol: str | None,
) -> tuple[Callable[..., None], Callable[[], dict[str, Any]]]:
    """Retain independent focal projections over caller-provided parsed sources."""
    target_module = _module_for_path(target_path)
    target_is_package = target_path.endswith("/__init__.py") or target_path == "__init__.py"
    target_sha256 = hashlib.sha256(target_raw).hexdigest()
    exported = _module_all(target_tree) if target_tree is not None else None

    if target_tree is None:
        direct_imports: list[dict[str, Any]] = []
        direct_imports_total = 0
        top_level_symbols: list[dict[str, Any]] = []
        top_level_symbols_total = 0
    else:
        direct_imports, direct_imports_total = _direct_imports(
            target_tree, target_path, module_paths, limit,
        )
        top_level_symbols, top_level_symbols_total = _top_level_symbols(
            target_tree, limit, exported,
        )

    importers: list[dict[str, Any]] = []
    test_references: list[dict[str, Any]] = []
    leading_underscore_imports: list[dict[str, Any]] = []
    parse_failures: list[str] = []
    importers_total = 0
    tests_total = 0
    leading_underscore_imports_total = 0

    def observe_file(
        candidate: str, tree: ast.AST | None, source: str | None, error: str | None,
    ) -> None:
        nonlocal importers_total, tests_total, leading_underscore_imports_total
        if error or tree is None or source is None:
            parse_failures.append(error or f"{candidate}: source could not be parsed")
            return
        matches: list[tuple[str, int, tuple[str, ...]]] = []
        for node in ast.walk(tree):
            if not isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
            for module, line, names in _import_candidates(candidate, node):
                if _matches_target(module, target_module, target_is_package):
                    matches.append((module, line, names))
        is_test = candidate.startswith("tests/")
        if matches:
            first = matches[0]
            name_lines: dict[str, int] = {}
            for _, line, names in matches:
                for name in names:
                    if name.startswith("_"):
                        name_lines.setdefault(name, line)
            for name, line in sorted(name_lines.items()):
                leading_underscore_imports_total += 1
                if len(leading_underscore_imports) < limit:
                    leading_underscore_imports.append({
                        "name": name,
                        "importer": candidate,
                        "line": line,
                        "is_test": is_test,
                        "evidence_ref": f"file:{candidate}:line:{line}",
                    })
            item = {
                "path": candidate,
                "line": first[1],
                "derivations": ["IMPORT"],
                "imported_names": sorted({name for _, _, names in matches for name in names}),
                "evidence_refs": [f"file:{candidate}:line:{line}" for _, line, _ in matches[:limit]],
            }
            if is_test:
                tests_total += 1
                if len(test_references) < limit:
                    test_references.append(item)
            else:
                importers_total += 1
                if len(importers) < limit:
                    importers.append(item)
            return
        if is_test and (target_path in source or target_module in source):
            tests_total += 1
            if len(test_references) < limit:
                line = 1
                for number, text in enumerate(source.splitlines(), 1):
                    if target_path in text or target_module in text:
                        line = number
                        break
                test_references.append({
                    "path": candidate,
                    "line": line,
                    "derivations": ["PATH_MENTION"],
                    "imported_names": [],
                    "evidence_refs": [f"file:{candidate}:line:{line}"],
                })

    symbol_projection = (
        _symbol_context(
            target_path, target_tree, target_source or "", target_module,
            exported, tracked, checkout, symbol, limit, target_sha256,
        ) if symbol is not None and target_tree is not None else None
    )

    def observe(
        candidate: str, tree: ast.AST | None, source: str | None,
        raw: bytes | None, error: str | None,
    ) -> None:
        observe_file(candidate, tree, source, error)
        if symbol_projection is not None:
            symbol_projection[0](candidate, tree, raw, error)

    def finish() -> dict[str, Any]:
        symbol_context = symbol_projection[1]() if symbol_projection is not None else None
        truncated = (
            direct_imports_total > len(direct_imports)
            or top_level_symbols_total > len(top_level_symbols)
            or importers_total > len(importers) or tests_total > len(test_references)
            or leading_underscore_imports_total > len(leading_underscore_imports)
            or (symbol_context is not None and symbol_context["truncated"])
        )
        coverage_status = (
            "PARTIAL" if parse_failures or truncated or target_error
            else "COMPLETE_FOR_PYTHON_AST"
        )
        return {
            "target": {
                "path": target_path,
                "target_ref": target_ref,
                "sha256": target_sha256,
            },
            "counts": {
                "direct_imports": direct_imports_total,
                "direct_importers": importers_total,
                "test_references": tests_total,
                "top_level_symbols": top_level_symbols_total,
                "leading_underscore_imports": leading_underscore_imports_total,
                "parse_failures": len(parse_failures),
            },
            "direct_imports": direct_imports,
            "direct_importers": importers,
            "test_references": test_references,
            "test_reference_scope": "FILE_LEVEL",
            "top_level_symbols": top_level_symbols,
            "leading_underscore_imports": leading_underscore_imports,
            "symbol_context": symbol_context,
            "target_parse_error": target_error,
            "parse_failures": parse_failures[:limit],
            "coverage_status": coverage_status,
            "truncated": truncated,
            "limits": list(_LIMITS),
        }

    return observe, finish


def build_source_relationships(
    root: str | Path, target_ref: str, path: str, *, limit: int = 50,
    symbol: str | None = None,
) -> dict[str, Any]:
    """Build a bounded source-relationship view for one committed Python file."""

    if not 1 <= limit <= _MAX_LIMIT:
        raise ValueError("source relationship limit must be 1..250")
    if symbol is not None and not _SYMBOL.fullmatch(symbol):
        raise ValueError("--symbol must be one Python identifier")
    target_path = _safe_path(path)
    if not target_path.endswith(".py"):
        raise ValueError("source relationships currently support one tracked .py file")
    root_dir = Path(root).resolve()
    with temporary_commit_checkout(root_dir, target_ref) as checkout:
        checkout, tracked = verified_tracked_sources(checkout, target_ref)
        if target_path not in tracked:
            raise ValueError("target path is not a tracked file at the selected revision")
        target_tree, target_source, target_raw, target_error = _parse(checkout, tracked, target_path)
        if target_raw is None:
            raise ValueError(f"target source could not be read: {target_error or target_path}")
        observe, finish = _prepare_file_relationship_projection(
            target_path, target_ref, target_tree, target_source, target_raw,
            target_error, tracked, checkout, _module_index(tracked), limit, symbol,
        )
        for candidate in sorted(tracked):
            if not candidate.endswith(".py") or candidate == target_path:
                continue
            observe(candidate, *_parse(checkout, tracked, candidate))
        return finish()


def build_source_relationship_set(
    root: str | Path, target_ref: str, focuses: list[tuple[str, str]],
    *, limit: int = 50,
) -> dict[tuple[str, str], dict[str, Any]]:
    """Stream one exact committed source corpus into independent full focal views.

    Each focus retains its standalone bounds, target-first references, package
    re-export prepass and disclosures. Only nominated target ASTs, per-focus
    bounded projections and the current scanned file are retained.
    """
    if (not 1 <= len(focuses) <= 8 or len(set(focuses)) != len(focuses)
            or not 1 <= limit <= _MAX_LIMIT):
        raise ValueError("source relationship set requires 1..8 distinct focuses and limit 1..250")
    if any(path != _safe_path(path) or not path.endswith(".py")
           or not _SYMBOL.fullmatch(symbol) for path, symbol in focuses):
        raise ValueError("source relationship set requires repository-relative Python path#symbol focuses")
    with temporary_commit_checkout(Path(root).resolve(), target_ref) as checkout:
        checkout, tracked = verified_tracked_sources(checkout, target_ref)
        targets = {path for path, _ in focuses}
        if not targets <= tracked:
            raise ValueError("source relationship set target is not tracked at the selected revision")
        parsed_targets = {path: _parse(checkout, tracked, path) for path in sorted(targets)}
        module_paths = _module_index(tracked)
        projections = {}
        for path, symbol in focuses:
            tree, source, raw, error = parsed_targets[path]
            if raw is None:
                raise ValueError(f"target source could not be read: {error or path}")
            projections[(path, symbol)] = _prepare_file_relationship_projection(
                path, target_ref, tree, source, raw, error, tracked, checkout,
                module_paths, limit, symbol,
            )
        for candidate in sorted(tracked):
            if not candidate.endswith(".py"):
                continue
            parsed = (
                parsed_targets[candidate] if candidate in parsed_targets
                else _parse(checkout, tracked, candidate)
            )
            for (path, _), (observe, _) in projections.items():
                if candidate != path:
                    observe(candidate, *parsed)
        return {focus: finish() for focus, (_, finish) in projections.items()}


def _validate_direct_reference_set_scope(
    focuses: list[tuple[str, str]], limit: int,
) -> None:
    if (not 1 <= len(focuses) <= 8 or len(set(focuses)) != len(focuses)
            or not 1 <= limit <= _MAX_LIMIT):
        raise ValueError("committed reference set requires 1..8 distinct focuses and limit 1..250")
    if any(path != _safe_path(path) or not path.endswith(".py")
           or not _SYMBOL.fullmatch(symbol) for path, symbol in focuses):
        raise ValueError("committed reference set requires repository-relative Python path#symbol focuses")


def build_committed_direct_reference_set(
    root: str | Path, target_ref: str, focuses: list[tuple[str, str]],
    *, limit: int = 50,
) -> dict[tuple[str, str], dict[str, Any]]:
    """Compose bounded direct-reference operands on a disposable committed checkout."""
    _validate_direct_reference_set_scope(focuses, limit)
    with temporary_commit_checkout(Path(root).resolve(), target_ref) as checkout:
        return _build_direct_reference_set_on_clean_checkout(
            checkout, target_ref, focuses, limit=limit,
        )


def _build_direct_reference_set_on_clean_checkout(
    checkout: Path, target_ref: str, focuses: list[tuple[str, str]],
    *, limit: int = 50,
) -> dict[tuple[str, str], dict[str, Any]]:
    """Reuse an existing disposable BASE checkout before any candidate mutation.

    Recheck exact HEAD, tracked state and cleanliness rather than trust a
    caller-provided inventory. The caller owns temporary-checkout isolation
    and filter refusal. Each focus retains target-first, then sorted-file
    order, counts and star/parse disclosures. Only nominated target ASTs and
    the current scanned file are retained. This is the direct-reference subset,
    not a substitute for behavior, test or package re-export observations.
    """
    _validate_direct_reference_set_scope(focuses, limit)
    results: dict[tuple[str, str], dict[str, Any]] = {}
    active = []
    checkout, tracked = verified_tracked_sources(checkout, target_ref)
    targets = {path for path, _ in focuses}
    if not targets <= tracked:
        raise ValueError("reference-set target path is not tracked at the selected revision")
    parsed_targets = {
        path: _parse(checkout, tracked, path) for path in sorted(targets)
    }
    for path, symbol in focuses:
        tree, _, raw, error = parsed_targets[path]
        if raw is None:
            raise ValueError(f"target source could not be read: {error or path}")
        digest = hashlib.sha256(raw).hexdigest()
        context = None
        if tree is not None:
            rows: list[dict[str, Any]] = []
            total = _append_direct_reference_rows(
                rows, tree, path, _reference_nodes(tree, symbol, {symbol}, set()),
                limit, digest, is_target=True,
            )
            context = {
                "direct_references": rows,
                "counts": {"direct_references": total, "parse_failures": 0},
                "star_import_observed": False,
            }
            active.append((path, symbol, _module_for_path(path), context))
        results[(path, symbol)] = {
            "target": {"path": path, "target_ref": target_ref, "sha256": digest},
            "target_parse_error": error,
            "symbol_context": context,
        }

    # Parse each non-focal source only once. Shared source bytes never
    # escape this operation; individual focus bounds remain independent.
    for candidate in sorted(tracked):
        if not active or not candidate.endswith(".py"):
            continue
        tree, _, raw, error = (
            parsed_targets[candidate] if candidate in parsed_targets
            else _parse(checkout, tracked, candidate)
        )
        digest = hashlib.sha256(raw).hexdigest() if raw is not None else None
        for path, symbol, module, context in active:
            if candidate == path:
                continue
            if error or tree is None or digest is None:
                context["counts"]["parse_failures"] += 1
                continue
            aliases, module_aliases, star = _import_bindings(candidate, tree, module, symbol)
            context["star_import_observed"] |= star
            if candidate.startswith("tests/") or not (aliases or module_aliases):
                continue
            references = _reference_nodes(tree, symbol, aliases, module_aliases)
            context["counts"]["direct_references"] += _append_direct_reference_rows(
                context["direct_references"], tree, candidate, references, limit,
                digest, is_target=False,
            )
    return results


def _review_side(
    root: Path, ref: str, path: str, limit: int, symbol: str | None,
) -> dict[str, Any]:
    """Classify the exact committed tree entry before inspecting its source."""

    status = committed_regular_file_status(root, ref, path)
    if status != "REGULAR_FILE":
        return {"ref": ref, "status": status, "relationships": None}
    return {
        "ref": ref, "status": "REGULAR_FILE",
        "relationships": build_source_relationships(
            root, ref, path, limit=limit, symbol=symbol,
        ),
    }


def _compare_identities(
    base: Mapping[str, Any], target: Mapping[str, Any], field: str,
    identity: Callable[[Mapping[str, Any]], str], *,
    base_parsed: bool, target_parsed: bool,
) -> dict[str, Any]:
    """Compare only identities returned by the bounded syntactic consumer."""

    base_rows, target_rows = base[field], target[field]
    left = {identity(row) for row in base_rows}
    right = {identity(row) for row in target_rows}
    base_complete = base_parsed and base["counts"][field] == len(base_rows)
    target_complete = target_parsed and target["counts"][field] == len(target_rows)
    base_only = sorted(left - right)
    target_only = sorted(right - left)
    # Presence needs a visible witness; absence needs a complete opposing
    # inventory for this particular identity question. The witness side may
    # itself be bounded. This does not broaden the syntactic scanner's scope.
    return {
        "base_only": base_only,
        "target_only": target_only,
        "both": sorted(left & right),
        "base_list_complete": base_complete,
        "target_list_complete": target_complete,
        "comparison_status": (
            "COMPLETE_FOR_REPORTED_IDENTITIES" if base_complete and target_complete
            else "VISIBLE_ONLY"
        ),
        "directional_membership": {
            "scope": "REPORTED_SYNTACTIC_IDENTITIES",
            "base_only_qualified": base_only if target_complete else [],
            "base_only_unassessed": [] if target_complete else base_only,
            "target_only_qualified": target_only if base_complete else [],
            "target_only_unassessed": [] if base_complete else target_only,
        },
    }


def _behavior_comparison(
    base_symbol: Mapping[str, Any] | None,
    target_symbol: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Compare reported behavioral surfaces for one selected symbol."""

    if base_symbol is None or target_symbol is None:
        return {
            "comparison_status": "NOT_COMPARABLE",
            "reason": "SYMBOL_CONTEXT_UNAVAILABLE",
            "presence": "UNKNOWN",
            "changed_fields": [],
            "source_changed": None,
            "base": None,
            "target": None,
        }
    base_definitions = [
        item for item in base_symbol.get("definitions", []) if item.get("behavior")
    ]
    target_definitions = [
        item for item in target_symbol.get("definitions", []) if item.get("behavior")
    ]
    if len(base_definitions) != 1 or len(target_definitions) != 1:
        return {
            "comparison_status": "NOT_COMPARABLE",
            "reason": "EXPECTED_ONE_DEFINITION_WITH_BEHAVIOR",
            "presence": (
                "BOTH" if base_definitions and target_definitions
                else "BASE_ONLY" if base_definitions
                else "TARGET_ONLY" if target_definitions
                else "NEITHER"
            ),
            "changed_fields": [],
            "source_changed": None,
            "base": base_definitions[0]["behavior"] if len(base_definitions) == 1 else None,
            "target": target_definitions[0]["behavior"] if len(target_definitions) == 1 else None,
        }
    base, target = base_definitions[0]["behavior"], target_definitions[0]["behavior"]
    checks = (
        ("kind", base["kind"], target["kind"]),
        ("signature", base["signature"], target["signature"]),
        ("decorators", base["decorators"], target["decorators"]),
        ("docstring_summary", base["docstring_summary"], target["docstring_summary"]),
        ("docstring_sha256", base["docstring_sha256"], target["docstring_sha256"]),
        (
            "raises",
            sorted(item["type"] for item in base["raises"]),
            sorted(item["type"] for item in target["raises"]),
        ),
        (
            "assertions",
            sorted(item["test"] for item in base["assertions"]),
            sorted(item["test"] for item in target["assertions"]),
        ),
        ("source_sha256", base["source_sha256"], target["source_sha256"]),
    )
    changed = [name for name, left, right in checks if left != right]
    truncated = bool(
        base_symbol.get("truncated") or target_symbol.get("truncated")
        or base.get("truncated") or target.get("truncated")
    )
    return {
        "comparison_status": (
            "PARTIAL" if truncated else "COMPLETE_FOR_REPORTED_BEHAVIOR"
        ),
        "reason": None,
        "presence": "BOTH",
        "changed_fields": changed,
        "source_changed": base["source_sha256"] != target["source_sha256"],
        "base": base,
        "target": target,
    }


def _committed_definition_side(
    root: Path, ref: str, path: str, symbol: str, limit: int,
) -> dict[str, Any]:
    """Read only the literal committed regular blob needed by this inquiry."""
    entry = committed_file_entries(root, ref, (path,), literal_objects=True)[path]
    side: dict[str, Any] = {
        "status": entry["status"], "ref": ref, "git_object": entry["git_object"],
        "definitions_total": None, "behavior": None,
    }
    if entry["status"] != "REGULAR_FILE":
        return side
    oid = entry["git_object"]
    if not isinstance(oid, str) or not re.fullmatch(r"[0-9a-f]{40}", oid):
        raise ValueError("committed definition has no exact regular blob identity")
    raw = read_committed_blob(root, oid, max_bytes=COMMITTED_PYTHON_MAX_SOURCE_BYTES)
    source = raw.decode("utf-8-sig")
    try:
        tree = ast.parse(source, filename=path)
    except SyntaxError as exc:
        raise ValueError(f"committed definition source has a Python syntax error at line {exc.lineno}") from exc
    definitions = [
        node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and node.name == symbol
    ]
    side["definitions_total"] = len(definitions)
    if len(definitions) == 1:
        node = definitions[0]
        if ast.get_source_segment(source, node) is None:
            raise ValueError("committed definition source segment unavailable")
        side["behavior"] = _behavior_surface(node, source, path, limit)
    return side


def build_committed_definition_comparison(
    root: Path, base_ref: str, target_ref: str, path: str, *,
    symbol: str, limit: int = 25,
) -> dict[str, Any]:
    """Compare unique bounded definitions without acquiring wider relationships.

    Operands are raw committed blobs, not checkout/filter-converted bytes.
    No caller, test, guard-scenario inventory or runtime effect is assessed.
    """
    if not 1 <= limit <= _MAX_LIMIT or not _SYMBOL.fullmatch(symbol):
        raise ValueError("committed definition comparison requires a symbol and limit 1..250")
    if not path.endswith(".py"):
        raise ValueError("committed definition comparison requires a literal Python path")
    base = _committed_definition_side(root, base_ref, path, symbol, limit)
    target = base if target_ref == base_ref else _committed_definition_side(
        root, target_ref, path, symbol, limit,
    )

    def context(side: dict[str, Any]) -> dict[str, Any] | None:
        if side["status"] != "REGULAR_FILE":
            return None
        behavior = side["behavior"]
        return {
            "definitions": [{"behavior": behavior}] if behavior is not None else [],
            "truncated": bool(behavior and behavior["truncated"]),
        }

    return {
        "base": base, "target": target,
        "symbol_behavior_comparison": _behavior_comparison(context(base), context(target)),
        "source_basis": "COMMITTED_GIT_BLOB_UTF8",
    }


def _guard_consumer_side(
    symbol: Mapping[str, Any], comparison: Mapping[str, Any], side: str,
) -> dict[str, Any]:
    package = symbol["package_reexport_context"]
    references = [
        *(("DIRECT", row) for row in symbol["direct_references"]),
        *(("PACKAGE_REEXPORT", row) for row in package["consumer_references"]),
    ]
    return _match_guard_consumer_references(
        comparison, side, references, references_partial=bool(
            symbol["counts"]["direct_references"] != len(symbol["direct_references"])
            or symbol["counts"]["parse_failures"] or symbol["star_import_observed"]
            or package["status"] != "OBSERVED_SYNTAX"
        ),
    )


def _guard_consumer_context(
    comparison: Mapping[str, Any], base: Mapping[str, Any] | None,
    target: Mapping[str, Any] | None,
) -> dict[str, Any]:
    if comparison["comparison_status"] == "NOT_COMPARABLE" or base is None or target is None:
        return {"status": "NOT_COMPARABLE", "base": None, "target": None}
    left = _guard_consumer_side(base, comparison, "base")
    right = _guard_consumer_side(target, comparison, "target")
    return {
        "status": "PARTIAL" if "PARTIAL" in (left["status"], right["status"]) else "OBSERVED_SYNTAX",
        "base": left,
        "target": right,
    }


def build_source_review_comparison(
    root: Path, base_ref: str, target_ref: str, path: str, *,
    limit: int = 25, symbol: str | None = None,
) -> dict[str, Any]:
    """Pair existing exact-commit source views for one focal review path.

    Identity membership is not behavioral equivalence. When a symbol is
    selected, an additional source-level behavior surface may be compared;
    semantic behavior, runtime execution and test coverage are still not
    inferred. Missing or non-regular entries never become invented empty
    source inventories.
    """

    if not 1 <= limit <= _MAX_LIMIT:
        raise ValueError("source relationship limit must be 1..250")
    if any(not re.fullmatch(r"[0-9a-f]{40}", ref) for ref in (base_ref, target_ref)):
        raise ValueError("source review requires two full 40-character Git SHAs")
    if symbol is not None and not _SYMBOL.fullmatch(symbol):
        raise ValueError("--source-symbol must be one Python identifier")
    path = _safe_path(path)
    if not path.endswith(".py"):
        raise ValueError("--source-path requires a repository-relative .py file")
    base_side = _review_side(root, base_ref, path, limit, symbol)
    target_side = (
        base_side if target_ref == base_ref
        else _review_side(root, target_ref, path, limit, symbol)
    )
    base, target = base_side["relationships"], target_side["relationships"]
    comparisons: dict[str, Any] = {}
    behavior_comparison = None
    guard_comparison = None
    guard_consumer_context = None
    if base is not None and target is not None:
        base_target_parsed = base["target_parse_error"] is None
        target_target_parsed = target["target_parse_error"] is None
        base_repo_parsed = base_target_parsed and base["counts"]["parse_failures"] == 0
        target_repo_parsed = target_target_parsed and target["counts"]["parse_failures"] == 0
        for field, identity, entire_repo in (
            ("direct_imports", lambda row: row["module"], False),
            ("direct_importers", lambda row: row["path"], True),
            ("test_references", lambda row: row["path"], True),
            ("top_level_symbols", lambda row: f'{row["kind"]}:{row["name"]}', False),
        ):
            comparisons[field] = _compare_identities(
                base, target, field, identity,
                base_parsed=base_repo_parsed if entire_repo else base_target_parsed,
                target_parsed=target_repo_parsed if entire_repo else target_target_parsed,
            )
        base_symbol, target_symbol = base["symbol_context"], target["symbol_context"]
        if base_symbol is not None and target_symbol is not None:
            for field, identity in (
                ("direct_references", lambda row: row["path"]),
                ("test_candidates", lambda row: f'{row["path"]}::{row["test_name"]}'),
            ):
                comparisons[f"symbol_{field}"] = _compare_identities(
                    base_symbol, target_symbol, field, identity,
                    base_parsed=base_symbol["counts"]["parse_failures"] == 0,
                    target_parsed=target_symbol["counts"]["parse_failures"] == 0,
                )
            if symbol is not None:
                behavior_comparison = _behavior_comparison(base_symbol, target_symbol)
    if symbol is not None:
        guard_comparison = compare_guard_scenarios(
            base["symbol_context"]["verification_scenarios"]
            if base is not None and base["symbol_context"] is not None else None,
            target["symbol_context"]["verification_scenarios"]
            if target is not None and target["symbol_context"] is not None else None,
        )
        guard_consumer_context = _guard_consumer_context(
            guard_comparison,
            base["symbol_context"] if base is not None else None,
            target["symbol_context"] if target is not None else None,
        )
    return {
        "path": path, "symbol": symbol, "base": base_side, "target": target_side,
        "identity_comparisons": comparisons,
        "symbol_behavior_comparison": behavior_comparison,
        **({
            "symbol_guard_comparison": guard_comparison,
            "symbol_guard_consumer_context": guard_consumer_context,
        } if symbol is not None else {}),
        "truncated": (
            any(side is not None and side["truncated"] for side in (base, target))
            or (
                behavior_comparison is not None
                and behavior_comparison["comparison_status"] == "PARTIAL"
            )
            or (
                guard_comparison is not None
                and guard_comparison["comparison_status"] == "VISIBLE_ONLY"
            )
        ),
        "limits": [
            "Only this focal path receives paired committed source context. Other paths are not compared.",
            "Membership compares returned module, file, kind:name or test identities, not line positions, signatures or full source bodies.",
            "Both means visible at both revisions, not unchanged behavior or identical source.",
            "VISIBLE_ONLY differences are returned-list differences, not established additions or removals as a whole.",
            "Directional membership qualifies a visible one-sided identity only when the opposite inventory is complete for the reported syntactic identity; otherwise absence on that side is unassessed. Qualified entries do not imply an exhaustive change set or runtime dependency change.",
            "Even complete identity lists are limited to the underlying syntactic scanner; missing runtime or semantic relationships are NOT ASSESSED.",
            "Absent or non-regular tree entries and unavailable symbol contexts are not compared as empty inventories.",
            "Symbol behavior compares source-level signature, decorators, docstring summary/hash, direct raises/asserts and exact definition source hash; semantic or runtime behavioral equivalence is NOT ASSESSED.",
            "A source-hash difference can be formatting, comments or any body edit; inspect the reported fields and original source.",
            "Symbol guard comparison groups full returned condition text, guard kind and expected exception by multiplicity. It does not pair individual sites or establish logical equivalence, reachability, exception-message changes or execution effects.",
            "Clipped condition text and omitted scenarios prevent a complete guard-group comparison. VISIBLE_ONLY counts are not established additions or removals.",
            "Guard-consumer context links syntactic mentions of keyword-capable parameters in differing guard groups to same-revision explicit keyword syntax at visible non-test direct/re-export call occurrences. No parameter binding, value flow, runtime calls, coverage, consumer impact or safety is inferred; no match is NOT ASSESSED, not no dependency.",
            "No uncommitted bytes, test coverage, change safety, transitive impact or authorization are established.",
        ],
    }


_ROUTE_DETAIL_LIMIT = 20
_ROUTE_LIMITS = (
    "Each edge is a Python AST import module-name candidate mapped to exactly one tracked path, not a verified import or runtime dependency.",
    "Route evidence reads literal committed Git blobs (UTF-8, with BOM support), not checkout-normalized or filter-transformed bytes. Nonregular source entries are not parsed.",
    "Module names use the existing root/src and relative-import conventions; package-member candidates may be attributes or re-exports rather than modules actually imported.",
    "The search follows outgoing import candidates only. Conditional, local and type-checking imports are included; dynamic imports, package initialization, reflection and external resolution are NOT ASSESSED.",
    "The first witnessed path is a shortest-hop path in the explored candidate graph, not necessarily a globally shortest or unique dependency path.",
    "A negative or partial result is not proof of independence, absence of cycles, architectural conformance or semantic impact.",
    "No target code or tests are executed, no semantic knowledge is promoted, and no change is authorized.",
)


def _route_path(path: str) -> str:
    """Require an explicit normalized repository-relative Python path."""
    normalized = _safe_path(path)
    if (normalized != path or not path.endswith(".py")
            or "\\" in path or ":" in path or path.startswith("-")
            or any(ord(c) < 32 or ord(c) == 127 for c in path)):
        raise ValueError("source route requires normalized repository-relative .py paths")
    return normalized


def build_source_route(
    root: str | Path, target_ref: str, from_path: str, to_path: str, *,
    max_hops: int = 6, max_files: int = 80,
    avoid_edge: tuple[str, str] | None = None,
) -> dict[str, Any]:
    """Find one bounded directed witness, optionally excluding one candidate edge."""
    if not re.fullmatch(r"[0-9a-f]{40}", target_ref):
        raise ValueError("source route requires a full 40-character Git SHA")
    if not 1 <= max_hops <= 6 or not 1 <= max_files <= 250:
        raise ValueError("source route requires max_hops 1..6 and max_files 1..250")
    start, destination = _route_path(from_path), _route_path(to_path)
    if start == destination:
        raise ValueError("source route requires two distinct source paths")
    root = Path(root).resolve()
    entries = committed_python_entries(root, target_ref)
    if avoid_edge is not None:
        left, right = (_route_path(path) for path in avoid_edge)
        if left == right or any(entries.get(path, {}).get("status") != "REGULAR_FILE"
                                for path in (left, right)):
            raise ValueError("avoided edge requires two distinct committed regular Python paths")
        avoid_edge = (left, right)
    return _search_committed_route(
        root, target_ref, entries, start, destination, max_hops, max_files,
        **({"avoid_edge": avoid_edge} if avoid_edge is not None else {}),
    )


def _search_committed_route(
    root: Path, target_ref: str, entries: Mapping[str, dict[str, str | None]],
    start: str, destination: str, max_hops: int, max_files: int, *,
    overlay_sources: Mapping[str, bytes] | None = None,
    avoid_edge: tuple[str, str] | None = None,
) -> dict[str, Any]:
    for path in (start, destination):
        if entries.get(path, {}).get("status") != "REGULAR_FILE":
            raise ValueError(f"source route endpoint is not a committed regular Python file: {path}")
    modules: dict[str, list[str]] = {}
    for path, entry in sorted(entries.items()):
        # A directory is not a tracked module path. Other nonregular entries
        # remain candidates so their ambiguity/read gaps are not erased.
        if entry["mode"] != "040000":
            modules.setdefault(_module_for_path(path), []).append(path)
    queue = deque([(start, 0)])
    discovered = {start}
    parent: dict[str, dict[str, Any]] = {}
    failures: list[dict[str, str]] = []
    ambiguities: list[dict[str, Any]] = []
    inspected = 0
    unresolved = 0
    ambiguous_total = 0
    hop_frontier = 0
    avoided_candidates = 0
    found = False
    while queue and inspected < max_files and not found:
        current, depth = queue.popleft()
        inspected += 1
        try:
            entry = entries[current]
            oid = entry["git_object"]
            if entry["status"] != "REGULAR_FILE":
                raise ValueError("committed Python entry is not a regular file")
            if overlay_sources is not None and current in overlay_sources:
                raw = overlay_sources[current]
                if oid is not None or len(raw) > COMMITTED_PYTHON_MAX_SOURCE_BYTES:
                    raise ValueError("invalid or oversized verified Python overlay source")
            else:
                if not isinstance(oid, str):
                    raise ValueError("committed Python entry is not a regular file")
                raw = read_committed_blob(root, oid, max_bytes=COMMITTED_PYTHON_MAX_SOURCE_BYTES)
            tree = ast.parse(raw.decode("utf-8-sig"), filename=current)
        except (OSError, ValueError, RuntimeError, RecursionError, SyntaxError) as exc:
            failures.append({"path": current, "reason": str(exc)[:300]})
            continue
        fingerprint = hashlib.sha256(raw).hexdigest()
        # Deterministic source-order candidate expansion. Retain the first
        # witnessed edge to each path; BFS never revisits a discovered path.
        candidates = sorted(
            (line, module, names, type(node).__name__)
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for module, line, names in _import_candidates(current, node)
        )
        for line, module, names, syntax_kind in candidates:
            matches = modules.get(module, [])
            if not matches:
                unresolved += 1
                continue
            if len(matches) != 1:
                ambiguous_total += 1
                if len(ambiguities) < _ROUTE_DETAIL_LIMIT:
                    ambiguities.append({
                        "from_path": current, "line": line, "module_candidate": module,
                        "candidate_path_count": len(matches), "candidate_paths": matches[:_ROUTE_DETAIL_LIMIT],
                    })
                continue
            next_path = matches[0]
            # Preserve module inventory and ambiguity semantics.
            # Exclusion constrains traversal, not the committed source.
            if avoid_edge == (current, next_path):
                avoided_candidates += 1
                continue
            if next_path in discovered:
                continue
            discovered.add(next_path)
            parent[next_path] = {
                "from_path": current, "to_path": next_path, "module_candidate": module,
                "line": line, "imported_names": list(names), "syntax_kind": syntax_kind,
                "source_sha256": fingerprint, "source_git_object": oid,
                **({"source_origin": ("VERIFIED_PATCH_BYTES" if current in overlay_sources
                                      else "LITERAL_COMMITTED_BASE")}
                   if overlay_sources is not None else {}),
                "evidence_ref": f"file:{current}:line:{line}",
                "basis": "UNIQUE_TRACKED_MODULE_NAME_CANDIDATE",
            }
            if next_path == destination:
                found = True
                break
            if depth + 1 < max_hops:
                queue.append((next_path, depth + 1))
            else:
                hop_frontier += 1
    route: list[dict[str, Any]] = []
    if found:
        current = destination
        while current != start:
            edge = parent[current]
            route.append(edge)
            current = edge["from_path"]
        route.reverse()
    budget_exhausted = bool(queue and not found and inspected >= max_files)
    incomplete = bool(failures or ambiguous_total or budget_exhausted)
    return {
        "code": "SEMANTIC_SOURCE_ROUTE",
        "target_ref": target_ref, "from_path": start, "to_path": destination,
        "source_basis": ("LITERAL_COMMITTED_BASE_PLUS_VERIFIED_PATCH_BYTES"
                         if overlay_sources is not None else "COMMITTED_GIT_BLOB_UTF8"),
        "status": ("FOUND" if found else "NOT_ASSESSED" if incomplete
                   else "NO_ROUTE_FOUND_WITHIN_BOUNDS"),
        "route": route, "hop_count": len(route) if found else None,
        **({"excluded_edge": {"from_path": avoid_edge[0], "to_path": avoid_edge[1]}}
           if avoid_edge is not None else {}),
        "search": {
            "max_hops": max_hops, "max_files": max_files,
            "source_file_byte_limit": COMMITTED_PYTHON_MAX_SOURCE_BYTES,
            "inspected_files": inspected, "discovered_paths": len(discovered),
            "queued_uninspected_paths": len(queue),
            "hop_frontier_paths": hop_frontier,
            **({"excluded_edge_candidates_skipped": avoided_candidates}
               if avoid_edge is not None else {}),
            "file_budget_exhausted": budget_exhausted,
            "parse_or_read_failure_total": len(failures),
            "parse_or_read_failures": failures[:_ROUTE_DETAIL_LIMIT],
            "ambiguous_candidate_total": ambiguous_total,
            "ambiguous_candidates": ambiguities,
            "unresolved_candidate_total": unresolved,
            "search_partial": incomplete,
            "detail_limit": _ROUTE_DETAIL_LIMIT,
            "detail_truncated": (len(failures) > _ROUTE_DETAIL_LIMIT
                                 or ambiguous_total > len(ambiguities)
                                 or any(x["candidate_path_count"] > len(x["candidate_paths"])
                                        for x in ambiguities)),
        },
        "runtime_dependency_established": False, "semantic_impact_established": False,
        "tests_executed": False, "action_authorized": False,
        "explicit_limits": (
            [_ROUTE_LIMITS[0],
             "Candidate route uses literal committed BASE blobs for unchanged paths and verified patch bytes for changed paths. No candidate commit or checkout-wide source equivalence is asserted.",
             *_ROUTE_LIMITS[2:]]
            if overlay_sources is not None else [
                *_ROUTE_LIMITS,
                *(["The nominated directed edge is excluded from traversal after unique module matching. Source bytes, module membership and ambiguity are unchanged. A skipped candidate count is not a count of distinct runtime dependencies. Zero skipped candidates does not establish that the edge is absent. A positive witness avoids the nominated syntactic edge only; a negative is scoped to this bounded constrained search, not removal safety or runtime independence."]
                  if avoid_edge is not None else []),
            ]
        ),
    }


def _route_comparison_side(
    root: Path, ref: str, start: str, destination: str, max_hops: int, max_files: int,
) -> dict[str, Any]:
    entries = committed_python_entries(root, ref)
    return _route_inventory_side(root, ref, entries, start, destination, max_hops, max_files)


def _route_inventory_side(
    root: Path, ref: str, entries: Mapping[str, dict[str, str | None]],
    start: str, destination: str, max_hops: int, max_files: int, *,
    overlay_sources: Mapping[str, bytes] | None = None,
) -> dict[str, Any]:
    endpoints = {
        "from_path": entries.get(start, {}).get("status", "ABSENT_FROM_TREE"),
        "to_path": entries.get(destination, {}).get("status", "ABSENT_FROM_TREE"),
    }
    if any(status != "REGULAR_FILE" for status in endpoints.values()):
        return {"ref": ref, "endpoint_status": endpoints,
                "status": "ENDPOINT_UNAVAILABLE", "result": None}
    result = _search_committed_route(
        root, ref, entries, start, destination, max_hops, max_files,
        **({"overlay_sources": overlay_sources} if overlay_sources is not None else {}),
    )
    return {"ref": ref, "endpoint_status": endpoints,
            "status": result["status"], "result": result}


def build_source_route_comparison(
    root: str | Path, base_ref: str, target_ref: str, from_path: str, to_path: str, *,
    max_hops: int = 6, max_files: int = 80,
) -> dict[str, Any]:
    """Compare two bounded witnesses, retaining each exact committed observation.

    The absence of an endpoint or an incomplete negative search is not an
    observed disappearance of an import route. No rename matching is attempted.
    """
    if any(not re.fullmatch(r"[0-9a-f]{40}", ref) for ref in (base_ref, target_ref)):
        raise ValueError("source route comparison requires two full 40-character Git SHAs")
    if not 1 <= max_hops <= 6 or not 1 <= max_files <= 250:
        raise ValueError("source route requires max_hops 1..6 and max_files 1..250")
    start, destination = _route_path(from_path), _route_path(to_path)
    if start == destination:
        raise ValueError("source route requires two distinct source paths")
    root = Path(root).resolve()
    # Both revisions are independently classified; a missing or non-regular
    # endpoint must never be presented as a completed negative search.
    base = _route_comparison_side(root, base_ref, start, destination, max_hops, max_files)
    target = (base if base_ref == target_ref else
              _route_comparison_side(root, target_ref, start, destination, max_hops, max_files))
    comparison, same_sequence, hop_delta = _compare_route_observations(base, target)
    return {
        "code": "SEMANTIC_SOURCE_ROUTE_COMPARISON",
        "base_ref": base_ref, "target_ref": target_ref,
        "from_path": start, "to_path": destination,
        "max_hops_per_revision": max_hops, "max_files_per_revision": max_files,
        "base": base, "target": target,
        "comparison_status": comparison,
        "same_witness_path_sequence": same_sequence,
        "witness_hop_count_delta": hop_delta,
        "runtime_dependency_established": False, "semantic_impact_established": False,
        "tests_executed": False, "action_authorized": False,
        "explicit_limits": [
            *_ROUTE_LIMITS,
            "The same exact path names and search bounds are used on both revisions; rename matching is NOT ASSESSED.",
            "An absent or non-regular endpoint is not searched and does not imply a route was added or removed.",
            "NOT_COMPARABLE includes unavailable endpoints and incomplete negative searches; inspect each side.",
            "Witness differences compare returned observations only; they do not establish dependency addition or removal.",
            "Path-sequence equality and hop delta concern the selected witnesses, not equivalence of source, all routes or architecture.",
        ],
    }


def _compare_route_observations(base: dict, target: dict) -> tuple[str, bool | None, int | None]:
    statuses = (base["status"], target["status"])
    dispositions = {
        ("FOUND", "FOUND"): "WITNESS_ON_BOTH",
        ("FOUND", "NO_ROUTE_FOUND_WITHIN_BOUNDS"): "BASE_WITNESS_TARGET_NO_WITNESS_WITHIN_BOUNDS",
        ("NO_ROUTE_FOUND_WITHIN_BOUNDS", "FOUND"): "TARGET_WITNESS_BASE_NO_WITNESS_WITHIN_BOUNDS",
        ("NO_ROUTE_FOUND_WITHIN_BOUNDS", "NO_ROUTE_FOUND_WITHIN_BOUNDS"): "NO_WITNESS_WITHIN_BOUNDS_ON_EITHER",
    }
    comparison = dispositions.get(statuses, "NOT_COMPARABLE")
    same_sequence = None
    hop_delta = None
    if comparison == "WITNESS_ON_BOTH":
        base_result, target_result = base["result"], target["result"]
        base_sequence = [(edge["from_path"], edge["to_path"]) for edge in base_result["route"]]
        target_sequence = [(edge["from_path"], edge["to_path"]) for edge in target_result["route"]]
        same_sequence = base_sequence == target_sequence
        hop_delta = target_result["hop_count"] - base_result["hop_count"]
    return comparison, same_sequence, hop_delta


def validate_candidate_route_pairs(pairs: tuple[tuple[str, str], ...]) -> None:
    """Bound explicitly selected architecture questions before materialization."""
    if not 1 <= len(pairs) <= 4 or len(set(pairs)) != len(pairs):
        raise ValueError("candidate source routes require 1..4 distinct directed path pairs")
    for start, destination in pairs:
        if _route_path(start) == _route_path(destination):
            raise ValueError("source route requires two distinct source paths")


def build_candidate_source_routes(
    root: Path, base_ref: str, before: Mapping[str, bytes | None],
    after: Mapping[str, bytes], pairs: tuple[tuple[str, str], ...],
) -> dict[str, Any]:
    """Use only the independently verified rehearsal's captured Python operands.

    An exact literal committed BASE plus explicit admitted Python changes
    is a different source basis from a normalized checkout. Establish the
    literal preimage of every modification before constructing the overlay.
    """
    validate_candidate_route_pairs(pairs)
    if not after or set(before) != set(after):
        raise ValueError("candidate source routes require an exact changed Python scope")
    entries = committed_python_entries(root, base_ref)
    candidate_entries = dict(entries)
    origins = []
    for path, raw in sorted(after.items()):
        _route_path(path)
        if len(raw) > COMMITTED_PYTHON_MAX_SOURCE_BYTES:
            raise ValueError("candidate route source exceeds the Python byte bound")
        entry = entries.get(path)
        preimage = before[path]
        if preimage is None:
            if entry is not None:
                raise ValueError("candidate route addition is not absent from the literal BASE tree")
            mode = "100644"
        else:
            if entry is None or entry["status"] != "REGULAR_FILE" or not isinstance(entry["git_object"], str):
                raise ValueError("candidate route preimage is not a literal regular BASE file")
            if read_committed_blob(root, entry["git_object"], max_bytes=COMMITTED_PYTHON_MAX_SOURCE_BYTES) != preimage:
                raise ValueError("candidate route preimage differs from literal committed BASE bytes")
            mode = entry["mode"]
        candidate_entries[path] = {"status": "REGULAR_FILE", "mode": mode, "git_object": None}
        origins.append({
            "path": path, "base_git_object": entry["git_object"] if entry is not None else None,
            "before_sha256": hashlib.sha256(preimage).hexdigest() if preimage is not None else None,
            "after_sha256": hashlib.sha256(raw).hexdigest(),
        })
    results = []
    for start, destination in pairs:
        base = _route_inventory_side(root, base_ref, entries, start, destination, 6, 80)
        candidate = _route_inventory_side(
            root, base_ref, candidate_entries, start, destination, 6, 80,
            overlay_sources=after,
        )
        comparison, same_sequence, hop_delta = _compare_route_observations(base, candidate)
        # The overlay has no committed target identity. Keep its BASE address
        # separately; the enclosing rehearsal supplies its actual patch digest.
        candidate["ref"] = None
        if candidate["result"] is not None:
            candidate["result"].pop("target_ref")
            candidate["result"]["base_ref"] = base_ref
        results.append({
            "from_path": start, "to_path": destination, "base": base, "candidate": candidate,
            "comparison_status": comparison.replace("TARGET", "CANDIDATE"),
            "same_witness_path_sequence": same_sequence, "witness_hop_count_delta": hop_delta,
        })
    return {
        "code": "SEMANTIC_CANDIDATE_SOURCE_ROUTES",
        "base_ref": base_ref, "changed_python_sources": origins,
        "max_hops_per_side": 6, "max_files_per_side": 80, "routes": results,
        "runtime_dependency_established": False, "semantic_impact_established": False,
        "tests_executed": False, "action_authorized": False,
        "explicit_limits": [
            "1..4 explicit directed Python path pairs; each side independently searches with the existing bounded import-candidate semantics.",
            "Literal BASE membership and preimages are verified for every changed Python path. Candidate membership adds only admitted new Python files; no deletion or rename matching.",
            "Candidate route edges distinguish exact patch bytes (null Git object) from literal BASE blobs. No committed target or equivalence to a whole materialized checkout is asserted.",
            "Unavailable endpoints and incomplete negatives are NOT_COMPARABLE. Witness changes compare observations, not runtime dependency removal or design acceptance.",
            "The enclosing rehearsal preserves exact patch identity and ordinary BASE review and preflight; no target execution, candidate knowledge admission or action authorization.",
        ],
    }
