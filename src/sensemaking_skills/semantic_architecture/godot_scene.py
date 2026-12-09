"""Bounded Godot 4 text-scene composition, not an engine or full parser."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

_MAX_BYTES = 512 * 1024
_MAX_ROWS = 200
_QUOTED = r'"(?:[^"\\]|\\.)*"'
_EXT = r'ExtResource\(\s*' + _QUOTED + r'\s*\)'
_ARRAY = r'\[\s*(?:' + _QUOTED + r'(?:\s*,\s*' + _QUOTED + r')*)?\s*\]'
_ATTR = re.compile(
    r'([A-Za-z_][A-Za-z_0-9]*)\s*=\s*('
    + "|".join((_QUOTED, _EXT, _ARRAY, r'-?\d+', r'true|false')) + r')(?=\s|$)'
)
_SCRIPT = re.compile(r'script\s*=\s*(' + _EXT + r')\s*$')
_EXT_ID = re.compile(r'ExtResource\(\s*(' + _QUOTED + r')\s*\)$')
_PROPERTY = re.compile(r"([A-Za-z_][A-Za-z_0-9]*)\s*=\s*(.*)$")


def _literal_path(path: str) -> str:
    if (not path or len(path) > 1024 or path.startswith(("/", "~"))
            or "\\" in path or ":" in path
            or any(part in ("", ".", "..") for part in path.split("/"))
            or any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF for c in path)):
        raise ValueError("scene composition requires literal repository-relative paths")
    return path


def _quoted(value: str | None) -> str | None:
    if value is None or not re.fullmatch(_QUOTED, value) or "\\" in value:
        return None
    return value[1:-1]


def _resource_path(uri: str | None, project_root: str) -> str | None:
    if not uri or not uri.startswith("res://"):
        return None
    try:
        relative = _literal_path(uri[6:])
        return _literal_path(relative if project_root == "." else project_root + "/" + relative)
    except ValueError:
        return None


def _attributes(line: str, section: str) -> dict[str, str] | None:
    prefix = "[" + section + " "
    if not line.startswith(prefix) or not line.endswith("]"):
        return None
    remaining = line[len(prefix):-1].strip()
    result = {}
    while remaining:
        match = _ATTR.match(remaining)
        if match is None or match[1] in result:
            return None
        result[match[1]] = match[2]
        remaining = remaining[match.end():].lstrip()
    return result


def _source_lines(text: str):
    """Skip continuation lines inside quoted or compound values."""
    quoted = False
    stack: list[str] = []
    closing = {"[": "]", "(": ")", "{": "}"}
    for number, raw in enumerate(text.split("\n"), 1):
        continuation = quoted or bool(stack)
        escaped = False
        stop = len(raw)
        for index, char in enumerate(raw):
            if escaped:
                escaped = False
            elif quoted and char == "\\":
                escaped = True
            elif char == '"':
                quoted = not quoted
            elif not quoted:
                if char == ";":
                    stop = index
                    break
                if char in closing:
                    stack.append(closing[char])
                elif char in "])}":
                    if not stack or stack.pop() != char:
                        raise ValueError(f"unbalanced compound value at scene line {number}")
        if not continuation:
            yield number, raw[:stop].strip(), quoted or bool(stack)
    if quoted or stack:
        raise ValueError("unterminated quoted or compound value in scene source")


def _validate_property_names(names: tuple[str, ...], kind: str) -> None:
    if (len(names) > 5 or len(set(names)) != len(names)
            or any(not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", name) or len(name) > 128
                   for name in names)):
        raise ValueError(f"select up to five distinct literal node {kind}property names")


def scan_scene_composition(
    raw: bytes, project_root: str = ".", *, resource_properties: tuple[str, ...] = (),
    node_properties: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Recognize literal format-3 external declarations and node bindings.

    Pure source inspection; membership, object identity and runtime meaning
    are the caller's separate responsibilities.
    """
    if len(raw) > _MAX_BYTES:
        raise ValueError("scene exceeds the 512-KiB inspection bound")
    if project_root != ".":
        _literal_path(project_root)
    _validate_property_names(resource_properties, "resource ")
    _validate_property_names(node_properties, "")
    text = raw.decode("utf-8-sig")
    declarations: list[dict[str, Any]] = []
    bindings: list[dict[str, Any]] = []
    properties: list[dict[str, Any]] = []
    configurations: list[dict[str, Any]] = []
    issues: list[dict[str, Any]] = []
    issue_total = 0
    node = None
    header_seen = False

    def issue(line: int, reason: str) -> None:
        nonlocal issue_total
        issue_total += 1
        if len(issues) < 20:
            issues.append({"line": line, "reason": reason})

    def binding(line: int, kind: str, expression: str) -> None:
        match = _EXT_ID.fullmatch(expression)
        identifier = _quoted(match[1]) if match else None
        if not identifier:
            issue(line, "UNSUPPORTED_RESOURCE_BINDING")
            return
        if len(bindings) >= _MAX_ROWS:
            raise ValueError("scene exceeds the 200-binding inspection bound")
        bindings.append({**node, "binding_line": line, "kind": kind, "resource_id": identifier})

    for number, line, continues in _source_lines(text):
        if not line:
            continue
        if not header_seen:
            header = _attributes(line, "gd_scene")
            if continues or header is None or header.get("format") != "3":
                raise ValueError("scene composition supports literal Godot format-3 text scenes")
            header_seen = True
            continue
        if line.startswith("["):
            node = None
            if line.startswith("[ext_resource"):
                attrs = None if continues else _attributes(line, "ext_resource")
                identifier = _quoted(attrs.get("id")) if attrs else None
                if not identifier:
                    issue(number, "UNSUPPORTED_EXTERNAL_DECLARATION")
                    continue
                if len(declarations) >= _MAX_ROWS:
                    raise ValueError("scene exceeds the 200-declaration inspection bound")
                uri = _quoted(attrs.get("path"))
                target = _resource_path(uri, project_root)
                if target is None:
                    issue(number, "UNSUPPORTED_RESOURCE_PATH")
                declarations.append({
                    "resource_id": identifier, "line": number,
                    "declared_type": _quoted(attrs.get("type")), "uri": uri,
                    "uid": _quoted(attrs.get("uid")), "target_path": target,
                })
            elif line.startswith("[node"):
                attrs = None if continues else _attributes(line, "node")
                name = _quoted(attrs.get("name")) if attrs else None
                parent = _quoted(attrs.get("parent")) if attrs else None
                if not name or ("parent" in attrs and parent is None):
                    issue(number, "UNSUPPORTED_NODE_HEADER")
                    continue
                node = {"node_name": name, "parent": parent,
                        "declared_node_type": _quoted(attrs.get("type")), "node_line": number}
                if "instance" in attrs:
                    binding(number, "NODE_INSTANCE", attrs["instance"])
            continue
        if node is not None and node_properties:
            prop = _PROPERTY.fullmatch(line)
            if prop is not None and prop[1] in node_properties:
                if len(configurations) >= _MAX_ROWS:
                    raise ValueError("scene exceeds the 200-node-property inspection bound")
                value = prop[2]
                supported = not continues and bool(value) and len(value) <= 1024
                configurations.append({
                    **node, "property": prop[1], "property_line": number,
                    "authored_value": value if supported else None,
                    "status": "AUTHORED_EXPRESSION" if supported else "NOT_ASSESSED",
                })
                if not supported:
                    issue(number, "UNSUPPORTED_NOMINATED_NODE_PROPERTY")
        if node is not None and resource_properties:
            prop = _PROPERTY.fullmatch(line)
            if prop is not None and prop[1] in resource_properties:
                if len(properties) >= _MAX_ROWS:
                    raise ValueError("scene exceeds the 200-property inspection bound")
                uri = None if continues else _quoted(prop[2])
                target = _resource_path(uri, project_root)
                external = None if continues else _EXT_ID.fullmatch(prop[2])
                identifier = _quoted(external[1]) if external else None
                row = {
                    **node, "property": prop[1], "property_line": number,
                    "uri": uri, "target_path": target,
                    "status": "LITERAL_RESOURCE_PATH" if target else "NOT_ASSESSED",
                }
                if identifier:
                    # Resolve scene-local declaration identity only after the
                    # entire bounded declaration list is known.
                    row["resource_id"] = identifier
                elif target is None:
                    issue(number, "UNSUPPORTED_NOMINATED_RESOURCE_PROPERTY")
                properties.append(row)
        if node is not None and re.match(r"script\s*=", line):
            match = None if continues else _SCRIPT.fullmatch(line)
            if match is not None:
                binding(number, "NODE_SCRIPT", match[1])
            elif not re.fullmatch(r"script\s*=\s*null", line):
                issue(number, "UNSUPPORTED_SCRIPT_PROPERTY")
    if not header_seen:
        raise ValueError("scene header is missing")
    by_id: dict[str, list[dict[str, Any]]] = {}
    for row in declarations:
        by_id.setdefault(row["resource_id"], []).append(row)
    for rows in by_id.values():
        if len(rows) > 1:
            issue(rows[0]["line"], "DUPLICATE_EXTERNAL_RESOURCE_ID")
    for row in bindings:
        matches = by_id.get(row["resource_id"], [])
        if len(matches) != 1:
            row["declaration_status"] = "MISSING" if not matches else "AMBIGUOUS"
            row["declaration_line"] = None
            row["target_path"] = None
            issue(row["binding_line"], "UNRESOLVED_EXTERNAL_BINDING")
        else:
            declaration = matches[0]
            row["declaration_status"] = "FOUND"
            row["declaration_line"] = declaration["line"]
            row["target_path"] = declaration["target_path"]
    for row in properties:
        if "resource_id" not in row:
            continue
        matches = by_id.get(row["resource_id"], [])
        if len(matches) != 1:
            row["declaration_status"] = "MISSING" if not matches else "AMBIGUOUS"
            row["declaration_line"] = None
            issue(row["property_line"], "UNRESOLVED_NOMINATED_EXTERNAL_PROPERTY")
        else:
            declaration = matches[0]
            row["declaration_status"] = "FOUND"
            row["declaration_line"] = declaration["line"]
            row["uri"] = declaration["uri"]
            row["target_path"] = declaration["target_path"]
            if row["target_path"] is not None:
                row["status"] = "EXTERNAL_RESOURCE_PATH"
    return {
        "declarations": declarations, "bindings": bindings,
        **({"requested_resource_properties": list(resource_properties), "resource_properties": properties}
           if resource_properties else {}),
        **({"requested_node_properties": list(node_properties), "node_properties": configurations}
           if node_properties else {}),
        "issue_total": issue_total, "issues": issues,
        "issues_omitted": issue_total - len(issues),
        "source_sha256": hashlib.sha256(raw).hexdigest(),
    }


def build_scene_composition(
    root: str | Path, ref: str, scene_path: str, *, project_root: str = ".",
    resource_properties: tuple[str, ...] = (), node_properties: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Inspect one exact committed scene, then classify its literal targets."""
    from .source_access import committed_file_entries, read_committed_blob, workspace_checkout_root

    root = Path(root).resolve()
    if workspace_checkout_root(root) != root:
        raise ValueError("scene composition requires the exact Git checkout root")
    scene = _literal_path(scene_path)
    if not scene.endswith(".tscn"):
        raise ValueError("scene composition requires a .tscn source")
    if project_root != ".":
        _literal_path(project_root)
        if not scene.startswith(project_root + "/"):
            raise ValueError("scene must be inside the nominated Godot project root")
    marker = "project.godot" if project_root == "." else project_root + "/project.godot"
    entries = committed_file_entries(root, ref, (marker, scene), literal_objects=True)
    if any(row["status"] != "REGULAR_FILE" for row in entries.values()):
        raise ValueError("scene and nominated project.godot must be committed regular files")
    oid = entries[scene]["git_object"]
    if not isinstance(oid, str):
        raise ValueError("scene blob identity unavailable")
    raw = read_committed_blob(root, oid, max_bytes=_MAX_BYTES)
    result = scan_scene_composition(
        raw, project_root, resource_properties=resource_properties,
        **({"node_properties": node_properties} if node_properties else {}),
    )
    path_rows = result["declarations"] + result.get("resource_properties", [])
    targets = tuple(dict.fromkeys(row["target_path"] for row in path_rows
                                  if row["target_path"] is not None))
    target_entries = committed_file_entries(root, ref, targets, literal_objects=True)
    for row in path_rows + result["bindings"]:
        row["target_entry"] = target_entries.get(row["target_path"])
    return {
        "code": "SEMANTIC_GODOT_SCENE_COMPOSITION", "target_ref": ref,
        "scene_path": scene, "scene_git_blob": oid,
        "source_basis": "LITERAL_COMMITTED_GIT_BLOB", "project_root": project_root,
        "project_marker": entries[marker],
        **result,
        "runtime_composition_established": False, "action_authorized": False,
        "limits": [
            "Selected Godot format-3 text scene only; no full grammar or engine parser.",
            "Recognizes single-line external declarations, node headers and literal external script/instance bindings; unsupported recognized forms are disclosed.",
            "Only authored res:// paths under the nominated project are checked for literal tree membership. UID resolution, inherited scene expansion, internal resources, dynamic loads, class_name, non-nominated property references and runtime behavior are not assessed.",
            "No target resource contents are read; no project code, engine, import or tests are executed. Absence is not proof of no dependency.",
            "Optional explicitly nominated properties recognize single-line quoted res:// values and direct ExtResource identifiers on recognized nodes. External property references retain their identifier and unique recognized declaration witness; unresolved or unsupported paths remain NOT_ASSESSED. A reported path does not establish the property type, engine binding, consumption or behavior.",
            "512 KiB scene; at most 200 declarations, 200 bindings, 200 nominated property rows, 250 distinct literal target paths and 20 issue details.",
            *([
                "Optional nominated node properties retain bounded single-line authored expressions (up to 1024 characters and 200 rows); no expression evaluation, default, inherited or effective value is inferred.",
            ] if node_properties else []),
        ],
    }


def _focused_scene_observation(view: dict[str, Any], path: str) -> dict[str, Any]:
    """Keep distinct authored relations, including their original witnesses."""
    declarations = [row for row in view["declarations"] if row["target_path"] == path]
    bindings = [row for row in view["bindings"] if row["target_path"] == path]
    properties = [row for row in view.get("resource_properties", []) if row["target_path"] == path]
    return {
        "scene_path": view["scene_path"],
        "assessment": ("RECOGNIZED_MATCH" if declarations or bindings or properties
                       else "NO_RECOGNIZED_MATCH"),
        "declarations": declarations,
        "bindings": bindings,
        "resource_properties": properties,
    }


def _focused_node_contexts(view: dict[str, Any], focuses: set[str]) -> list[dict[str, Any]]:
    """Compose script/instance and property observations on the same node header.

    Co-occurrence is a source relationship, not evidence that a script reads
    a property, that a destination is reachable, or that a node can load.
    """
    by_node: dict[int, dict[str, Any]] = {}
    for kind, rows in (
        ("bindings", view["bindings"]),
        ("resource_properties", view.get("resource_properties", [])),
        ("node_properties", view.get("node_properties", [])),
    ):
        for row in rows:
            node = by_node.setdefault(row["node_line"], {
                key: row[key] for key in ("node_line", "node_name", "parent", "declared_node_type")
            })
            node.setdefault("bindings", [])
            node.setdefault("resource_properties", [])
            node.setdefault(kind, []).append(row)
    requested = view.get("requested_node_properties", [])
    result = []
    for _, node in sorted(by_node.items()):
        if not any(row["target_path"] in focuses
                   for row in node["bindings"] + node["resource_properties"]):
            continue
        if not requested and not (node["bindings"] and node["resource_properties"]):
            continue
        if requested:
            rows = node.setdefault("node_properties", [])
            observations = []
            for name in requested:
                witnesses = [row for row in rows if row["property"] == name]
                if not witnesses:
                    assessment = "NO_RECOGNIZED_AUTHORED_EXPRESSION"
                elif any(row["status"] != "AUTHORED_EXPRESSION" for row in witnesses):
                    assessment = "NOT_ASSESSED"
                elif len(witnesses) > 1:
                    assessment = "MULTIPLE_RECOGNIZED_AUTHORED_EXPRESSIONS"
                else:
                    assessment = "RECOGNIZED_AUTHORED_EXPRESSION"
                observations.append({
                    "property": name, "assessment": assessment,
                    "property_lines": [row["property_line"] for row in witnesses],
                })
            node["node_property_observations"] = observations
        result.append(node)
    return result


def build_scene_resource_uses(
    root: str | Path, ref: str, scene_paths: tuple[str, ...],
    resource_paths: tuple[str, ...], *, project_root: str = ".",
    resource_properties: tuple[str, ...] = (), scene_scope: str | None = None,
    node_properties: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Compare resource roles and optional authored configuration across scenes.

    Explicit selection stays strict. An optional literal directory scope
    discovers all committed .tscn leaf names within a finite bound; individual
    uninspectable scenes stay explicit, never become negative matches.
    """
    from .source_access import committed_file_entries, committed_tree_paths, workspace_checkout_root

    root = Path(root).resolve()
    if workspace_checkout_root(root) != root:
        raise ValueError("scene resource uses requires the exact Git checkout root")
    if project_root != ".":
        _literal_path(project_root)
    _validate_property_names(resource_properties, "resource ")
    _validate_property_names(node_properties, "")
    if not 1 <= len(resource_paths) <= 8 or len(set(resource_paths)) != len(resource_paths):
        raise ValueError("select 1..8 distinct resource paths")
    for path in resource_paths:
        _literal_path(path)
        if project_root != "." and not path.startswith(project_root + "/"):
            raise ValueError("resource must be inside the nominated Godot project root")

    marker = "project.godot" if project_root == "." else project_root + "/project.godot"
    if scene_scope is None:
        if not 1 <= len(scene_paths) <= 8 or len(set(scene_paths)) != len(scene_paths):
            raise ValueError("select 1..8 distinct scene paths or one scene scope")
        for path in scene_paths:
            _literal_path(path)
            if project_root != "." and not path.startswith(project_root + "/"):
                raise ValueError("scene must be inside the nominated Godot project root")
            if not path.endswith(".tscn"):
                raise ValueError("scene resource uses requires .tscn scene sources")
        selected = scene_paths
    else:
        if scene_paths:
            raise ValueError("scene scope and explicit scene paths are mutually exclusive")
        if scene_scope != ".":
            _literal_path(scene_scope)
        if (project_root != "." and scene_scope != project_root
                and not scene_scope.startswith(project_root + "/")):
            raise ValueError("scene scope must be inside the nominated Godot project root")
        if scene_scope != ".":
            scope_entry = committed_file_entries(
                root, ref, (scene_scope,), literal_objects=True,
            )[scene_scope]
            if scope_entry["mode"] != "040000":
                raise ValueError("scene scope requires a committed directory")
        marker_entry = committed_file_entries(
            root, ref, (marker,), literal_objects=True,
        )[marker]
        if marker_entry["status"] != "REGULAR_FILE":
            raise ValueError("nominated project.godot must be a committed regular file")
        prefix = "" if scene_scope == "." else scene_scope + "/"
        selected = tuple(sorted(path for path in committed_tree_paths(root, ref)
                                if path.startswith(prefix) and path.endswith(".tscn")))
        if not selected:
            raise ValueError("scene scope contains no committed .tscn leaf paths")
        if len(selected) > 64:
            raise ValueError(
                f"scene scope contains {len(selected)} .tscn paths (bound 64); "
                "choose narrower literal directory scopes or explicit scene paths"
            )

    views: dict[str, dict[str, Any]] = {}
    unassessed: dict[str, str] = {}
    for path in selected:
        try:
            views[path] = build_scene_composition(
                root, ref, path, project_root=project_root, resource_properties=resource_properties,
                **({"node_properties": node_properties} if node_properties else {}),
            )
        except (ValueError, OSError, UnicodeError, RuntimeError) as exc:
            if scene_scope is None:
                raise
            unassessed[path] = str(exc)

    entries = committed_file_entries(root, ref, resource_paths, literal_objects=True)
    focuses = set(resource_paths)

    def scene_row(path: str) -> dict[str, Any]:
        if path in unassessed:
            return {"scene_path": path, "assessment": "NOT_ASSESSED", "reason": unassessed[path]}
        view = views[path]
        return {
            **{key: view[key] for key in (
                "scene_path", "scene_git_blob", "source_sha256",
                "issue_total", "issues", "issues_omitted",
            )},
            "node_contexts": _focused_node_contexts(view, focuses),
            **({"assessment": "SCANNED"} if scene_scope is not None else {}),
        }

    def observation(path: str, resource: str) -> dict[str, Any]:
        if path in unassessed:
            return {"scene_path": path, "assessment": "NOT_ASSESSED", "reason": unassessed[path]}
        return _focused_scene_observation(views[path], resource)

    return {
        "code": "SEMANTIC_GODOT_SCENE_RESOURCE_USES",
        "target_ref": ref, "source_basis": "LITERAL_COMMITTED_GIT_BLOB",
        "project_root": project_root,
        "project_marker": (marker_entry if scene_scope is not None
                           else views[selected[0]]["project_marker"]),
        "requested_scene_paths": list(scene_paths),
        "requested_resource_paths": list(resource_paths),
        "requested_resource_properties": list(resource_properties),
        **({"requested_node_properties": list(node_properties)} if node_properties else {}),
        **({"scene_scope": {
            "directory": scene_scope, "inventory_paths": list(selected),
            "inventory_count": len(selected), "scanned_count": len(views),
            "unassessed_count": len(unassessed),
        }} if scene_scope is not None else {}),
        "scenes": [scene_row(path) for path in selected],
        "resources": [
            {
                "target_path": path, "target_entry": entries[path],
                "scene_observations": [observation(scene, path) for scene in selected],
            }
            for path in resource_paths
        ],
        "runtime_composition_established": False,
        "runtime_reachability_established": False,
        "action_authorized": False,
        "limits": [
            ("Only the explicitly selected scenes and resource paths are compared; no reverse dependency inventory or automatic recursive expansion."
             if scene_scope is None else
             "Scope discovery inventories committed .tscn leaf paths under one literal directory, at most 64. All selected paths are represented; uninspectable scenes are NOT_ASSESSED. No submodule traversal, referenced-resource expansion or runtime dependency inventory."),
            "Declarations, node script assignments, scene-instance bindings and explicitly nominated property references (literal res:// or direct ExtResource) remain separate source observations. External identifiers are resolved within their own scene only.",
            "Node contexts pair recognized bindings and nominated properties on the same physical node header in one scene; this does not establish property consumption, runtime behavior or a valid transition.",
            "NO_RECOGNIZED_MATCH means no match in the recognized rows of that selected scene, not absence of a resource use. Unsupported forms and scanner issues remain visible.",
            "Target tree-entry membership is checked literally, not Godot UID resolution or loadability. The engine, target resource contents, inherited scenes and dynamic loads are not inspected.",
            ("1..8 distinct scenes and 1..8 distinct focus resources; each scene inherits the ordinary 512-KiB, 200-per-row-family, 250-target-path and issue-detail bounds; at most five nominated property names."
             if scene_scope is None else
             "1..8 distinct focus resources; each scene inherits the ordinary 512-KiB, 200-per-row-family, 250-target-path and issue-detail bounds; at most five nominated resource property names."),
            *([
                "Node properties are bounded single-line authored expressions on the same recognized node as a focused resource role, not evaluated values, inherited/default settings or proof of script consumption. At most five names, 200 rows per scene and 1024 characters per expression.",
                "Named-property observations retain recognized focus nodes even when no expression is recognized. NO_RECOGNIZED_AUTHORED_EXPRESSION is scoped to the scanner's recognized rows, not proof of absence, inheritance or an effective default. Multiple expressions are not resolved; unsupported expressions remain NOT_ASSESSED.",
            ] if node_properties else []),
        ],
    }

def validate_scene_rehearsal(scene_paths: tuple[str, ...], resource: str | None,
                              properties: tuple[str, ...], project_root: str) -> None:
    """Validate one bounded, common authored-configuration question."""
    if not scene_paths and resource is None and not properties and project_root == ".":
        return
    if not 1 <= len(scene_paths) <= 8 or len(set(scene_paths)) != len(scene_paths):
        raise ValueError("scene rehearsal requires 1..8 distinct --scene-focus paths")
    if resource is None or not properties:
        raise ValueError("scene rehearsal requires --scene-resource and --scene-node-property")
    _validate_property_names(properties, "")
    if project_root != ".":
        _literal_path(project_root)
    for path in (*scene_paths, resource):
        _literal_path(path)
        if project_root != "." and not path.startswith(project_root + "/"):
            raise ValueError("scene rehearsal paths must be inside the nominated project root")
    if any(not path.endswith(".tscn") for path in scene_paths):
        raise ValueError("scene rehearsal focuses require .tscn source paths")


def build_candidate_scene_context(root: Path, ref: str, scene_paths: tuple[str, ...],
                                  resource: str, properties: tuple[str, ...], project_root: str,
                                  read_overlay: Any, files: list[dict[str, Any]]) -> dict[str, Any]:
    """Compose literal BASE and verified disposable-overlay source observations."""
    from .source_access import committed_file_entries, read_committed_blob

    validate_scene_rehearsal(scene_paths, resource, properties, project_root)
    marker = "project.godot" if project_root == "." else project_root + "/project.godot"
    changes = {row["path"]: row for row in files}
    if marker in changes:
        raise ValueError("scene rehearsal requires an unchanged project marker")
    entries = committed_file_entries(root, ref, (marker, *scene_paths), literal_objects=True)
    if any(row["status"] != "REGULAR_FILE" for row in entries.values()):
        raise ValueError("scene rehearsal requires committed regular project and scene entries")

    def project(path: str, raw: bytes) -> dict[str, Any]:
        digest = hashlib.sha256(raw).hexdigest()
        try:
            view = scan_scene_composition(raw, project_root, node_properties=properties)
        except (ValueError, UnicodeError) as exc:
            return {"source_sha256": digest, "assessment": "NOT_ASSESSED", "reason": str(exc)[:240]}
        return {"source_sha256": digest, "assessment": "SCANNED",
                "resource_observation": _focused_scene_observation({**view, "scene_path": path}, resource),
                "node_contexts": _focused_node_contexts(view, {resource}),
                "issue_total": view["issue_total"], "issues": view["issues"],
                "issues_omitted": view["issues_omitted"]}

    base_rows, candidate_rows = [], []
    for path in scene_paths:
        oid = entries[path]["git_object"]
        if not isinstance(oid, str):
            raise ValueError("scene rehearsal BASE blob identity unavailable")
        before = read_committed_blob(root, oid, max_bytes=_MAX_BYTES)
        after = read_overlay(path)
        if after is None:
            raise ValueError(f"scene rehearsal overlay source unavailable: {path}")
        base_digest = hashlib.sha256(before).hexdigest()
        candidate_digest = hashlib.sha256(after).hexdigest()
        change = changes.get(path)
        if change is None:
            if before != after:
                raise ValueError("scene rehearsal unchanged source disagrees with literal BASE")
        elif (change["before_sha256"] != base_digest or change["after_sha256"] != candidate_digest):
            raise ValueError("scene rehearsal source disagrees with verified patch bytes")
        base_rows.append({"scene_path": path, "scene_git_blob": oid, **project(path, before)})
        candidate_rows.append({"scene_path": path,
                               "source_origin": "VERIFIED_PATCH_BYTES" if change is not None else "BYTE_VERIFIED_UNCHANGED_BASE",
                               **project(path, after)})
    script_context = {}
    if resource.endswith(".gd"):
        from .godot_script_defaults import build_script_default_context
        script_context = build_script_default_context(
            root, ref, resource, properties, read_overlay, changes, base_rows, candidate_rows,
        )
    return {
        **script_context,
        "base_ref": ref, "project_root": project_root, "project_marker": entries[marker],
        "requested_scene_paths": list(scene_paths), "requested_resource_path": resource,
        "requested_node_properties": list(properties),
        "base_scenes": base_rows, "candidate_scenes": candidate_rows,
        "runtime_behavior_established": False, "action_authorized": False,
        "limits": [
            "Only explicit existing committed .tscn sources (1..8) are inspected. The ordinary scanner bounds and unsupported forms apply; unscannable bytes remain NOT_ASSESSED.",
            "BASE scene blobs are read literally and overlay bytes checked against the verified patch or exact unchanged BASE; the project marker is an unchanged regular tree entry, not an evaluated project.",
            "Focused observations are literal authored bindings and named expressions, not resolved target membership, inherited or effective defaults, script consumption or runtime behavior. A change to shared script bytes can preserve every authored scene expression.",
            *(["For an existing nominated .gd script, compare bounded single-line plain @export var numeric/bool defaults (128 characters per literal) with recognized expressions on unambiguous directly script-bound typed nodes. No effective value, inheritance, setter, runtime assignment, script validity or behavioral effect is inferred. Unrecognized syntax or missing source is not proof of no default."] if script_context else []),
            "No scope discovery, recursive dependencies, code execution, semantic equivalence or intervention selection is established by this projection.",
        ],
    }
