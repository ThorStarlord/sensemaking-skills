"""Bounded authored GDScript defaults beside direct scene assignments.

This source instrument does not parse or evaluate Godot programs. It compares
explicitly nominated scalar export declarations and literal scene witnesses.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from .source_access import committed_file_entries, read_committed_blob
from .worktree_context import guarded_git_text

_MAX_BYTES = 512 * 1024
_MAX_LITERAL_CHARS = 128
_DECL = re.compile(r"^@export[ \t]+var[ \t]+([A-Za-z_][A-Za-z_0-9]*)(?=[ \t:=#]|$)")
_LITERAL = r"(?:-?(?:[0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?|true|false)"
_VALUE = re.compile(r"^\s*(?:(?::\s*(?:int|float|bool)\s*)?=|:=)\s*(" + _LITERAL + r")\s*(?:#.*)?$")


def scan_literal_export_defaults(raw: bytes, properties: tuple[str, ...]) -> dict[str, Any]:
    """Recognize only column-zero, single-line plain @export var literals."""
    digest = hashlib.sha256(raw).hexdigest()
    try:
        if len(raw) > _MAX_BYTES:
            raise ValueError("SCRIPT_EXCEEDS_BOUND")
        text = raw.decode("utf-8-sig")
        # Refuse scripts whose multiline lexical context this scanner cannot
        # distinguish, rather than match a declaration inside a string.
        if '\0' in text or '"""' in text or "'''" in text or re.search(r"\\\r?\n", text):
            raise ValueError("UNSUPPORTED_MULTILINE_OR_NUL_SOURCE")
    except UnicodeError:
        return {"assessment": "NOT_ASSESSED", "reason": "INVALID_UTF8", "source_sha256": digest, "properties": []}
    except ValueError as exc:
        return {"assessment": "NOT_ASSESSED", "reason": str(exc), "source_sha256": digest, "properties": []}
    matches: dict[str, list[tuple[int, str | None]]] = {name: [] for name in properties}
    for number, line in enumerate(text.split("\n"), 1):
        line = line.rstrip("\r")
        match = _DECL.match(line)
        if match is None or match[1] not in matches:
            continue
        value = _VALUE.fullmatch(line[match.end():])
        literal = value[1] if value and len(value[1]) <= _MAX_LITERAL_CHARS else None
        matches[match[1]].append((number, literal))
    rows = []
    for name, witnesses in matches.items():
        assessment = ("NO_RECOGNIZED_PLAIN_EXPORT_DECLARATION" if not witnesses else
                      "MULTIPLE_PLAIN_EXPORT_DECLARATIONS" if len(witnesses) != 1 else
                      "UNSUPPORTED_PLAIN_EXPORT_DEFAULT" if witnesses[0][1] is None else
                      "RECOGNIZED_LITERAL_DEFAULT")
        rows.append({"property": name, "assessment": assessment,
                     "declaration_lines": [line for line, _ in witnesses[:20]],
                     "declaration_count": len(witnesses),
                     "authored_default": witnesses[0][1] if assessment == "RECOGNIZED_LITERAL_DEFAULT" else None})
    return {"assessment": "SCANNED", "source_sha256": digest, "properties": rows}


def _scene_relationships(script: dict[str, Any], scenes: list[dict[str, Any]],
                         resource: str, properties: tuple[str, ...]) -> list[dict[str, Any]]:
    defaults = {row["property"]: row for row in script["properties"]}
    results = []
    for scene in scenes:
        nodes = []
        for node in scene.get("node_contexts", []):
            bindings = node["bindings"]
            if (len(bindings) != 1 or bindings[0]["kind"] != "NODE_SCRIPT"
                    or bindings[0]["target_path"] != resource or node["declared_node_type"] is None):
                continue
            observations = {row["property"]: row for row in node["node_property_observations"]}
            rows = []
            for name in properties:
                observation = observations[name]
                default = defaults.get(name, {"assessment": "NOT_ASSESSED", "authored_default": None})
                scene_status = observation["assessment"]
                expr = next((row["authored_value"] for row in node["node_properties"]
                             if row["property"] == name), None) if scene_status == "RECOGNIZED_AUTHORED_EXPRESSION" else None
                relation = "NOT_ASSESSED"
                if default["assessment"] == "RECOGNIZED_LITERAL_DEFAULT":
                    if scene_status == "RECOGNIZED_AUTHORED_EXPRESSION":
                        relation = "SCENE_EXPRESSION_AND_LITERAL_DEFAULT"
                    elif scene_status == "NO_RECOGNIZED_AUTHORED_EXPRESSION":
                        relation = "LITERAL_DEFAULT_WITHOUT_RECOGNIZED_SCENE_EXPRESSION"
                rows.append({"property": name, "relationship": relation,
                             "scene_assessment": scene_status, "scene_expression": expr,
                             "scene_property_lines": observation["property_lines"],
                             "script_assessment": default["assessment"], "script_default": default["authored_default"]})
            nodes.append({"node_name": node["node_name"], "node_line": node["node_line"],
                          "parent": node["parent"], "properties": rows})
        results.append({"scene_path": scene["scene_path"],
                        "assessment": ("DIRECT_BINDINGS_PROJECTED" if nodes else
                                       "SCENE_NOT_ASSESSED" if scene["assessment"] != "SCANNED" else
                                       "NO_RECOGNIZED_UNAMBIGUOUS_DIRECT_SCRIPT_BINDING"),
                        "nodes": nodes})
    return results


def build_script_default_context(root: Path, ref: str, resource: str, properties: tuple[str, ...],
                                 read_overlay: Any, changes: dict[str, dict[str, Any]],
                                 base_scenes: list[dict[str, Any]], candidate_scenes: list[dict[str, Any]]) -> dict[str, Any]:
    """Use the same literal-BASE and verified-overlay identity contract as scenes."""
    entry = committed_file_entries(root, ref, (resource,), literal_objects=True)[resource]
    before = after = None
    reason = "BASE_SCRIPT_NOT_REGULAR"
    if entry["status"] == "REGULAR_FILE":
        oid = entry["git_object"]
        if not isinstance(oid, str):
            raise ValueError("scene script BASE blob identity unavailable")
        size = int(guarded_git_text(root, "--no-replace-objects", "cat-file", "-s", oid).strip())
        reason = "BASE_SCRIPT_EXCEEDS_BOUND"
        if 0 <= size <= _MAX_BYTES:
            before = read_committed_blob(root, oid, max_bytes=_MAX_BYTES)
            after = read_overlay(resource)
            reason = "OVERLAY_SCRIPT_UNAVAILABLE_OR_EXCEEDS_BOUND"
            if after is not None:
                change = changes.get(resource)
                if change is None:
                    if before != after:
                        raise ValueError("scene script unchanged source disagrees with literal BASE")
                elif (change["before_sha256"] != hashlib.sha256(before).hexdigest()
                      or change["after_sha256"] != hashlib.sha256(after).hexdigest()):
                    raise ValueError("scene script source disagrees with verified patch bytes")
    def project(raw: bytes | None, scenes: list[dict[str, Any]]) -> dict[str, Any]:
        view = (scan_literal_export_defaults(raw, properties) if raw is not None else
                {"assessment": "NOT_ASSESSED", "reason": reason, "source_sha256": None, "properties": []})
        return {"script_path": resource, **view,
                "scene_relationships": _scene_relationships(view, scenes, resource, properties)}
    return {
        "base_script_defaults": {"script_entry": entry, **project(before, base_scenes)},
        "candidate_script_defaults": {"source_origin": ("NOT_ASSESSED" if after is None else
                                      "VERIFIED_PATCH_BYTES" if resource in changes else "BYTE_VERIFIED_UNCHANGED_BASE"),
                                      **project(after, candidate_scenes)},
    }
