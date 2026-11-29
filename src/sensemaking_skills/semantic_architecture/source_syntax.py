"""Pure Python source-syntax primitives shared by committed and prospective analysis.

These functions consume verified source bytes, paths, parsed syntax and supplied
source fingerprints.
They do not resolve a runtime binding, open a repository, index source or
execute target code. Git/source access and semantic judgment remain separate.
"""
from __future__ import annotations

import ast
import re
from pathlib import PurePosixPath
from typing import Any, Iterable, Mapping

_SYMBOL = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")


def _parse_python_source(raw: bytes, path: str) -> tuple[str, ast.Module]:
    """Decode and parse supplied bytes without opening a path or evaluating code."""
    source = raw.decode("utf-8-sig")
    return source, ast.parse(source, filename=path)


def _safe_path(path: str) -> str:
    value = PurePosixPath(path)
    if value.is_absolute() or ".." in value.parts or not value.parts:
        raise ValueError("source relationships require a repository-relative path")
    return value.as_posix()


def _module_for_path(path: str) -> str:
    value = path.removeprefix("src/")
    if value.endswith(".py"):
        value = value[:-3]
    parts = value.split("/")
    if parts and parts[-1] == "__init__":
        parts = parts[:-1]
    return ".".join(parts)


def _package_for_path(path: str) -> list[str]:
    if path.endswith("/__init__.py") or path == "__init__.py":
        return _module_for_path(path).split(".") if _module_for_path(path) else []
    return _module_for_path(path).split(".")[:-1]


def _import_from_base(path: str, node: ast.ImportFrom) -> str | None:
    """Resolve an ImportFrom base to an absolute module, or None if impossible."""

    package = _package_for_path(path)
    level = node.level or 0
    if level:
        if level - 1 > len(package):
            return None
        package = package[: len(package) - (level - 1)]
        return ".".join(filter(None, [*package, *(node.module or "").split(".")]))
    return node.module or ""


def _import_bindings(
    path: str, tree: ast.AST, target_module: str, symbol: str,
    *, binding_lines: set[int] | None = None,
) -> tuple[set[str], set[str], bool]:
    """Return local symbol aliases, module aliases and star-import status.

    Optionally retain the syntactic import lines for matching named bindings.
    """

    symbol_aliases: set[str] = set()
    module_aliases: set[str] = set()
    star_import = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name != target_module:
                    continue
                if alias.asname or "." not in alias.name:
                    module_aliases.add(alias.asname or alias.name)
                    if binding_lines is not None:
                        binding_lines.add(node.lineno)
        elif isinstance(node, ast.ImportFrom):
            base = _import_from_base(path, node)
            if base is None:
                continue
            if base == target_module:
                for alias in node.names:
                    if alias.name == "*":
                        star_import = True
                    elif alias.name == symbol:
                        symbol_aliases.add(alias.asname or alias.name)
                        if binding_lines is not None:
                            binding_lines.add(node.lineno)
            else:
                for alias in node.names:
                    if alias.name == "*":
                        continue
                    candidate = f"{base}.{alias.name}" if base else alias.name
                    if candidate == target_module:
                        module_aliases.add(alias.asname or alias.name)
                        if binding_lines is not None:
                            binding_lines.add(node.lineno)
    return symbol_aliases, module_aliases, star_import


def _reference_nodes(
    tree: ast.AST, symbol: str, symbol_aliases: set[str], module_aliases: set[str],
) -> list[tuple[int, int, str]]:
    parents: dict[ast.AST, ast.AST] = {}
    for parent in ast.walk(tree):
        for child in ast.iter_child_nodes(parent):
            parents[child] = parent
    references: list[tuple[int, int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in symbol_aliases and isinstance(node.ctx, ast.Load):
            parent = parents.get(node)
            kind = "CALL" if isinstance(parent, ast.Call) and parent.func is node else "NAME"
            references.append((node.lineno, node.col_offset, kind))
        elif (
            isinstance(node, ast.Attribute) and node.attr == symbol
            and isinstance(node.ctx, ast.Load)
            and isinstance(node.value, ast.Name) and node.value.id in module_aliases
        ):
            parent = parents.get(node)
            kind = "CALL" if isinstance(parent, ast.Call) and parent.func is node else "ATTRIBUTE"
            references.append((node.lineno, node.col_offset, kind))
    return references


def _visible_call_sites(
    tree: ast.AST, references: list[tuple[int, int, str]], limit: int,
    source_sha256: str,
) -> dict[tuple[int, int], dict[str, Any]]:
    """Retain call syntax only for already-selected syntactic reference locations."""
    selected = {(line, column) for line, column, kind in references[:limit] if kind == "CALL"}
    if not selected:
        return {}
    parents = {
        child: parent
        for parent in ast.walk(tree)
        for child in ast.iter_child_nodes(parent)
    }
    calls: dict[tuple[int, int], dict[str, Any]] = {}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not isinstance(node.func, (ast.Name, ast.Attribute)):
            continue
        # Match the same simple Name/Attribute shape as _reference_nodes.
        # A chained call such as f().g() can share f's start coordinates.
        if isinstance(node.func, ast.Attribute) and not isinstance(node.func.value, ast.Name):
            continue
        location = (node.func.lineno, node.func.col_offset)
        if location not in selected:
            continue
        container = parents.get(node)
        while container is not None and not isinstance(
            container, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
        ):
            container = parents.get(container)
        lexical_container = None if container is None else {
            "kind": type(container).__name__,
            "name": getattr(container, "name", "<lambda>"),
            "line": container.lineno,
        }
        keywords = []
        for keyword in node.keywords[:20]:
            expression = ast.unparse(keyword.value)
            keywords.append({
                "name": keyword.arg,
                "expression": expression[:240],
                "expression_truncated": len(expression) > 240,
            })
        callee = ast.unparse(node.func)
        calls[location] = {
            "callee": callee[:240],
            "callee_truncated": len(callee) > 240,
            "source_sha256": source_sha256,
            "lexical_container": lexical_container,
            "positional_argument_count": len(node.args),
            "starred_positional_count": sum(isinstance(arg, ast.Starred) for arg in node.args),
            "keyword_argument_count": len(node.keywords),
            "keyword_unpacking_count": sum(keyword.arg is None for keyword in node.keywords),
            "keyword_arguments": keywords,
            "keywords_omitted": max(0, len(node.keywords) - len(keywords)),
        }
    return calls


def _match_guard_consumer_references(
    comparison: Mapping[str, Any], side: str,
    references: Iterable[tuple[str, Mapping[str, Any]]], *, references_partial: bool,
) -> dict[str, Any]:
    """Join same-side changed guard mentions to already-selected call syntax."""
    mentioned: dict[str, set[str]] = {}
    for group in comparison["changed_groups"]:
        for occurrence in group[f"{side}_occurrences"]:
            for name in occurrence.get("keyword_parameter_mentions") or []:
                mentioned.setdefault(name, set()).add(occurrence["evidence_ref"])

    matched = []
    call_count = missing_details = unexpanded_calls = clipped_calls = 0
    for provenance, reference in references:
        if reference["kind"] != "CALL":
            continue
        call_count += 1
        call = reference.get("call_site")
        if call is None:
            missing_details += 1
            continue
        if call["positional_argument_count"] or call["keyword_unpacking_count"]:
            unexpanded_calls += 1
        if (call["callee_truncated"] or call["keywords_omitted"]
                or any(item["expression_truncated"] for item in call["keyword_arguments"])):
            clipped_calls += 1
        arguments = [
            {**item, "guard_evidence_refs": sorted(mentioned[item["name"]])}
            for item in call["keyword_arguments"] if item["name"] in mentioned
        ]
        if not arguments:
            continue
        matched.append({
            "provenance": provenance,
            "path": reference["path"],
            "line": reference["line"],
            "column": reference["column"],
            "lexical_container": call["lexical_container"],
            "callee": call["callee"],
            "source_sha256": call["source_sha256"],
            "evidence_refs": reference.get("evidence_refs") or [reference["evidence_ref"]],
            "matching_keyword_arguments": arguments,
            **({"package_reexport": reference["package_reexport"]}
               if provenance == "PACKAGE_REEXPORT" else {}),
        })
    partial = bool(
        comparison["comparison_status"] != "COMPLETE_FOR_REPORTED_GUARDS"
        or references_partial or missing_details or clipped_calls
    )
    return {
        "status": "PARTIAL" if partial else "OBSERVED_SYNTAX",
        "guard_keyword_parameters": sorted(mentioned),
        "guard_evidence_by_keyword": {name: sorted(refs) for name, refs in sorted(mentioned.items())},
        "reported_call_occurrences": call_count,
        "matching_call_occurrences": len(matched),
        "call_occurrences_without_details": missing_details,
        "call_occurrences_with_unexpanded_arguments": unexpanded_calls,
        "call_occurrences_with_clipped_details": clipped_calls,
        "matching_calls": matched,
    }
