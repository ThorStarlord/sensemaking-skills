"""Dependency-free Git Skill-tree identity shared by packaging and runtime.

Build witnesses are local build records, not signatures, repository trust,
executable integrity or loaded-Skill evidence. No Git history is required to
recompute the recorded regular-file tree IDs at runtime.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

WITNESS_NAME = "skill_source_witness.json"
_ENTRY_SKILL = "using-sensemaking"


def _is_link_like(path: Path) -> bool:
    """True for a symlink or (Windows, Python 3.12+) a directory junction."""
    if path.is_symlink():
        return True
    is_junction = getattr(os.path, "isjunction", None)
    return bool(is_junction and is_junction(path))


def _regular_skill_files(directory: Path) -> list[Path] | None:
    """Enumerate a regular Skill tree without deliberately traversing links.

    Return None for linked roots/entries, special files, or unreadable
    directories. This is an observation, not a concurrent-filesystem lock.
    Empty directories are allowed and do not contribute to file digests.
    """
    try:
        if _is_link_like(directory) or not directory.is_dir():
            return None
        files: list[Path] = []
        pending = [directory]
        while pending:
            for child in pending.pop().iterdir():
                if _is_link_like(child):
                    return None
                if child.is_dir():
                    pending.append(child)
                elif child.is_file():
                    files.append(child)
                else:
                    return None
        return sorted(files)
    except OSError:
        return None


def _git_object_id(hash_name: str, kind: bytes, body: bytes) -> str:
    return hashlib.new(hash_name, kind + b" %d\0" % len(body) + body).hexdigest()


def _git_tree_id(
    directory: Path, hash_name: str, *, lf_only: bool,
    child_trees: dict[str, str] | None = None,
) -> str | None:
    """Compute the Git tree id ``directory`` would have if committed as is.

    Every file is taken as a regular non-executable file (mode 100644), which
    is how every committed Skill file is stored. With ``lf_only``, CRLF line
    endings in files without NUL bytes are converted to LF first, which undoes
    a Windows checkout's conversion. Returns ``None`` when the tree holds a
    symlink, junction or anything that is neither a file nor a directory, so
    such a copy never matches. Empty directories, which Git cannot hold, are
    skipped. If supplied, child_trees receives direct nonempty child
    directory IDs from this same traversal; callers may use them only
    after the complete returned tree has been verified.
    """
    if _is_link_like(directory) or not directory.is_dir():
        return None
    entries: list[tuple[bytes, bytes, str]] = []
    for child in directory.iterdir():
        if _is_link_like(child):
            return None
        name = child.name.encode("utf-8")
        if child.is_dir():
            subtree = _git_tree_id(child, hash_name, lf_only=lf_only)
            if subtree is None:
                return None
            if subtree != _git_object_id(hash_name, b"tree", b""):
                entries.append((b"40000", name, subtree))
                if child_trees is not None:
                    child_trees[child.name] = subtree
        elif child.is_file():
            data = child.read_bytes()
            if lf_only and b"\0" not in data:
                data = data.replace(b"\r\n", b"\n")
            entries.append((b"100644", name, _git_object_id(hash_name, b"blob", data)))
        else:
            return None
    # Git orders tree entries by name, comparing a directory as "name/".
    entries.sort(key=lambda entry: entry[1] + (b"/" if entry[0] == b"40000" else b""))
    body = b"".join(
        mode + b" " + name + b"\0" + bytes.fromhex(object_id)
        for mode, name, object_id in entries
    )
    return _git_object_id(hash_name, b"tree", body)


def _full_oid(value: object, algorithm: str) -> bool:
    length = {"sha1": 40, "sha256": 64}.get(algorithm)
    return (length is not None and isinstance(value, str)
            and re.fullmatch(r"[0-9a-f]{%d}" % length, value) is not None)


def _git_read(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false",
         "-C", str(root), *args],
        check=True, capture_output=True, text=True, encoding="utf-8",
        timeout=15,
    ).stdout.strip()


def build_skill_source_witness(root: Path, packaged: Path) -> dict | None:
    """Record a build's exact copied Skill-tree match against its Git source.

    For archive/sdist builds, Git-unavailable or differing trees, omit the
    witness. Check the copied bytes, not cleanliness of unrelated source.
    """
    try:
        if Path(_git_read(root, "rev-parse", "--show-toplevel")).resolve() != root.resolve():
            return None
        algorithm = _git_read(root, "rev-parse", "--show-object-format")
        commit = _git_read(root, "rev-parse", "--verify", "HEAD^{commit}")
        tree = _git_read(root, "rev-parse", "--verify", commit + ":skills")
        entry = _git_read(root, "rev-parse", "--verify", commit + ":skills/" + _ENTRY_SKILL)
        if not all(_full_oid(value, algorithm) for value in (commit, tree, entry)):
            return None
        if _is_link_like(packaged) or _is_link_like(packaged / _ENTRY_SKILL):
            return None
        if (_git_tree_id(packaged, algorithm, lf_only=False) != tree
                or _git_tree_id(packaged / _ENTRY_SKILL, algorithm, lf_only=False) != entry):
            return None
        return {
            "schema_version": 1, "source_commit": commit, "object_format": algorithm,
            "skill_tree": tree, "entry_skill_tree": entry,
        }
    except (OSError, ValueError, UnicodeError, RuntimeError, subprocess.SubprocessError):
        return None


def packaged_skill_source_comparison(
    packaged: Path, selected_entry: Path, expected_ref: str, *,
    companion_names: tuple[str, ...] = (),
) -> dict:
    """Compare available bytes to a build-recorded witness without loading Git.

    A different build ref is not a comparison to the requested commit's bytes.
    No record can establish actual harness loading or authenticate the package.
    """
    witness = packaged.parent / WITNESS_NAME
    unavailable = {"status": "NOT_AVAILABLE", "recorded_source_commit": None,
                   "package_tree_status": "NOT_ASSESSED", "selected_entry_tree_status": "NOT_ASSESSED"}
    try:
        if not witness.exists():
            return unavailable
        if _is_link_like(witness) or not witness.is_file() or witness.stat().st_size > 4096:
            return {**unavailable, "status": "INVALID_BUILD_RECORD"}
        record = json.loads(witness.read_text(encoding="utf-8"))
        if (not isinstance(record, dict)
                or set(record) != {"schema_version", "source_commit", "object_format", "skill_tree", "entry_skill_tree"}
                or type(record["schema_version"]) is not int or record["schema_version"] != 1
                or not isinstance(record["object_format"], str)
                or not all(_full_oid(record[key], record["object_format"])
                           for key in ("source_commit", "skill_tree", "entry_skill_tree"))):
            return {**unavailable, "status": "INVALID_BUILD_RECORD"}
        algorithm = record["object_format"]

        def compare(
            path: Path, expected: str, *, child_trees: dict[str, str] | None = None,
        ) -> str:
            try:
                if _is_link_like(path) or not path.is_dir():
                    return "NOT_ASSESSED"
                tree = _git_tree_id(path, algorithm, lf_only=False, child_trees=child_trees)
                if tree is None:
                    return "NOT_ASSESSED"
                return "MATCH" if tree == expected else "DIFFERS"
            except (OSError, ValueError, UnicodeError, RuntimeError):
                return "NOT_ASSESSED"

        children: dict[str, str] | None = {} if companion_names else None
        package_status = compare(packaged, record["skill_tree"], child_trees=children)
        entry_status = compare(selected_entry, record["entry_skill_tree"])
        status = "DIFFERENT_BUILD_REF" if record["source_commit"] != expected_ref else {
            "MATCH": "MATCHES_BUILD_RECORDED_TREE",
            "DIFFERS": "DIFFERS_FROM_BUILD_RECORDED_TREE",
            "NOT_ASSESSED": "BUILD_RECORDED_TREE_NOT_ASSESSED",
        }[entry_status]
        return {
            "status": status, "recorded_source_commit": record["source_commit"],
            "object_format": algorithm, "recorded_skill_tree": record["skill_tree"],
            "recorded_entry_skill_tree": record["entry_skill_tree"],
            "package_tree_status": package_status, "selected_entry_tree_status": entry_status,
            "evidence_basis": "BUILD_RECORDED_GIT_TREE_AND_RECOMPUTED_REGULAR_FILE_BYTES",
            "authentication_established": False, "loaded_skill_identity": "NOT_OBSERVED",
            **({"companion_tree_witnesses": {
                name: children[name] for name in companion_names if name in children
            }} if children is not None and package_status == "MATCH"
                and record["source_commit"] == expected_ref else {}),
        }
    except (OSError, ValueError, UnicodeError, RuntimeError):
        return {**unavailable, "status": "INVALID_BUILD_RECORD"}


def companion_build_source_comparison(
    selected: Path, name: str, expected_ref: str, package_comparison: dict,
) -> dict:
    """Compare a nominated tree against a member of one checked package root.

    The child ID is captured during the traversal that verified the complete
    build-recorded package tree, not inferred from entry currency or read
    independently from a potentially changed package. No authentication,
    filesystem snapshot, or loaded-byte identity is claimed.
    """
    basis = {
        "status": "PACKAGE_MEMBER_NOT_ESTABLISHED",
        "recorded_source_commit": package_comparison.get("recorded_source_commit"),
        "package_tree_status": package_comparison.get("package_tree_status", "NOT_ASSESSED"),
        "recorded_companion_tree": None,
        "selected_companion_tree_status": "NOT_ASSESSED",
        "authentication_established": False,
        "loaded_skill_identity": "NOT_OBSERVED",
    }
    if (basis["recorded_source_commit"] != expected_ref
            or basis["package_tree_status"] != "MATCH"):
        return basis
    expected_tree = package_comparison.get("companion_tree_witnesses", {}).get(name)
    algorithm = package_comparison.get("object_format")
    if not isinstance(algorithm, str) or not _full_oid(expected_tree, algorithm):
        return basis
    try:
        actual = _git_tree_id(selected, algorithm, lf_only=False)
    except (OSError, ValueError, UnicodeError, RuntimeError):
        actual = None
    comparison = "NOT_ASSESSED" if actual is None else (
        "MATCH" if actual == expected_tree else "DIFFERS"
    )
    return {
        **basis,
        "status": {
            "MATCH": "MATCHES_BUILD_RECORDED_PACKAGE_MEMBER",
            "DIFFERS": "DIFFERS_FROM_BUILD_RECORDED_PACKAGE_MEMBER",
            "NOT_ASSESSED": "PACKAGE_MEMBER_NOT_ESTABLISHED",
        }[comparison],
        "recorded_companion_tree": expected_tree,
        "selected_companion_tree_status": comparison,
        "evidence_basis": "MEMBER_OF_CHECKED_BUILD_RECORDED_PACKAGE_TREE",
    }
