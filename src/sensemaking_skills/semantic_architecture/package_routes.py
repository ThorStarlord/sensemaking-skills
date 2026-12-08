"""Source-qualified routes through explicitly selected local package manifests.

A bare pnpm workspace marker and a matching declared package name support a
manifest-level candidate link, not package-manager resolution or runtime use.
No package is installed, loaded, built or executed by this operation.
"""
from __future__ import annotations

import hashlib
import json
from collections import deque
from pathlib import Path
from typing import Any

from .source_access import committed_file_entries, read_committed_blob

_FIELDS = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
_BARE_WORKSPACE_MARKERS = frozenset({"workspace:*", "workspace:^", "workspace:~"})
_MAX_MANIFEST_BYTES = 128 * 1024


def _manifest_path(path: str) -> str:
    # The shared committed-entry reader validates the literal path itself.
    if path.split("/")[-1] != "package.json" or path.startswith("-"):
        raise ValueError("package route requires literal repository-relative package.json paths")
    return path


def _parse_manifest(raw: bytes, path: str) -> tuple[dict[str, Any], int]:
    identical_duplicates = 0

    def pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
        nonlocal identical_duplicates
        result: dict[str, Any] = {}
        for key, value in items:
            if key in result:
                if json.dumps(result[key], sort_keys=True) != json.dumps(value, sort_keys=True):
                    raise ValueError("conflicting duplicate JSON key")
                identical_duplicates += 1
            result[key] = value
        return result

    def reject_constant(value: str) -> None:
        raise ValueError(f"non-JSON constant {value}")

    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=reject_constant)
        if not isinstance(data, dict):
            raise ValueError("manifest is not an object")
        name = data.get("name")
        if (not isinstance(name, str) or not name or len(name) > 214
                or any(ch.isspace() or ord(ch) < 32 or 0xD800 <= ord(ch) <= 0xDFFF for ch in name)):
            raise ValueError("manifest lacks a supported literal package name")
        for field in _FIELDS:
            entries = data.get(field, {})
            if not isinstance(entries, dict) or any(
                not isinstance(value, str) for value in entries.values()
            ):
                raise ValueError(f"unsupported {field} declaration shape")
        return data, identical_duplicates
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValueError(f"package manifest {path!r} NOT ASSESSED: {exc}") from exc


def build_package_route(
    root: Path, target_ref: str, from_path: str, to_path: str, *,
    manifest_paths: tuple[str, ...] = (), max_hops: int = 6, max_files: int = 80,
    avoid_edge: tuple[str, str] | None = None,
) -> dict[str, Any]:
    """Trace one shortest directed witness within a finite declared scope."""
    start, destination = _manifest_path(from_path), _manifest_path(to_path)
    paths = (start, destination, *(_manifest_path(path) for path in manifest_paths))
    if not 1 <= max_hops <= 6 or not 1 <= max_files <= 250:
        raise ValueError("package route requires max_hops 1..6 and max_files 1..250")
    if len(paths) != len(set(paths)) or len(paths) > max_files:
        raise ValueError("package route requires distinct manifests within --max-files; endpoints are included")
    entries = committed_file_entries(root, target_ref, paths, literal_objects=True)
    packages: dict[str, dict[str, Any]] = {}
    by_name: dict[str, list[str]] = {}
    witnesses: dict[str, dict[str, Any]] = {}
    for path in paths:
        entry = entries[path]
        if entry["status"] != "REGULAR_FILE":
            raise ValueError(f"package manifest {path!r} NOT ASSESSED: {entry['status']}")
        oid = entry["git_object"]
        assert oid is not None
        try:
            raw = read_committed_blob(root, oid, max_bytes=_MAX_MANIFEST_BYTES)
        except (OSError, ValueError) as exc:
            raise ValueError(f"package manifest {path!r} NOT ASSESSED: {exc}") from exc
        data, duplicate_count = _parse_manifest(raw, path)
        packages[path] = data
        by_name.setdefault(data["name"], []).append(path)
        witnesses[path] = {
            "path": path, "name": data["name"], "git_object": oid,
            "source_sha256": hashlib.sha256(raw).hexdigest(),
            "identical_duplicate_key_count": duplicate_count,
        }

    # A name is interpreted only within the explicit, fully acquired scope.
    # Preserve all field roles on each pair rather than claiming runtime edges.
    adjacency: dict[str, dict[str, list[dict[str, str]]]] = {path: {} for path in paths}
    counts = {"matched": 0, "outside_scope": 0, "ambiguous": 0, "unsupported_workspace": 0}
    for path, data in packages.items():
        for field in _FIELDS:
            for name, specifier in sorted(data.get(field, {}).items()):
                if not specifier.startswith("workspace:"):
                    continue
                if specifier not in _BARE_WORKSPACE_MARKERS:
                    counts["unsupported_workspace"] += 1
                    continue
                targets = by_name.get(name, [])
                if not targets:
                    counts["outside_scope"] += 1
                elif len(targets) != 1:
                    counts["ambiguous"] += 1
                else:
                    counts["matched"] += 1
                    adjacency[path].setdefault(targets[0], []).append({
                        "field": field, "name": name, "specifier": specifier,
                        "evidence_ref": f"file:{path}",
                    })

    if avoid_edge is not None:
        left, right = avoid_edge
        if right not in adjacency.get(left, {}) or left == right:
            raise ValueError("avoided edge must be one matched directed pair within the manifest scope")

    queue = deque([(start, (start,))])
    visited = {start}
    route: tuple[str, ...] | None = None
    hop_bound_reached = False
    while queue:
        current, chain = queue.popleft()
        if current == destination:
            route = chain
            break
        for successor in sorted(adjacency[current]):
            if (current, successor) == avoid_edge or successor in visited:
                continue
            if len(chain) - 1 >= max_hops:
                hop_bound_reached = True
                continue
            visited.add(successor)
            queue.append((successor, (*chain, successor)))

    hops = []
    if route is not None:
        for left, right in zip(route, route[1:]):
            hops.append({
                "from_path": left, "to_path": right,
                "from_git_object": witnesses[left]["git_object"],
                "to_git_object": witnesses[right]["git_object"],
                "target_name_evidence_ref": f"file:{right}",
                "declarations": adjacency[left][right],
            })
    return {
        "code": "SEMANTIC_PACKAGE_ROUTE", "target_ref": target_ref,
        "from_path": start, "to_path": destination,
        "route_status": "DECLARED_CANDIDATE_ROUTE_FOUND" if route else "NOT_ASSESSED",
        "route_paths": list(route) if route else [], "hops": hops,
        "max_hops": max_hops, "hop_bound_reached": hop_bound_reached,
        "avoided_edge": list(avoid_edge) if avoid_edge else None,
        "manifests": [witnesses[path] for path in paths],
        "workspace_declaration_counts": counts,
        "ambiguous_names": sorted(name for name, candidates in by_name.items() if len(candidates) > 1),
        "semantic_truth_established": False, "runtime_dependency_established": False,
        "action_authorized": False, "workspace_membership_established": False,
        "explicit_limits": [
            "Only explicitly selected committed package.json files are read; name uniqueness is scoped to them.",
            "Bare workspace:*, workspace:^ and workspace:~ declarations can form candidate links; aliases, relative paths and other workspace specifiers are not interpreted.",
            "Dependency fields are declaration roles, not actual imports or execution. Optional peer metadata, workspace membership, version matching, lockfiles, export conditions, package-manager overrides and runtime dependency are NOT ASSESSED.",
            "One shortest witness is returned, not all routes. A missing witness, omitted package or ambiguous name does not establish absence of a dependency.",
        ],
    }
