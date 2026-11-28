"""Bounded verification scenario candidates from a Python symbol's guards.

This module turns direct ``raise`` and ``assert`` guards into reviewable
scenario candidates. It does not generate executable tests, prove reachability,
or establish coverage, correctness or expected behavior.
"""

from __future__ import annotations

import ast
from typing import Any, Iterable, Mapping

_MAX_LIMIT = 50
_MAX_REQUESTED = 250
_LIMITS = (
    "Direct raise/assert guards only; helper validation, decorators, nested functions, "
    "runtime dispatch and exception behavior are NOT ASSESSED.",
    "Suggested inputs are heuristic boundary hints from literal comparisons, not proven "
    "counterexamples, test cases or reachable states.",
    "Conditions combine syntactic enclosing if/elif/else branch predicates and the "
    "failed assertion predicate, if any; they are not complete execution path conditions.",
    "Unconditional means no such predicate was extracted, not proven reachability. "
    "Other control flow, prior statements, side effects and assertion enablement are NOT ASSESSED.",
    "Condition text is limited to 500 characters and may depend on local variables, "
    "imports or state that the signature does not expose.",
    "Keyword parameter mentions are syntactic names among keyword-capable parameters in an unclipped predicate; lexical binding, shadowing, data flow and values are NOT ASSESSED.",
    "A scenario candidate is not test coverage, pass status, semantic correctness or change authorization.",
)


def _exception_name(exc: ast.AST | None) -> str:
    if exc is None:
        return "bare raise"
    if isinstance(exc, ast.Call):
        return ast.unparse(exc.func)
    return ast.unparse(exc)


def _ancestor_conditions(
    node: ast.AST, parents: dict[ast.AST, ast.AST], root: ast.AST,
) -> list[ast.AST] | None:
    conditions: list[ast.AST] = []
    child = node
    current = parents.get(child)
    while current is not None and current is not root:
        if isinstance(current, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            return None
        if isinstance(current, ast.If):
            if child in current.orelse:
                conditions.append(ast.UnaryOp(op=ast.Not(), operand=current.test))
            elif child in current.body:
                conditions.append(current.test)
        child = current
        current = parents.get(child)
    return list(reversed(conditions))


def _boundary_hints(
    tests: Iterable[ast.AST], parameters: set[str], module_constants: dict[str, int],
) -> tuple[list[str], str]:
    hints: set[str] = set()
    for test in tests:
        for node in ast.walk(test):
            if not isinstance(node, ast.Compare):
                continue
            sides = [node.left, *node.comparators]
            names = [side.id for side in sides if isinstance(side, ast.Name) and side.id in parameters]
            constants: list[int] = []
            for side in sides:
                if isinstance(side, ast.Constant) and isinstance(side.value, int) and not isinstance(side.value, bool):
                    constants.append(side.value)
                elif isinstance(side, ast.Name) and side.id in module_constants:
                    constants.append(module_constants[side.id])
            for name in names:
                for value in constants:
                    for candidate in (value - 1, value, value + 1):
                        hints.add(f"{name}={candidate}")
    ordered = sorted(hints, key=lambda item: (item.split("=")[0], int(item.split("=")[1])))
    return ordered[:8], "BOUNDARY_CONSTANTS" if ordered else "NOT_ASSESSED"


def build_guard_scenarios(
    tree: ast.AST, source: str, path: str, symbol: str, *, limit: int = 50,
) -> dict[str, Any]:
    """Return direct guard-derived scenario candidates for one top-level symbol."""

    if not 1 <= limit <= _MAX_REQUESTED:
        raise ValueError("verification scenario limit must be 1..250")
    effective_limit = min(limit, _MAX_LIMIT)
    definitions = [
        node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        and node.name == symbol
    ]
    module_constants = {
        node.targets[0].id: node.value.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, int)
        and not isinstance(node.value.value, bool)
    }
    if not definitions:
        return {
            "symbol": symbol,
            "definitions": [],
            "scenarios": [],
            "counts": {"guards": 0, "scenarios": 0, "with_input_hints": 0},
            "coverage_status": "NOT_ASSESSED",
            "truncated": False,
            "limits": list(_LIMITS),
        }
    if any(isinstance(node, ast.ClassDef) for node in definitions):
        return {
            "symbol": symbol,
            "definitions": [{"line": node.lineno, "kind": "class"} for node in definitions],
            "scenarios": [],
            "counts": {"guards": 0, "scenarios": 0, "with_input_hints": 0},
            "coverage_status": "NOT_ASSESSED",
            "truncated": False,
            "limits": [
                *_LIMITS,
                "Class definitions are not expanded into methods; select a function/method symbol.",
            ],
        }

    parents: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent
    scenarios: list[dict[str, Any]] = []
    guards = 0
    with_hints = 0
    for definition in definitions:
        parameters = {
            arg.arg for arg in (
                definition.args.posonlyargs + definition.args.args + definition.args.kwonlyargs
            )
        }
        keyword_parameters = {
            arg.arg for arg in definition.args.args + definition.args.kwonlyargs
        }
        for node in ast.walk(definition):
            if not isinstance(node, (ast.Raise, ast.Assert)):
                continue
            if isinstance(node, ast.Raise):
                conditions = _ancestor_conditions(node, parents, definition)
                if conditions is None:
                    continue
                expected = _exception_name(node.exc)
                kind = "RAISE"
            else:
                conditions = _ancestor_conditions(node, parents, definition)
                if conditions is None:
                    continue
                conditions.append(ast.UnaryOp(op=ast.Not(), operand=node.test))
                expected = "AssertionError"
                kind = "ASSERT"
            guards += 1
            hints, hint_basis = _boundary_hints(conditions, parameters, module_constants)
            if hints:
                with_hints += 1
            if not conditions:
                condition = "unconditional"
            elif len(conditions) == 1:
                condition = ast.unparse(conditions[0])
            else:
                condition = ast.unparse(ast.BoolOp(op=ast.And(), values=conditions))
            if len(scenarios) < effective_limit:
                scenarios.append({
                    "kind": kind,
                    "condition": condition[:500],
                    "condition_truncated": len(condition) > 500,
                    "keyword_parameter_mentions": sorted({
                        name.id for predicate in conditions for name in ast.walk(predicate)
                        if isinstance(name, ast.Name) and isinstance(name.ctx, ast.Load)
                        and name.id in keyword_parameters
                    }) if len(condition) <= 500 else None,
                    "expected": expected,
                    "suggested_inputs": hints,
                    "input_hint_basis": hint_basis,
                    "line": node.lineno,
                    "definition_line": definition.lineno,
                    "evidence_ref": f"file:{path}:{node.lineno}",
                })
    truncated = guards > len(scenarios)
    return {
        "symbol": symbol,
        "definitions": [
            {"line": node.lineno, "kind": "function"} for node in definitions
        ],
        "scenarios": scenarios,
        "counts": {
            "guards": guards,
            "scenarios": len(scenarios),
            "with_input_hints": with_hints,
        },
        "coverage_status": "PARTIAL" if truncated else "COMPLETE_FOR_DIRECT_GUARDS",
        "truncated": truncated,
        "limits": list(_LIMITS),
    }


def compare_guard_scenarios(
    base: Mapping[str, Any] | None, target: Mapping[str, Any] | None,
) -> dict[str, Any]:
    """Compare visible syntactic guard groups, not execution or site identity.

    Require exactly one function definition per side. Retain multiplicity
    and the actual source locations without asserting correspondence between
    individual occurrences at different revisions.
    """
    if base is None or target is None:
        return {
            "comparison_status": "NOT_COMPARABLE",
            "reason": "GUARD_CONTEXT_UNAVAILABLE",
            "changed_groups": [],
        }
    if any(
        len(side.get("definitions", [])) != 1
        or side["definitions"][0]["kind"] != "function"
        or side.get("coverage_status") not in {"COMPLETE_FOR_DIRECT_GUARDS", "PARTIAL"}
        for side in (base, target)
    ):
        return {
            "comparison_status": "NOT_COMPARABLE",
            "reason": "EXPECTED_ONE_FUNCTION_WITH_GUARD_CONTEXT",
            "changed_groups": [],
        }

    def collect(side: Mapping[str, Any]) -> tuple[dict, dict[str, Any]]:
        groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
        excluded = 0
        for row in side["scenarios"]:
            # A clipped (or unmarked) prefix is not a complete predicate.
            if row.get("condition_truncated") is not False:
                excluded += 1
                continue
            key = (row["kind"], row["condition"], row["expected"])
            groups.setdefault(key, []).append({
                "line": row["line"],
                "definition_line": row["definition_line"],
                "evidence_ref": row["evidence_ref"],
                "keyword_parameter_mentions": row.get("keyword_parameter_mentions"),
            })
        total = side["counts"]["guards"]
        omitted = total - len(side["scenarios"])
        return groups, {
            "guard_total": total,
            "returned": len(side["scenarios"]),
            "omitted": omitted,
            "excluded_condition_text": excluded,
            "list_complete": (
                side["coverage_status"] == "COMPLETE_FOR_DIRECT_GUARDS"
                and not side["truncated"] and omitted == 0 and excluded == 0
            ),
        }

    old, base_scope = collect(base)
    new, target_scope = collect(target)
    changes = []
    matched = 0
    for key in sorted(old.keys() | new.keys()):
        left, right = old.get(key, []), new.get(key, [])
        matched += min(len(left), len(right))
        if len(left) != len(right):
            kind, condition, expected = key
            changes.append({
                "kind": kind,
                "condition": condition,
                "expected": expected,
                "base_count": len(left),
                "target_count": len(right),
                "base_occurrences": left,
                "target_occurrences": right,
            })
    return {
        "comparison_status": (
            "COMPLETE_FOR_REPORTED_GUARDS"
            if base_scope["list_complete"] and target_scope["list_complete"]
            else "VISIBLE_ONLY"
        ),
        "reason": None,
        "base_scope": base_scope,
        "target_scope": target_scope,
        "matched_occurrences": matched,
        "changed_groups": changes,
    }
