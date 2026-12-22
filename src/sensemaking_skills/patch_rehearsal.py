"""Rehearse an explicit bounded source patch against committed product knowledge.

This composition applies bounded regular-file text modifications in a
disposable exact-commit checkout. Explicit source/knowledge co-design admits
new files and explicit proposed packs, without indexing or executing patched bytes.
Explicit single-pack or joint co-design reuses the same disposable index.
"""
from __future__ import annotations

import ast
import hashlib
import os
import re
import subprocess
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Callable

from .semantic_architecture.knowledge import ID_PATTERN
from .semantic_architecture.knowledge_architecture import is_repository_file_path
from .semantic_architecture.possibility_revisit import (
    _claims_at_commit, condition_coverage_status, parse_revisit_condition, structured_coverage_status,
)
from .semantic_architecture.prospective_knowledge import (
    build_candidate_claim_evidence, build_candidate_claim_relation_delta,
    build_candidate_claim_set_evidence, build_candidate_composition_witnesses,
    build_candidate_design_context, build_candidate_design_set_context, validate_design_claims,
)
from .semantic_architecture.source_access import (
    _local_evidence_path, _source, committed_file_entries,
    temporary_commit_checkout, verified_tracked_sources, require_unredirected_git_environment,
)
from .semantic_architecture.prospective_source import (
    build_changed_file_guard_consumer_context, build_changed_file_reference_context,
    build_overlay_call_contract_context, build_overlay_call_contract_set, build_overlay_guard_context,
    build_unchanged_call_reference_context, build_unchanged_file_guard_consumer_context,
)
from .semantic_architecture.prospective_stage import project_call_contract_stage
from .semantic_architecture.source_relationships import (
    build_changed_test_reference_set, _build_direct_reference_set_on_clean_checkout,
    build_source_relationship_set, build_candidate_source_routes, validate_candidate_route_pairs,
)
from .semantic_architecture.verification_plan import (
    build_prospective_verification_set, build_verification_plan,
)
from .semantic_architecture.stewardship_validation import (
    inspect_knowledge_proposal, inspect_knowledge_proposal_set,
)
from .semantic_architecture.worktree_context import (
    _configured_external_filters, changed_paths_since_indexed_ref,
    guarded_git_text,
)
from .semantic_architecture.source_access import (
    workspace_checkout_root as _checkout_root, resolve_workspace_commit as _resolve_commit,
    validate_workspace_ref as _validate_ref_text,
)
from .workspace_knowledge import (
    _cache_paths, _read_rehearsal_claim_records, _repository_label, run_workspace_query, run_workspace_review_context,
)

_MAX_PATCH_BYTES = 256 * 1024
_MAX_FILES = 8
_MAX_CLAIM_EVIDENCE_IDS = 8
_CLAIM_OVERLAY_FILE_LIMIT = 2_000_000
_CLAIM_OVERLAY_BUDGET = 16 * 1024 * 1024
_LIMITS = (
    "Only explicit UTF-8 text patches to existing tracked regular files (at most 8 files and 256 KiB) are supported.",
    "Additions, deletions, renames, copies, binary patches, mode changes, symlinks, Git control files and submodules are refused.",
    "Git application and Python syntax parsing are mechanical observations, not runtime behavior or semantic correctness.",
    "Definition comparison distinguishes AST and source-only changes, reports module-level AST/text differences, and does not infer runtime effects; duplicate names are NOT ASSESSED.",
    "Review uses committed BASE knowledge and observed patch-overlay path names only. Patched bytes are not indexed as product intent.",
    "The temporary worktree and derived cache are disposable, not a security sandbox. No target code or tests are executed.",
    "No change is applied to the active checkout and no decision, action or publication is authorized.",
)


@contextmanager
def _rehearsal_checkout(root: Path, sha: str, disposable: set[str]):
    """Own the BASE database for this rehearsal, leaving unrelated siblings intact."""
    with temporary_commit_checkout(root, sha, disposable_paths=disposable) as checkout:
        index = checkout.parent / "rehearsal-index"
        clone, database = _cache_paths(checkout, index, sha)
        try:
            yield checkout
        finally:
            # Leave any unexpected siblings for the outer context to report.
            try:
                database.unlink(missing_ok=True)
                clone.rmdir()
                index.rmdir()
            except OSError:
                pass


def _require_unredirected_git_environment() -> None:
    """Do not let inherited Git routing override the disposable checkout/index."""
    require_unredirected_git_environment("disposable patch operations")


def _apply_git(root: Path, patch: bytes, *args: str) -> bytes:
    """Run only the selected Git apply operation, without hooks or filters."""
    disabled = _configured_external_filters(root)
    overrides = [part for key in disabled for part in ("-c", f"{key}=")]
    try:
        result = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-c", f"core.hooksPath={os.devnull}",
             "-c", "apply.ignoreWhitespace=no", *overrides,
             "-C", str(root), "apply", "--whitespace=nowarn", *args, "-"],
            input=patch, capture_output=True, timeout=120, check=False,
            env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"},
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError(f"patch rehearsal Git application unavailable: {exc}") from exc
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip()[:500]
        raise ValueError(f"patch rehearsal refused: git apply failed: {detail}")
    return result.stdout


def _new_file_path(root: Path, path: str) -> None:
    """Admit only absent files in existing contained, non-linked directories."""
    candidate = root / path
    if candidate.exists() or candidate.is_symlink():
        raise ValueError("new candidate path already exists")
    if not candidate.resolve().is_relative_to(root):
        raise ValueError("new candidate path escapes checkout")
    parent = root
    for part in path.split("/")[:-1]:
        parent /= part
        if parent.is_symlink() or not parent.is_dir():
            raise ValueError("new candidate file requires an existing non-linked directory")


def _check_candidate_filters(root: Path, paths: list[str]) -> None:
    # The clean BASE guard covers tracked paths. New paths can match a
    # previously unused attribute pattern. Refuse any assigned filter before
    # application or the single-pack steward's worktree inspection.
    raw = guarded_git_text(root, "check-attr", "-z", "filter", "--", *paths)
    fields = raw.split("\0")
    if not fields or fields[-1] != "" or len(fields) != 3 * len(paths) + 1:
        raise ValueError("cannot establish candidate filter scope")
    rows = [tuple(fields[i:i + 3]) for i in range(0, len(fields) - 1, 3)]
    if ({row[0] for row in rows} != set(paths)
            or any(attribute != "filter" or value not in {"unspecified", "unset"}
                   for _, attribute, value in rows)):
        raise ValueError("candidate filter assignment or unavailable attribute inspection")


def _patch_paths(
    root: Path, patch: bytes, tracked: set[str], sha: str, *,
    knowledge_proposal: str | None = None, existing_pack: bool = False,
    knowledge_pack_set: tuple[str, ...] = (),
    allow_source_additions: bool = False,
) -> tuple[list[str], set[str]]:
    co_design = knowledge_proposal is not None or bool(knowledge_pack_set)
    structural = co_design or allow_source_additions
    summary = _apply_git(root, patch, "--summary").decode("utf-8").splitlines()
    if summary and (not structural or any(
        not line.lstrip().startswith("create mode 100644 ") for line in summary
    )):
        raise ValueError("patch rehearsal supports text modifications only, not structural changes")
    raw = _apply_git(root, patch, "--numstat", "-z")
    paths: list[str] = []
    added: set[str] = set()
    for entry in raw.split(b"\0"):
        if not entry:
            continue
        fields = entry.split(b"\t", 2)
        if len(fields) != 3 or not all(value.isdigit() for value in fields[:2]):
            raise ValueError("patch rehearsal refuses binary or ambiguous file changes")
        path = fields[2].decode("utf-8")
        if (not is_repository_file_path(path)
                or "\\" in path or ":" in path
                or any(ord(c) < 32 or ord(c) == 127 for c in path)
                or any(part.casefold() in {".git", ".gitattributes", ".gitmodules"}
                       for part in path.split("/"))):
            raise ValueError("patch rehearsal requires contained existing tracked non-control files")
        if path in tracked:
            _source(root, tracked, path)
        elif structural:
            _new_file_path(root, path)
            added.add(path)
        else:
            raise ValueError("patch rehearsal requires contained existing tracked non-control files")
        paths.append(path)
    if not 1 <= len(paths) <= _MAX_FILES or len(set(paths)) != len(paths):
        raise ValueError("patch rehearsal requires 1..8 distinct changed files")
    if len(summary) != len(added):
        raise ValueError("patch rehearsal could not reconcile new-file scope")
    if co_design:
        pack_paths = {path for path in paths
                      if path.casefold().startswith(".sensemaking/knowledge/")}
        if knowledge_pack_set:
            if pack_paths != set(knowledge_pack_set):
                raise ValueError("joint co-design requires exactly the explicit changed knowledge pack set")
        elif existing_pack:
            if pack_paths != {knowledge_proposal} or knowledge_proposal in added:
                raise ValueError("co-design update requires exactly one existing explicit knowledge pack")
        elif pack_paths != {knowledge_proposal} or knowledge_proposal not in added:
            raise ValueError("co-design requires exactly one new explicit knowledge pack")
    if allow_source_additions and any(
        path.casefold().startswith(".sensemaking/knowledge/") for path in paths
    ):
        raise ValueError("source-addition rehearsal excludes knowledge pack changes; use explicit co-design")
    if structural:
        _check_candidate_filters(root, paths)
    existing = [path for path in paths if path not in added]
    tree = (guarded_git_text(root, "--literal-pathspecs", "ls-tree", "-r", "-z",
                             sha, "--", *existing) if existing else "")
    regular = set()
    for entry in tree.split("\0"):
        if not entry:
            continue
        header, separator, path = entry.partition("\t")
        if not separator or header.split(" ", 1)[0] not in {"100644", "100755"}:
            raise ValueError("patch rehearsal refuses non-regular Git tree entries")
        regular.add(path)
    if regular != set(existing):
        raise ValueError("patch rehearsal could not establish the complete regular-file scope")
    return sorted(paths), added


def _verify_staged_scope(root: Path, sha: str, paths: list[str], added: set[str]) -> None:
    """Confirm the actual disposable-index delta contains only allowed modes."""
    raw = guarded_git_text(
        root, "diff", "--cached", "--raw", "--no-abbrev", "--no-renames",
        "--no-ext-diff", "--no-textconv", "-z", sha, "--",
    )
    fields = raw.split("\0")
    if fields[-1] != "" or (len(fields) - 1) % 2:
        raise ValueError("cannot establish actual staged patch scope")
    seen = set()
    for i in range(0, len(fields) - 1, 2):
        metadata, path = fields[i:i + 2]
        parts = metadata.removeprefix(":").split()
        if len(parts) != 5 or path in seen:
            raise ValueError("ambiguous staged patch scope")
        old_mode, new_mode, _, _, status = parts
        if path in added:
            valid = (old_mode, new_mode, status) == ("000000", "100644", "A")
        else:
            valid = old_mode == new_mode and old_mode in {"100644", "100755"} and status == "M"
        if not valid:
            raise ValueError("unsupported staged patch change or file mode")
        seen.add(path)
    if seen != set(paths):
        raise ValueError("actual staged patch paths differ from declared scope")


def _read_patch(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError("patch input must be a regular file")
    with path.open("rb") as stream:
        patch = stream.read(_MAX_PATCH_BYTES + 1)
    if not patch or len(patch) > _MAX_PATCH_BYTES or b"\0" in patch:
        raise ValueError("patch input must be nonempty UTF-8 text of at most 256 KiB")
    patch.decode("utf-8")
    return patch


_DEFINITION_TYPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)


def _definition_source(raw: bytes, tree: ast.Module) -> tuple[dict[str, dict[str, Any]], list[Any]]:
    """Inventory top-level definitions by unique name and preserve residual source."""
    lines = raw.splitlines(keepends=True)
    definitions: dict[str, dict[str, Any]] = {}
    residual: list[Any] = []
    cursor = 0
    for node in tree.body:
        if not isinstance(node, _DEFINITION_TYPES):
            continue
        if node.name in definitions:
            raise ValueError("duplicate top-level definition name")
        start = min([node.lineno, *(d.lineno for d in node.decorator_list)]) - 1
        end = node.end_lineno
        if end is None or not cursor <= start < end <= len(lines):
            raise ValueError("definition source span unavailable")
        residual.extend([b"".join(lines[cursor:start]), ("definition", node.name)])
        cursor = end
        definitions[node.name] = {
            "kind": type(node).__name__, "line": start + 1, "end_line": end,
            "source_sha256": hashlib.sha256(b"".join(lines[start:end])).hexdigest(),
            "ast_sha256": hashlib.sha256(ast.dump(node, include_attributes=False).encode("utf-8")).hexdigest(),
        }
    residual.append(b"".join(lines[cursor:]))
    return definitions, residual


def _module_structure(tree: ast.Module) -> list[tuple[str, str]]:
    """Compare non-definition AST plus definition order, not runtime semantics."""
    return [
        ("definition", node.name) if isinstance(node, _DEFINITION_TYPES)
        else ("statement", ast.dump(node, include_attributes=False))
        for node in tree.body
    ]


def _definition_changes(before: bytes, after: bytes, limit: int) -> dict[str, Any]:
    """Compare unique top-level definitions in the actual disposable overlay."""
    try:
        left_tree, right_tree = ast.parse(before), ast.parse(after)
        left, left_residual = _definition_source(before, left_tree)
        right, right_residual = _definition_source(after, right_tree)
        module_ast_changed = _module_structure(left_tree) != _module_structure(right_tree)
    except (SyntaxError, ValueError, RecursionError) as exc:
        return {"status": "NOT_ASSESSED", "reason": str(exc)[:240],
                "changes": [], "change_total": None, "truncated": False}
    rows = []
    for name in sorted(left.keys() | right.keys()):
        old, new = left.get(name), right.get(name)
        if old is None:
            change = "ADDED"
        elif new is None:
            change = "REMOVED"
        elif old["ast_sha256"] != new["ast_sha256"]:
            change = "AST_CHANGED"
        elif old["source_sha256"] != new["source_sha256"]:
            change = "SOURCE_ONLY_CHANGED"
        else:
            continue
        rows.append({"name": name, "change": change, "before": old, "after": new})
    return {
        "status": "COMPARED_TOP_LEVEL_DEFINITIONS",
        "comparison_basis": "TOP_LEVEL_AST_AND_EXACT_SOURCE",
        "changes": rows[:limit], "change_total": len(rows),
        "truncated": len(rows) > limit,
        "module_context_source_changed": left_residual != right_residual,
        "module_context_ast_changed": module_ast_changed,
        "runtime_behavior_assessed": False,
    }


def _possibility_rehearsal_context(
    checkout: Path, sha: str, label: str, possibility: str,
    files: list[dict[str, Any]], limit: int, review_index_path: str,
) -> dict[str, Any]:
    """Join a selected BASE opportunity's authored context to actual patch paths."""
    query = run_workspace_query(
        repo=checkout, ref=sha, operation="possibility-ecology",
        subject=possibility, repository=label, limit=limit,
        index_dir=checkout.parent / "rehearsal-index",
    )
    ecology = query["possibility_ecology"]
    index = query["workspace_index"]
    if (query["target_ref"] != sha or query["repository"] != label
            or index["indexed_ref"] != sha or index["index_path"] != review_index_path):
        raise ValueError("possibility context did not preserve the exact BASE review index")
    if ecology["focus_kind"] != "opportunity" or ecology["focus"]["claim_id"] != possibility:
        raise ValueError("--possibility requires an existing opportunity claim at BASE")

    # Compare names only. Citations and explicit component ownership have
    # different meanings and neither establishes a necessary implementation.
    path_matches: dict[str, list[dict[str, Any]]] = {item["path"]: [] for item in files}

    def record_match(
        basis: str, record_id: str, refs: list[str], *, literal: bool = False,
    ) -> None:
        for path, matches in path_matches.items():
            matching = sorted({
                ref for ref in refs if isinstance(ref, str)
                and (ref == path if literal else _local_evidence_path(ref) == path)
            })
            if matching:
                matches.append({"basis": basis, "record_id": record_id,
                                "references": matching})

    def claim_matches(record: dict, prefix: str, basis: str, claim_id: str) -> None:
        record_match(basis + "_EVIDENCE", claim_id, record[prefix + "evidence_refs"])
        authority = record.get(prefix + "authority_ref")
        if isinstance(authority, str):
            record_match(basis + "_AUTHORITY", claim_id, [authority],
                         literal=not authority.startswith("file:"))

    focus = ecology["focus"]
    claim_matches(focus, "", "POSSIBILITY", possibility)
    for route in ecology["required_capability_routes"]:
        capability = route["capability_claim_id"]
        claim_matches(route, "capability_", "REQUIRED_CAPABILITY", capability)
        record_match("REQUIRES_RELATION_EVIDENCE", route["requires_capability_relation_id"],
                     route["requires_capability_relation_evidence_refs"])
        for component in route["implementation_components"]:
            cid = component["component_claim_id"]
            claim_matches(component, "component_", "IMPLEMENTATION_COMPONENT", cid)
            record_match("COMPONENT_OWNED_PATH", cid, component["component_owned_paths"],
                         literal=True)
            record_match("IMPLEMENTED_BY_RELATION_EVIDENCE",
                         component["implemented_by_relation_id"],
                         component["implemented_by_relation_evidence_refs"])

    # The focus revisit condition names files and symbols by the same parser the
    # revisit comparison uses. Reporting it beside the evidence matches makes
    # disagreement between the two channels visible without changing either verdict.
    revisit_condition = focus.get("revisit_when")
    revisit_named = {
        item["value"] if item["kind"] == "file" else item["value"].partition("#")[0]
        for item in (parse_revisit_condition(revisit_condition)["refs"]
                     if isinstance(revisit_condition, str) else [])
        if item["kind"] in ("file", "symbol")
    }
    path_context = []
    base_entries = committed_file_entries(checkout, sha, tuple(item["path"] for item in files))
    for item in files:
        path = item["path"]
        status = base_entries[path]["status"]
        expected = "ABSENT_FROM_TREE" if item["before_sha256"] is None else "REGULAR_FILE"
        if status != expected:
            raise ValueError("possibility context BASE tree status disagrees with verified patch scope")
        # The same component may occur along several declared requirement routes.
        # Keep unique record/basis/reference matches; the full routes remain above.
        matches = []
        for match in path_matches[path]:
            if match not in matches:
                matches.append(match)
        path_context.append({
            "path": path, "base_tree_status": status,
            "status": "AUTHORED_MATCH" if matches else "NOT_ASSESSED",
            "matches": matches,
            "named_by_revisit": path in revisit_named,
        })
    return {
        "base_ref": sha, "possibility_id": possibility,
        "possibility_ecology": ecology, "patch_path_context": path_context,
        "review_index_reused": index["index_state"] == "reused", "index_state": index["index_state"],
        "truncated": bool(query["truncated"] or ecology["truncated"]),
        "coverage_complete": False, "implementation_verified": False,
        "action_authorized": False,
        "explicit_limits": [
            "Only the selected BASE opportunity and returned direct prerequisite routes are joined to actual patch paths.",
            "Matches are exact local citation/authority names or explicitly declared component owned paths, not inferred dependencies or necessary changes.",
            "Citations are not ownership. Missing links or matches are NOT_ASSESSED, not irrelevance, readiness or evidence of no dependency.",
            "BASE tree status describes the committed path, not candidate existence or behavior. Candidate bytes and proposed records are not indexed as BASE knowledge.",
            "No feasibility, adequacy, implementation, selection or authorization is established.",
        ],
    }


def _possibility_revisit_context(
    possibility_context: dict[str, Any],
    files: list[dict[str, Any]],
    before: dict[str, bytes | None],
    candidate_sources: dict[str, bytes],
    inventories: dict[str, tuple[dict, dict] | None] | None = None,
) -> dict[str, Any]:
    """Compare explicit BASE revisit references against verified patch operands."""
    focus = possibility_context["possibility_ecology"]["focus"]
    condition = focus.get("revisit_when")
    parsed = parse_revisit_condition(condition) if isinstance(condition, str) else {
        "refs": [], "unparsed_refs": [], "unstructured_text": None, "truncated": False,
    }
    changed = {item["path"]: item for item in files}
    if inventories is None:
        inventories = {}
    rows = []
    for item in parsed["refs"]:
        kind, value = item["kind"], item["value"]
        row: dict[str, Any] = {
            **item, "status": "NOT_ASSESSED", "reason": None, "source_pair": None,
            "definition_pair": None,
        }
        if kind == "claim":
            row["reason"] = "CANDIDATE_CLAIM_COMPARISON_NOT_PERFORMED"
        else:
            path, _, name = value.partition("#") if kind == "symbol" else (value, "", "")
            if not is_repository_file_path(path):
                row["reason"] = "UNSUPPORTED_REPOSITORY_PATH"
            elif path not in changed:
                row.update(status="NO_MATCH", reason="PATH_NOT_IN_VERIFIED_PATCH")
            else:
                file_row = changed[path]
                row["source_pair"] = {
                    "path": path, "before_sha256": file_row["before_sha256"],
                    "after_sha256": file_row["after_sha256"],
                }
                if kind == "file":
                    row.update(status="FIRED", reason="VERIFIED_PATCH_PATH_CHANGED")
                elif kind == "symbol":
                    old, new = before[path], candidate_sources.get(path)
                    if old is None or new is None:
                        row["reason"] = "DEFINITION_OPERAND_UNAVAILABLE"
                    else:
                        if path not in inventories:
                            if (hashlib.sha256(old).hexdigest() != file_row["before_sha256"]
                                    or hashlib.sha256(new).hexdigest() != file_row["after_sha256"]):
                                raise ValueError("possibility revisit source operands differ from verified patch")
                            try:
                                left, _ = _definition_source(old, ast.parse(old))
                                right, _ = _definition_source(new, ast.parse(new))
                                inventories[path] = (left, right)
                            except (SyntaxError, ValueError, RecursionError):
                                inventories[path] = None
                        pair = inventories[path]
                        if pair is None or name not in pair[0] or name not in pair[1]:
                            row["reason"] = "UNIQUE_TOP_LEVEL_DEFINITION_NOT_VISIBLE_BOTH"
                        else:
                            left, right = pair[0][name], pair[1][name]
                            row["definition_pair"] = {"before": left, "after": right}
                            if left["ast_sha256"] != right["ast_sha256"]:
                                row.update(status="FIRED", reason="VERIFIED_PATCH_DEFINITION_AST_CHANGED")
                            elif left["source_sha256"] != right["source_sha256"]:
                                row.update(status="FIRED", reason="VERIFIED_PATCH_DEFINITION_SOURCE_CHANGED")
                            else:
                                row.update(status="NO_MATCH", reason="VERIFIED_PATCH_DEFINITION_UNCHANGED")
                else:
                    row["reason"] = "UNSUPPORTED_REFERENCE"
        rows.append(row)
    fired = sum(row["status"] == "FIRED" for row in rows)
    unassessed = sum(row["status"] == "NOT_ASSESSED" for row in rows)
    partial = bool(unassessed or not rows or parsed["unparsed_refs"])
    return {
        "scope": "EXPLICIT_BASE_POSSIBILITY_REFERENCES_AGAINST_VERIFIED_PATCH",
        "possibility_id": focus["claim_id"],
        "condition_source_ref": focus["source_ref"],
        "revisit_when": condition,
        "structured_refs": rows,
        "unparsed_refs": parsed["unparsed_refs"],
        "unstructured_text": parsed["unstructured_text"],
        "assessment": "FIRED" if fired else "NOT_ASSESSED" if partial else "NO_MATCH",
        "coverage_status": structured_coverage_status(structured_incomplete=partial),
        "condition_coverage": condition_coverage_status(
            structured_incomplete=partial, uninterpreted_text=parsed["unstructured_text"] is not None,
        ),
        "semantic_satisfaction": "NOT_ASSESSED",
        "truncated": parsed["truncated"],
        "candidate_bytes_indexed": False,
        "semantic_truth_established": False,
        "reconsideration_established": False,
        "action_authorized": False,
        "limits": [
            "The original indexed BASE condition is compared to verified patch operands only. Surrounding prose is not interpreted; candidate claim comparison is NOT ASSESSED.",
            "coverage_status is structured-reference coverage and is not changed by prose. condition_coverage reports whether uninterpreted text remains. Neither is semantic satisfaction, which is NOT ASSESSED.",
            "File references compare actual changed paths. Symbol references compare unique visible top-level definitions on both sides using exact source and AST digests, independently of the ordinary definition display limit (at most eight parsed references).",
            "A path outside the verified patch has no matching patch path; this is not a path-existence, dependency or semantic check. Missing, duplicate, unsupported or unparseable definitions are NOT ASSESSED.",
            "Definition changes do not establish changed runtime behavior, and unchanged definitions do not assess their dependencies. FIRED is a prompt for agent reconsideration, not a semantic or authority verdict.",
            "Evidence-linked paths report named_by_revisit in patch_path_context; a path with an evidence match and named_by_revisit false is outside this assessment, and that flag does not change assessment or coverage_status.",
        ],
    }


_SWEEP_UNPARSED_SHOWN = 8


def _revisit_sweep_context(
    root: Path, sha: str, files: list[dict[str, Any]],
    before: dict[str, bytes | None], candidate_sources: dict[str, bytes], limit: int,
) -> dict[str, Any]:
    """Apply the focus revisit comparison to every BASE opportunity with a revisit condition.

    Each opportunity is judged by the same function as a nominated possibility,
    so the sweep judges a claim exactly as the focused comparison does. The
    candidate is never committed or indexed as BASE knowledge.
    """
    claims = _claims_at_commit(root, sha)
    counts = {"FIRED": 0, "NOT_ASSESSED": 0, "NO_MATCH": 0}
    without_condition = 0
    with_unstructured_text = 0
    with_structured_boundary = 0
    with_partial_coverage = 0
    shared_inventories: dict[str, tuple[dict, dict] | None] = {}
    fired: list[dict[str, Any]] = []
    boundaries: list[dict[str, Any]] = []
    for claim_id in sorted(claims):
        claim = claims[claim_id]
        if claim.get("kind") != "opportunity":
            continue
        condition = (claim.get("attributes") or {}).get("revisit_when")
        if not isinstance(condition, str) or not condition.strip():
            without_condition += 1
            continue
        focus = {"claim_id": claim_id, "revisit_when": condition,
                 "source_ref": claim.get("source_ref")}
        result = _possibility_revisit_context(
            {"possibility_ecology": {"focus": focus}}, files, before, candidate_sources,
            inventories=shared_inventories,
        )
        counts[result["assessment"]] += 1
        # Individual coverage is the focused rule: structured references only. Prose does not
        # make a complete structured scope PARTIAL; whether prose remains is disclosed separately
        # in condition_coverage, so the two questions are never merged into one label.
        individual_coverage = result["coverage_status"]
        individual_condition = result["condition_coverage"]
        if individual_coverage == "PARTIAL":
            with_partial_coverage += 1
        if result["unstructured_text"]:
            with_unstructured_text += 1
        # A structured boundary is an opportunity with no explicit reference, an unassessed
        # reference or an unparsed token. It is recorded even when the opportunity fired: a
        # FIRED entry keeps its own boundary. An opportunity whose references were all
        # assessed but whose prose remains is not listed; with_unstructured_text carries it.
        structured_refs = result["structured_refs"]
        unassessed_refs = [row for row in structured_refs if row["status"] == "NOT_ASSESSED"]
        if not structured_refs or unassessed_refs or result["unparsed_refs"]:
            with_structured_boundary += 1
            boundaries.append({
                "claim_id": claim_id,
                "assessment": result["assessment"],
                "coverage_status": individual_coverage,
                "condition_coverage": individual_condition,
                "no_structured_reference": not structured_refs,
                "not_assessed_refs": [
                    {"kind": row["kind"], "value": row["value"], "reason": row["reason"]}
                    for row in unassessed_refs
                ],
                "unparsed_refs": list(result["unparsed_refs"][:_SWEEP_UNPARSED_SHOWN]),
                "unparsed_refs_total": len(result["unparsed_refs"]),
            })
        if result["assessment"] == "FIRED":
            fired.append({
                "claim_id": claim_id,
                "coverage_status": individual_coverage,
                "condition_coverage": individual_condition,
                "fired_refs": [
                    {"kind": row["kind"], "value": row["value"], "reason": row["reason"]}
                    for row in result["structured_refs"] if row["status"] == "FIRED"
                ],
            })
    shown = fired[:limit]
    boundaries_shown = boundaries[:limit]
    # The aggregate is PARTIAL when any single opportunity is partial, including one that
    # fired, and when any condition is unconditioned. This is the same individual rule as above,
    # so the aggregate cannot read COMPLETE beside a partial opportunity.
    partial = bool(with_partial_coverage or without_condition)
    return {
        "scope": "ALL_BASE_OPPORTUNITIES_WITH_REVISIT_CONDITIONS_AGAINST_VERIFIED_PATCH",
        "opportunities_with_revisit_when": sum(counts.values()),
        "without_revisit_when": without_condition,
        "with_unstructured_text": with_unstructured_text,
        "with_structured_boundary": with_structured_boundary,
        "counts": counts,
        "coverage_status": structured_coverage_status(structured_incomplete=partial),
        "condition_coverage": condition_coverage_status(
            structured_incomplete=partial, uninterpreted_text=with_unstructured_text > 0,
        ),
        "semantic_satisfaction": "NOT_ASSESSED",
        "fired": shown,
        "truncated": len(fired) > len(shown),
        "structured_boundaries": boundaries_shown,
        "structured_boundaries_truncated": len(boundaries) > len(boundaries_shown),
        "candidate_bytes_indexed": False,
        "semantic_truth_established": False,
        "reconsideration_established": False,
        "action_authorized": False,
        "limits": [
            "Each BASE opportunity's explicit file and symbol references are compared with the verified patch's changed paths and unique visible top-level definitions; claim references and unparsed text are NOT ASSESSED.",
            "NO_MATCH and NOT_ASSESSED counts are not evidence of irrelevance: unstructured conditions and unavailable operands are not assessed.",
            "FIRED is a prompt for agent reconsideration against the verified candidate patch. It is not a semantic consequence, transitive dependency or decision verdict.",
            "A file reference fires on any byte change to its path, including comments and formatting. Claim references are NOT ASSESSED here; the committed review judges some claim references this sweep cannot.",
            "Conditions with unstructured prose are judged only by their explicit references; prose is never interpreted, so condition_coverage is UNINTERPRETED_TEXT_REMAINS while coverage_status can still be COMPLETE_FOR_STRUCTURED_REFS.",
            "coverage_status is structured-reference coverage: PARTIAL when any opportunity, including one that fired, has no explicit reference, an unassessed reference or an unparsed token, or when any condition is unconditioned. condition_coverage is the whole-condition disclosure. Semantic satisfaction of any condition is NOT ASSESSED. structured_boundaries lists those opportunities with their own reasons; a FIRED entry's coverage_status and condition_coverage are its individual values.",
            "The sweep reads BASE claims only. Candidate bytes are not indexed as BASE knowledge, and no opportunity is changed or authorized.",
        ],
    }


def _claim_overlay_reader(
    checkout: Path, tracked: set[str],
) -> tuple[Callable[[str], bytes | None], dict[str, int]]:
    """Read contained overlay bytes once per path for one exact rehearsal."""
    remaining = _CLAIM_OVERLAY_BUDGET
    cache: dict[str, bytes | None] = {}
    stats = {"uncached_path_requests": 0, "cached_path_requests": 0,
             "byte_budget_remaining": remaining}

    def read_overlay(path: str) -> bytes | None:
        nonlocal remaining
        if path in cache:
            stats["cached_path_requests"] += 1
            return cache[path]
        stats["uncached_path_requests"] += 1
        bound = min(_CLAIM_OVERLAY_FILE_LIMIT, remaining)
        raw = None
        if bound:
            try:
                source = _source(checkout, tracked, path)
                with source.open("rb") as stream:
                    # Do not read beyond the shared byte budget, even when a
                    # source exceeds the per-file/remaining allowance.
                    size = os.fstat(stream.fileno()).st_size
                    if size <= bound:
                        data = stream.read(bound)
                        remaining -= len(data)
                        if len(data) == size:
                            raw = data
            except (ValueError, OSError):
                pass
        stats["byte_budget_remaining"] = remaining
        cache[path] = raw
        return raw

    return read_overlay, stats


def _claim_evidence_rehearsal_context(
    checkout: Path, tracked: set[str], sha: str, label: str, claim_id: str,
    files: list[dict[str, Any]], limit: int, review_index_path: str,
    *, shared_reader: Callable[[str], bytes | None] | None = None,
    base_records: dict[str, dict | None] | None = None,
) -> dict[str, Any]:
    """Retrieve the exact BASE record and reuse verified overlay evidence."""
    record = None
    if base_records is not None:
        record = base_records[claim_id]
    else:
        try:
            query = run_workspace_query(
                repo=checkout, ref=sha, operation="explain", subject=claim_id,
                repository=label, limit=limit, index_dir=checkout.parent / "rehearsal-index",
            )
        except ValueError as exc:
            if str(exc) != "claim id not found in selected revision; NOT ASSESSED":
                raise
        else:
            index = query["workspace_index"]
            if (query["target_ref"] != sha or query["repository"] != label
                    or index["indexed_ref"] != sha or index["index_path"] != review_index_path):
                raise ValueError("claim evidence context did not preserve the exact BASE review index")
            record = next((row for row in query["claims"] if row["id"] == claim_id), None)
            if record is None:
                raise ValueError("exact claim evidence query omitted its requested subject")

    remaining = 16 * 1024 * 1024
    def read_overlay(path: str) -> bytes | None:
        nonlocal remaining
        bound = min(2_000_000, remaining)
        if not bound:
            return None
        try:
            source = _source(checkout, tracked, path)
            with source.open("rb") as stream:
                raw = stream.read(bound + 1)
        except (ValueError, OSError):
            return None
        remaining = max(0, remaining - len(raw))
        return raw if len(raw) <= bound else None

    return build_candidate_claim_evidence(
        claim_id, record, {item["path"]: item for item in files},
        shared_reader if shared_reader is not None else read_overlay, limit=limit,
    )



def _staged_text_patch(checkout: Path, sha: str, paths: list[str]) -> bytes:
    """Produce bounded exact text diff from explicitly selected staged paths."""
    raw = guarded_git_text(
        checkout, "--literal-pathspecs", "diff", "--cached",
        "--no-ext-diff", "--no-textconv", "--no-renames", "--no-color",
        "--no-relative", "--full-index", "--src-prefix=a/", "--dst-prefix=b/",
        sha, "--", *paths, errors="strict",
    ).encode("utf-8")
    if not raw or len(raw) > _MAX_PATCH_BYTES or b"\x00" in raw:
        raise ValueError("selected staged patch exceeds the existing text patch bound")
    return raw


def _rehearse_knowledge_partition(
    root: Path, full_checkout: Path, sha: str, paths: list[str],
    packs: tuple[str, ...], files: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Materialize a literal file partition of a verified staged patch at BASE."""
    result: dict[str, Any] = {
        "selected_paths": paths, "selected_packs": list(packs),
        "status": "NOT_ASSESSED", "reason": None,
        "source_versions_verified": False, "validation": None,
        "partition_patch_sha256": None, "files": [],
    }
    # The original staged overlay is the sole candidate operand. Do not
    # reconstruct patches by parsing the user diff or invent intermediate bytes.
    try:
        raw = _staged_text_patch(full_checkout, sha, paths)
        result["partition_patch_sha256"] = hashlib.sha256(raw).hexdigest()
        with _rehearsal_checkout(root, sha, set(paths)) as checkout:
            checkout, tracked = verified_tracked_sources(checkout, sha)
            selected, added = _patch_paths(
                checkout, raw, tracked, sha,
                knowledge_proposal=packs[0] if len(packs) == 1 else None,
                existing_pack=len(packs) == 1 and files[packs[0]]["before_sha256"] is not None,
                knowledge_pack_set=packs if len(packs) > 1 else (),
            )
            if selected != paths or added != {path for path in paths if files[path]["before_sha256"] is None}:
                raise ValueError("partition does not preserve selected path scope")
            for path in paths:
                if path not in added and hashlib.sha256(_source(checkout, tracked, path).read_bytes()).hexdigest() != files[path]["before_sha256"]:
                    raise ValueError("partition BASE bytes do not match full rehearsal")
            _apply_git(checkout, raw, "--index", "--check")
            _apply_git(checkout, raw, "--index")
            changes = changed_paths_since_indexed_ref(checkout, sha)
            if (changes["paths"] != frozenset(paths)
                    or changes["staged"] != frozenset(paths)
                    or changes["unstaged"] or changes["untracked"]):
                raise ValueError("partition overlay differs from selected staged scope")
            _verify_staged_scope(checkout, sha, paths, added)
            tracked = set(filter(None, guarded_git_text(checkout, "ls-files", "-z").split("\0")))
            for path in paths:
                if hashlib.sha256(_source(checkout, tracked, path).read_bytes()).hexdigest() != files[path]["after_sha256"]:
                    raise ValueError("partition candidate bytes do not match full rehearsal")
            result["source_versions_verified"] = True
            result["files"] = [files[path] for path in paths]
            result["status"] = "NOT_VALIDATED"
            try:
                validation = (
                    inspect_knowledge_proposal(checkout, Path(packs[0]))
                    if len(packs) == 1 else
                    inspect_knowledge_proposal_set(checkout, tuple(Path(name) for name in packs))
                )
            except (ValueError, OSError, UnicodeError, RuntimeError, TypeError, KeyError, subprocess.TimeoutExpired) as exc:
                result["reason"] = str(exc)[:500]
            else:
                if (not validation["valid"] or validation["head_sha"] != sha
                        or validation["dirty_other_packs_ignored"] or validation["staged_other_packs_ignored"]
                        or validation["other_packs_source"] != "committed_HEAD_only"
                        or validation["action_authorized"]):
                    raise ValueError("partition preflight scope differs from verified operand")
                if len(packs) == 1:
                    checked = {packs[0]: validation["proposal_sha256"]}
                else:
                    checked = {row["proposal"]: row["proposal_sha256"]
                               for row in validation["proposals"]}
                if checked != {name: files[name]["after_sha256"] for name in packs}:
                    raise ValueError("partition preflight checked different proposal bytes")
                result["status"] = "MECHANICALLY_VALID"
                result["validation"] = validation
            if (changed_paths_since_indexed_ref(checkout, sha) != changes
                    or any(hashlib.sha256(_source(checkout, tracked, path).read_bytes()).hexdigest()
                           != files[path]["after_sha256"] for path in paths)):
                raise ValueError("partition changed during preflight")
    except (ValueError, OSError, UnicodeError, RuntimeError, subprocess.TimeoutExpired) as exc:
        result.update({
            "status": "NOT_ASSESSED", "reason": str(exc)[:500],
            "source_versions_verified": False, "validation": None, "files": [],
        })
    return result

def rehearse_patch(
    *, repo: str | Path, ref: str, patch_file: str | Path, limit: int = 25,
    knowledge_proposal: str | None = None, possibility: str | None = None,
    knowledge_update: str | None = None,
    source_path: str | None = None, source_symbol: str | None = None,
    include_unchanged_consumers: bool = False,
    include_call_contract: bool = False,
    call_contract_focuses: tuple[str, ...] = (),
    call_contract_stage_paths: tuple[str, ...] = (),
    plan_call_migration: bool = False,
    include_unchanged_contract_consumers: bool = False,
    include_verification_plan: bool = False,
    allow_source_additions: bool = False,
    claim_evidence: str | None = None,
    claim_evidence_set: tuple[str, ...] = (),
    include_claim_relation_delta: bool = False,
    knowledge_pack_set: tuple[str, ...] = (),
    knowledge_composition_paths: tuple[str, ...] = (),
    decision_focus: str | None = None,
    include_possibility_revisit: bool = False,
    include_revisit_sweep: bool = False,
    source_route_pairs: tuple[tuple[str, str], ...] = (),
    scene_focuses: tuple[str, ...] = (), scene_resource: str | None = None,
    scene_node_properties: tuple[str, ...] = (), scene_project_root: str = ".",
    design_claims: tuple[str, ...] = (),
) -> dict[str, Any]:
    """Apply a bounded candidate patch and compose existing BASE review evidence."""
    _require_unredirected_git_environment()
    if not 1 <= limit <= 100:
        raise ValueError("patch rehearsal requires limit 1..100")
    if scene_focuses or scene_resource is not None or scene_node_properties or scene_project_root != ".":
        from .semantic_architecture.godot_scene import validate_scene_rehearsal
        validate_scene_rehearsal(scene_focuses, scene_resource, scene_node_properties, scene_project_root)
    if source_route_pairs:
        validate_candidate_route_pairs(source_route_pairs)
    if decision_focus is not None and not ID_PATTERN.fullmatch(decision_focus):
        raise ValueError("--decision-focus requires an exact decision claim identifier")
    if include_possibility_revisit and possibility is None:
        raise ValueError("--include-possibility-revisit requires --possibility")
    if (source_path is None) != (source_symbol is None):
        raise ValueError("--source-path and --source-symbol must be supplied together")
    if include_unchanged_consumers and source_path is None:
        raise ValueError("--include-unchanged-consumers requires --source-path and --source-symbol")
    if include_call_contract and source_path is None:
        raise ValueError("--include-call-contract requires --source-path and --source-symbol")
    if plan_call_migration:
        if not call_contract_focuses or include_verification_plan:
            raise ValueError("--plan-call-migration needs --call-contract-focus and a separate verification plan")
        include_unchanged_contract_consumers = True
    contract_focuses: list[tuple[str, str]] = []
    if call_contract_focuses:
        if source_path is not None or include_call_contract or include_unchanged_consumers:
            raise ValueError("--call-contract-focus is separate from single-focus source and consumer options")
        if not (1 if plan_call_migration else 2) <= len(call_contract_focuses) <= 8 or len(set(call_contract_focuses)) != len(call_contract_focuses):
            raise ValueError("--call-contract-focus requires 2..8 distinct path#symbol nominations")
        for nomination in call_contract_focuses:
            path, separator, symbol = nomination.partition("#")
            if not separator or not is_repository_file_path(path) or not path.endswith(".py") or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", symbol):
                raise ValueError("--call-contract-focus requires a repository-relative .py path#symbol")
            contract_focuses.append((path, symbol))
    if include_unchanged_contract_consumers and not contract_focuses:
        raise ValueError("--include-unchanged-contract-consumers requires --call-contract-focus nominations")
    if include_verification_plan and source_path is None and not contract_focuses:
        raise ValueError("--include-verification-plan requires a focal source symbol or contract focuses")
    if call_contract_stage_paths:
        if not contract_focuses:
            raise ValueError("--call-contract-stage-path requires --call-contract-focus nominations")
        if (not 1 <= len(call_contract_stage_paths) <= _MAX_FILES
                or len(set(call_contract_stage_paths)) != len(call_contract_stage_paths)
                or any(not is_repository_file_path(path) or not path.endswith(".py")
                       for path in call_contract_stage_paths)):
            raise ValueError("--call-contract-stage-path requires 1..8 distinct changed Python paths")
    if claim_evidence is not None and not ID_PATTERN.fullmatch(claim_evidence):
        raise ValueError("--claim-evidence requires one exact claim ID")
    if claim_evidence_set and claim_evidence is not None:
        raise ValueError("--claim-evidence and --claim-set-evidence are mutually exclusive")
    if claim_evidence_set and (
        not 2 <= len(claim_evidence_set) <= _MAX_CLAIM_EVIDENCE_IDS
        or any(not ID_PATTERN.fullmatch(claim_id) for claim_id in claim_evidence_set)
        or len(set(claim_evidence_set)) != len(claim_evidence_set)
    ):
        raise ValueError("--claim-set-evidence requires 2..8 distinct exact claim IDs")
    if source_path is not None and (
        not is_repository_file_path(source_path) or not source_path.endswith(".py")
    ):
        raise ValueError("--source-path requires a repository-relative .py file")
    if source_symbol is not None and not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", source_symbol):
        raise ValueError("--source-symbol must be one Python identifier")
    if knowledge_proposal is not None and knowledge_update is not None:
        raise ValueError("--knowledge-proposal and --knowledge-update are mutually exclusive")
    selected_pack = knowledge_update if knowledge_update is not None else knowledge_proposal
    updating = knowledge_update is not None
    if design_claims:
        validate_design_claims(design_claims)
        if selected_pack is None and not knowledge_pack_set:
            raise ValueError("--design-claim requires single-pack knowledge co-design or joint knowledge co-design")
    co_design = selected_pack is not None or bool(knowledge_pack_set)
    if allow_source_additions and co_design:
        raise ValueError("--allow-source-additions is separate from knowledge co-design")
    structural = co_design or allow_source_additions
    if knowledge_pack_set:
        if selected_pack is not None:
            raise ValueError("--knowledge-pack is separate from the single-pack co-design options")
        if not 2 <= len(knowledge_pack_set) <= _MAX_FILES or len(set(knowledge_pack_set)) != len(knowledge_pack_set):
            raise ValueError("--knowledge-pack requires 2..8 distinct direct knowledge packs")
        if any(not is_repository_file_path(path)
               or len(path.split("/")) != 3
               or path.split("/")[:2] != [".sensemaking", "knowledge"]
               or not path.endswith(".json") for path in knowledge_pack_set):
            raise ValueError("--knowledge-pack requires direct .sensemaking/knowledge/*.json paths")
    if knowledge_composition_paths and (
        not knowledge_pack_set
        or not 1 <= len(knowledge_composition_paths) < _MAX_FILES
        or len(set(knowledge_composition_paths)) != len(knowledge_composition_paths)
        or any(not is_repository_file_path(path) for path in knowledge_composition_paths)
    ):
        raise ValueError("--knowledge-composition-path requires joint co-design and distinct changed paths")
    if include_claim_relation_delta and (
        selected_pack is None or (claim_evidence is None and not claim_evidence_set)
    ):
        raise ValueError("--include-claim-relation-delta requires co-design and exact claim nomination")
    if selected_pack is not None:
        parts = selected_pack.split("/")
        if (not is_repository_file_path(selected_pack)
                or len(parts) != 3 or parts[:2] != [".sensemaking", "knowledge"]
                or not parts[2].endswith(".json")):
            if updating:
                raise ValueError("knowledge update must name one existing direct .sensemaking/knowledge/*.json pack")
            raise ValueError("knowledge proposal must name one new direct .sensemaking/knowledge/*.json pack")
    _validate_ref_text(ref)
    root = _checkout_root(Path(repo).expanduser().resolve())
    sha = _resolve_commit(root, ref)
    label, label_source = _repository_label(root, None)
    patch = _read_patch(Path(patch_file).expanduser())
    disposable: set[str] = set()
    with _rehearsal_checkout(root, sha, disposable) as checkout:
        checkout, tracked = verified_tracked_sources(checkout, sha)
        paths, added = _patch_paths(
            checkout, patch, tracked, sha, knowledge_proposal=selected_pack,
            existing_pack=updating, knowledge_pack_set=knowledge_pack_set,
            allow_source_additions=allow_source_additions,
        )
        if knowledge_composition_paths:
            a_paths = set(knowledge_composition_paths)
            if (not a_paths < set(paths) or not a_paths.intersection(knowledge_pack_set)
                    or not set(knowledge_pack_set) - a_paths):
                raise ValueError("knowledge composition requires an exact nonempty path partition with a nominated pack on each side")
        if source_route_pairs and not any(path.endswith(".py") for path in paths):
            raise ValueError("candidate source routes require changed Python source")
        if source_path is not None and source_path not in paths:
            raise ValueError("--source-path must name an actual changed Python file in the patch")
        unchanged_focus_paths = sorted({path for path, _ in contract_focuses if path not in paths})
        if plan_call_migration:
            if structural or unchanged_focus_paths or len(paths) < 2 or not all(p.endswith(".py") for p in paths):
                raise ValueError("migration requires modified Python files and changed declaration focuses")
            blocks = re.split(rb"(?m)(?=^diff --git )", patch)
            if blocks[0] or len(blocks) != len(paths) + 1:
                raise ValueError("migration requires one Git diff block per file")
            pieces = {}
            for part in blocks[1:]:
                part_paths, _ = _patch_paths(checkout, part, tracked, sha)
                if len(part_paths) != 1:
                    raise ValueError("ambiguous migration diff block")
                _apply_git(checkout, part, "--check")
                pieces[part_paths[0]] = part
        if unchanged_focus_paths and (include_verification_plan or call_contract_stage_paths):
            raise ValueError("verification and contract-stage projections require changed-file contract focuses")
        if unchanged_focus_paths and not any(path.endswith(".py") for path in paths):
            raise ValueError("unchanged contract focuses require a changed Python caller scope")
        unchanged_focus_sources: dict[str, bytes] = {}
        if unchanged_focus_paths:
            read_base, _ = _claim_overlay_reader(checkout, tracked)
            for path in unchanged_focus_paths:
                raw = read_base(path)
                if raw is None:
                    raise ValueError("unchanged contract focus requires a contained readable tracked BASE file")
                unchanged_focus_sources[path] = raw
        if any(path not in paths for path in call_contract_stage_paths):
            raise ValueError("--call-contract-stage-path must name actual changed Python files in the patch")
        before = {path: (None if path in added else _source(checkout, tracked, path).read_bytes())
                  for path in paths}
        # Structural admission modifies only the disposable worktree's index.
        # Git may retain candidate blobs in the shared object store.
        apply_options = ("--index",) if structural else ()
        _apply_git(checkout, patch, *apply_options, "--check")
        base_focus_sources = {**before, **unchanged_focus_sources}
        direct_base_inventories = {}
        if include_unchanged_contract_consumers and not include_verification_plan:
            existing_focuses = [
                (path, symbol) for path, symbol in contract_focuses
                if base_focus_sources[path] is not None
            ]
            if existing_focuses:
                # The same verified disposable BASE is still clean here. Do
                # not create a second checkout after mutating it. Retain only
                # the bounded reference projection, never overlay discovery.
                direct_base_inventories = _build_direct_reference_set_on_clean_checkout(
                    checkout, sha, existing_focuses, limit=limit,
                )
        disposable.update(paths)
        _apply_git(checkout, patch, *apply_options)
        changes = changed_paths_since_indexed_ref(checkout, sha)
        if changes["paths"] != frozenset(paths) or changes["untracked"]:
            raise ValueError("rehearsed patch changed paths outside the declared scope")
        if structural:
            if changes["staged"] != frozenset(paths) or changes["unstaged"]:
                raise ValueError("structural overlay differs from its verified disposable index")
            _verify_staged_scope(checkout, sha, paths, added)
            tracked = set(filter(None, guarded_git_text(checkout, "ls-files", "-z").split("\0")))
        elif changes["staged"] or guarded_git_text(
            checkout, "diff", "--no-ext-diff", "--no-textconv", "--no-renames", "--summary", sha,
        ):
            raise ValueError("rehearsed patch changed file modes or index outside the declared scope")
        if unchanged_focus_sources:
            read_candidate, _ = _claim_overlay_reader(checkout, tracked)
            for path, raw in unchanged_focus_sources.items():
                if read_candidate(path) != raw:
                    raise ValueError("unchanged contract focus does not preserve exact BASE bytes")
        files = []
        candidate_behavior = None
        candidate_python_sources: dict[str, bytes] = {}
        for path in paths:
            raw = _source(checkout, tracked, path).read_bytes()
            item: dict[str, Any] = {
                "path": path, "before_sha256": (
                    hashlib.sha256(before[path]).hexdigest() if before[path] is not None else None
                ),
                "after_sha256": hashlib.sha256(raw).hexdigest(),
                "python_syntax": "NOT_ASSESSED",
            }
            if structural:
                item["change_kind"] = "ADDED" if path in added else "MODIFIED"
            if item["after_sha256"] == item["before_sha256"]:
                raise ValueError(f"rehearsed file has no byte change: {path}")
            if path.endswith(".py"):
                if (source_path is not None or contract_focuses or include_possibility_revisit
                        or include_revisit_sweep or source_route_pairs):
                    candidate_python_sources[path] = raw
                try:
                    ast.parse(raw, filename=path)
                except (SyntaxError, ValueError) as exc:
                    item["python_syntax"] = "FAIL"
                    item["syntax_error_line"] = getattr(exc, "lineno", None)
                else:
                    item["python_syntax"] = "PASS"
                item["definition_changes"] = _definition_changes(before[path] or b"", raw, limit)
                if path == source_path and source_symbol is not None:
                    candidate_behavior = build_overlay_guard_context(
                        before[path], raw, path, source_symbol, limit=limit,
                    )
            files.append(item)
        scene_context = None
        if scene_focuses:
            from .semantic_architecture.godot_scene import build_candidate_scene_context
            assert scene_resource is not None
            read_scene_overlay, _ = _claim_overlay_reader(checkout, tracked)
            scene_context = build_candidate_scene_context(
                root, sha, scene_focuses, scene_resource, scene_node_properties,
                scene_project_root, read_scene_overlay, files,
            )
        candidate_routes = (
            build_candidate_source_routes(
                root, sha, {path: before[path] for path in candidate_python_sources},
                candidate_python_sources, source_route_pairs,
            ) if source_route_pairs else None
        )
        if candidate_behavior is not None:
            candidate_behavior["changed_file_guard_consumer_context"] = (
                build_changed_file_guard_consumer_context(
                    {path: before[path] for path in candidate_python_sources},
                    candidate_python_sources, source_path, source_symbol,
                    candidate_behavior["symbol_guard_comparison"], limit=limit,
                )
            )
        review = run_workspace_review_context(
            repo=checkout, base_ref=sha, ref=sha, repository=label,
            index_dir=checkout.parent / "rehearsal-index", limit=limit,
            max_paths=len(paths), include_worktree=True, include_candidates=True,
            source_path=source_path, source_symbol=source_symbol,
            decision_focus=decision_focus,
        )
        if (review["base_ref"] != sha or review["target_ref"] != sha
                or set(review["review_scope"]["selected_paths"]) != set(paths)
                or review["review_scope"]["working_changes_indexed"]
                or review["review_scope"]["worktree_changed_paths_total"] != len(paths)):
            raise ValueError("rehearsal review did not preserve the verified patch scope and BASE")
        invariant_reference_context = None
        if include_unchanged_consumers and candidate_behavior is not None:
            # Reuse the exact BASE direct-call inventory already returned by
            # review; do not discover references from hypothetical source.
            base_relationships = review["source_relationship_comparison"]["base"]["relationships"]
            base_symbol = base_relationships["symbol_context"] if base_relationships else None
            overlay_sources: dict[str, bytes | None] = {}
            if base_symbol is not None:
                for ref_row in base_symbol["direct_references"]:
                    path = ref_row["path"]
                    if (ref_row["kind"] != "CALL" or ref_row["is_target_file"]
                            or path in paths or path.startswith("tests/")
                            or not path.endswith(".py") or path in overlay_sources):
                        continue
                    try:
                        overlay_sources[path] = _source(checkout, tracked, path).read_bytes()
                    except (ValueError, OSError):
                        overlay_sources[path] = None
            candidate_behavior["unchanged_file_guard_consumer_context"] = (
                build_unchanged_file_guard_consumer_context(
                    base_symbol, overlay_sources, set(paths),
                    candidate_behavior["symbol_guard_comparison"],
                    include_verified_references=include_call_contract,
                )
            )
            if include_call_contract and candidate_behavior["symbol_guard_comparison"]["comparison_status"] == "NOT_COMPARABLE":
                invariant_reference_context = build_unchanged_call_reference_context(
                    base_symbol, overlay_sources, set(paths),
                )
        if include_call_contract and candidate_behavior is not None:
            assert source_path is not None and source_symbol is not None
            changed_reference_context = (
                build_changed_file_reference_context(
                    {path: before[path] for path in candidate_python_sources},
                    candidate_python_sources, source_path, source_symbol, limit=limit,
                )
                if candidate_behavior["symbol_guard_comparison"]["comparison_status"] == "NOT_COMPARABLE"
                else None
            )
            candidate_behavior["call_contract_context"] = build_overlay_call_contract_context(
                before[source_path], candidate_python_sources[source_path],
                source_path, source_symbol, candidate_behavior,
                changed_reference_context=changed_reference_context,
                invariant_reference_context=invariant_reference_context,
            )
            # The new projection carries the qualified call evidence; do not
            # duplicate the intermediate reference list in the guard view.
            if "unchanged_file_guard_consumer_context" in candidate_behavior:
                candidate_behavior["unchanged_file_guard_consumer_context"].pop(
                    "verified_call_references", None,
                )
        verification_set = None
        changed_test_evidence = None
        verification_sources = {}
        if include_verification_plan:
            selected_focuses = (
                [(source_path, source_symbol)] if source_path is not None else contract_focuses
            )
            review_contexts = {row["path"]: row["context"] for row in review["contexts"]}
            if source_path is None:
                existing_verification_focuses = [
                    (path, symbol) for path, symbol in contract_focuses if before[path] is not None
                ]
                if existing_verification_focuses:
                    verification_sources = build_source_relationship_set(
                        checkout, sha, existing_verification_focuses, limit=limit,
                    )
            verification_rows = []
            for path, symbol in selected_focuses:
                assert path is not None and symbol is not None
                guard = (
                    candidate_behavior if source_path is not None else
                    build_overlay_guard_context(
                        before[path], candidate_python_sources[path], path, symbol, limit=limit,
                    )
                )
                assert guard is not None
                base_plan = None
                if before[path] is not None:
                    relationships = (
                        review["source_relationship_comparison"]["base"]["relationships"]
                        if source_path is not None else
                        verification_sources[(path, symbol)]
                    )
                    if (relationships is None or relationships["target"]["path"] != path
                            or relationships["target"]["target_ref"] != sha
                            or relationships["target"]["sha256"] != hashlib.sha256(before[path]).hexdigest()):
                        raise ValueError("prospective verification did not preserve BASE source identity")
                    verification_sources[(path, symbol)] = relationships
                    base_plan = build_verification_plan(
                        review_contexts[path], relationships, symbol=symbol, limit=limit,
                    )
                verification_rows.append({
                    "path": path, "symbol": symbol,
                    "base_source_status": "REGULAR_FILE" if before[path] is not None else "ABSENT_BASE_SOURCE",
                    "base_plan": base_plan,
                    "candidate_source": {
                        key: guard["target"][key] for key in (
                            "origin", "source_sha256", "status", "reason", "verification_scenarios",
                        )
                    },
                    "base_source_sha256": guard["base"]["source_sha256"],
                    "guard_comparison": guard["symbol_guard_comparison"],
                })
            verification_set = build_prospective_verification_set(verification_rows)
            if any(path.startswith("tests/") for path in candidate_python_sources):
                changed_test_evidence = build_changed_test_reference_set(
                    {path: before[path] for path in candidate_python_sources},
                    candidate_python_sources,
                    [(row["path"], row["symbol"]) for row in verification_rows],
                    limit=limit,
                )
        invariant_contexts = None
        unchanged_sources: dict[str, bytes | None] | None = None
        if include_unchanged_contract_consumers:
            invariant_contexts, unchanged_sources = {}, {}
            read_overlay, _ = _claim_overlay_reader(checkout, tracked)
            # Full BASE symbol views already acquired for verification also
            # carry the needed inventories. Otherwise reuse the bounded
            # direct-reference projection captured before applying the patch.
            base_inventories = (
                verification_sources if include_verification_plan else direct_base_inventories
            )
            for path, symbol in contract_focuses:
                # Discover only committed BASE references; never scan the
                # hypothetical overlay for new unchanged-file bindings.
                base_symbol = None
                reason = "ABSENT_BASE_SOURCE"
                if base_focus_sources[path] is not None:
                    base_relationships = base_inventories[(path, symbol)]
                    if base_relationships["target"]["sha256"] != hashlib.sha256(base_focus_sources[path]).hexdigest():
                        raise ValueError("unchanged contract inventory does not match BASE source")
                    base_symbol = base_relationships["symbol_context"]
                    reason = "BASE_SYMBOL_INVENTORY_UNAVAILABLE"
                if base_symbol is None:
                    invariant_contexts[(path, symbol)] = {
                        "files": [], "verified_call_references": None,
                        "base_direct_reference_inventory_partial": True,
                        "verified_call_occurrences": 0, "unverified_call_occurrences": 0,
                        "reason": reason,
                    }
                    continue
                for ref_row in base_symbol["direct_references"]:
                    other = ref_row["path"]
                    if (ref_row["kind"] != "CALL" or ref_row["is_target_file"]
                            or other in paths or other.startswith("tests/")
                            or not other.endswith(".py") or other in unchanged_sources):
                        continue
                    unchanged_sources[other] = read_overlay(other)
                context = build_unchanged_call_reference_context(
                    base_symbol, unchanged_sources, set(paths),
                )
                assert context is not None
                invariant_contexts[(path, symbol)] = context
        call_contract_set = (
            build_overlay_call_contract_set(
                {path: before[path] for path in candidate_python_sources},
                candidate_python_sources, contract_focuses, limit=limit,
                invariant_reference_contexts=invariant_contexts,
                unchanged_focus_sources=unchanged_focus_sources,
                allow_single=plan_call_migration,
            ) if contract_focuses else None
        )
        migration = None
        if plan_call_migration:
            from .semantic_architecture.prospective_stage import plan_call_migration as find_order
            migration = find_order(call_contract_set, before, candidate_python_sources, unchanged_sources, pieces)
        call_contract_stage = (
            project_call_contract_stage(
                call_contract_set,
                {path: before[path] for path in candidate_python_sources},
                candidate_python_sources, call_contract_stage_paths,
                unchanged_sources=unchanged_sources,
            ) if call_contract_stage_paths and call_contract_set is not None else None
        )
        possibility_context = (
            _possibility_rehearsal_context(
                checkout, sha, label, possibility, files, limit,
                review["workspace_index"]["index_path"],
            ) if possibility is not None else None
        )
        possibility_revisit = (
            _possibility_revisit_context(possibility_context, files, before, candidate_python_sources)
            if include_possibility_revisit and possibility_context is not None else None
        )
        revisit_sweep = (
            _revisit_sweep_context(root, sha, files, before, candidate_python_sources, limit)
            if include_revisit_sweep else None
        )
        claim_context = (
            _claim_evidence_rehearsal_context(
                checkout, tracked, sha, label, claim_evidence, files, limit,
                review["workspace_index"]["index_path"],
            ) if claim_evidence is not None else None
        )
        claim_set_context = None
        if claim_evidence_set:
            base_records = _read_rehearsal_claim_records(
                checkout, sha, label, claim_evidence_set, limit,
                review["workspace_index"]["index_path"],
            )
            shared_reader, read_stats = _claim_overlay_reader(checkout, tracked)
            claim_contexts = [
                _claim_evidence_rehearsal_context(
                    checkout, tracked, sha, label, claim_id, files, limit,
                    review["workspace_index"]["index_path"], shared_reader=shared_reader,
                    base_records=base_records,
                )
                for claim_id in claim_evidence_set
            ]
            claim_set_context = build_candidate_claim_set_evidence(claim_contexts, read_stats)
        review["workspace_index"]["cache_lifetime"] = "DISPOSABLE_REHEARSAL"
        review["workspace_index"]["index_path"] = None
        review["workspace_index"]["repository_identity_source"] = label_source
        candidate_knowledge = None
        candidate_knowledge_set = None
        candidate_composition = None
        claim_relation_delta = None
        design_context = None
        if knowledge_pack_set:
            pack_files = {item["path"]: item for item in files
                          if item["path"] in knowledge_pack_set}
            pack_records = [{
                "proposal": name,
                "operation": "ADD_NEW" if name in added else "UPDATE_EXISTING",
                "base_proposal_sha256": pack_files[name]["before_sha256"],
                "proposal_sha256": pack_files[name]["after_sha256"],
            } for name in knowledge_pack_set]
            candidate_knowledge_set = {
                "proposals": pack_records, "status": "NOT_VALIDATED",
                "validation": None, "reason": None,
                "accepted": False, "action_authorized": False,
            }
            try:
                validation = inspect_knowledge_proposal_set(
                    checkout, tuple(Path(name) for name in knowledge_pack_set),
                )
            except (ValueError, OSError, UnicodeError, RuntimeError, TypeError, KeyError, subprocess.TimeoutExpired) as exc:
                candidate_knowledge_set["reason"] = str(exc)[:500]
            else:
                witnesses = [
                    (row["proposal"], row["proposal_sha256"], row["operation"])
                    for row in validation["proposals"]
                ]
                expected = [
                    (row["proposal"], row["proposal_sha256"], row["operation"])
                    for row in pack_records
                ]
                if (validation["head_sha"] != sha or not validation["valid"]
                        or validation["code"] != "SEMANTIC_KNOWLEDGE_PROPOSAL_SET_VALID"
                        or validation["other_packs_source"] != "committed_HEAD_only"
                        or validation["dirty_other_packs_ignored"]
                        or validation["staged_other_packs_ignored"]
                        or validation["action_authorized"] or witnesses != expected):
                    raise ValueError("joint knowledge preflight did not preserve the intended scope")
                candidate_knowledge_set["status"] = "MECHANICALLY_VALID"
                candidate_knowledge_set["validation"] = validation
            if (changed_paths_since_indexed_ref(checkout, sha) != changes
                    or any(hashlib.sha256(_source(checkout, tracked, name).read_bytes()).hexdigest()
                           != pack_files[name]["after_sha256"] for name in knowledge_pack_set)):
                raise ValueError("co-design overlay changed during joint proposal preflight")
            if design_claims:
                pack_bytes = {name: _source(checkout, tracked, name).read_bytes()
                              for name in knowledge_pack_set}
                if any(hashlib.sha256(raw).hexdigest() != pack_files[name]["after_sha256"]
                       for name, raw in pack_bytes.items()):
                    raise ValueError("co-design pack set changed during authored inspection")
                design_context = build_candidate_design_set_context(
                    pack_bytes, design_claims, preflight_status=candidate_knowledge_set["status"],
                    limit=limit,
                )
        if knowledge_composition_paths:
            all_files = {item["path"]: item for item in files}
            a_paths = set(knowledge_composition_paths)
            a = _rehearse_knowledge_partition(
                root, checkout, sha, sorted(a_paths),
                tuple(name for name in knowledge_pack_set if name in a_paths), all_files,
            )
            b = _rehearse_knowledge_partition(
                root, checkout, sha, sorted(set(paths) - a_paths),
                tuple(name for name in knowledge_pack_set if name not in a_paths), all_files,
            )
            if (changed_paths_since_indexed_ref(checkout, sha) != changes
                    or any(hashlib.sha256(_source(checkout, tracked, path).read_bytes()).hexdigest()
                           != all_files[path]["after_sha256"] for path in paths)):
                raise ValueError("full rehearsal changed during partition comparison")
            assert candidate_knowledge_set is not None
            joint_status = candidate_knowledge_set["status"]
            candidate_composition = {
                "scope": "EXPLICIT_DISJOINT_CHANGED_FILE_PARTITIONS_AT_SAME_BASE",
                "base_ref": sha, "patch_sha256": hashlib.sha256(patch).hexdigest(),
                "a": a, "b": b, "joint_status": joint_status,
                "authored_witnesses": build_candidate_composition_witnesses(
                    {name: (before[name], _source(checkout, tracked, name).read_bytes())
                     for name in knowledge_pack_set}, a_paths, all_files,
                    preflight_status=joint_status, limit=limit,
                ),
                "all_source_versions_verified": a["source_versions_verified"] and b["source_versions_verified"],
                "candidate_bytes_indexed": False, "semantic_truth_established": False,
                "action_authorized": False,
                "limits": [
                    "A selects exactly the nominated changed paths; B selects the complement. Unselected paths retain BASE versions or absence.",
                    "Each partition is independently applied to a fresh disposable exact-BASE checkout/index; no candidate commit is created.",
                    "NOT_VALIDATED includes unavailable checks and does not establish invalidity; NOT_ASSESSED means exact partition verification failed.",
                    "No inferred optimal grouping, causal benefit, runtime execution, semantic acceptance or whole-snapshot validity.",
                ],
            }
        if selected_pack is not None:
            selected_file = next(item for item in files if item["path"] == selected_pack)
            proposal_hash = selected_file["after_sha256"]
            candidate_knowledge = {
                "proposal": selected_pack, "proposal_sha256": proposal_hash,
                **({"operation": "UPDATE_EXISTING",
                    "base_proposal_sha256": selected_file["before_sha256"]} if updating else {}),
                "status": "NOT_VALIDATED", "validation": None, "reason": None,
                "accepted": False, "action_authorized": False,
            }
            try:
                validation = inspect_knowledge_proposal(checkout, Path(selected_pack))
            except (ValueError, OSError, UnicodeError, RuntimeError, subprocess.TimeoutExpired) as exc:
                candidate_knowledge["reason"] = str(exc)[:500]
            else:
                if (validation["head_sha"] != sha or not validation["valid"]
                        or validation["proposal_sha256"] != proposal_hash
                        or validation["other_packs_source"] != "committed_HEAD_only"
                        or validation["dirty_other_packs_ignored"]
                        or validation["staged_other_packs_ignored"]
                        or validation["action_authorized"]):
                    raise ValueError("candidate knowledge preflight did not preserve the intended scope")
                candidate_knowledge["status"] = "MECHANICALLY_VALID"
                candidate_knowledge["validation"] = validation
            if (changed_paths_since_indexed_ref(checkout, sha) != changes
                    or hashlib.sha256(_source(checkout, tracked, selected_pack).read_bytes()).hexdigest()
                    != proposal_hash):
                raise ValueError("co-design overlay changed during proposal preflight")
            if include_claim_relation_delta or design_claims:
                candidate_pack_bytes = _source(checkout, tracked, selected_pack).read_bytes()
                if hashlib.sha256(candidate_pack_bytes).hexdigest() != proposal_hash:
                    raise ValueError("co-design pack changed during authored inspection")
                if design_claims:
                    design_context = build_candidate_design_context(
                        selected_pack, candidate_pack_bytes, design_claims,
                        preflight_status=candidate_knowledge["status"], limit=limit,
                    )
            if include_claim_relation_delta:
                nominated_contexts = (
                    [claim_context] if claim_context is not None else claim_contexts
                )
                claim_relation_delta = build_candidate_claim_relation_delta(
                    selected_pack, before[selected_pack], candidate_pack_bytes,
                    nominated_contexts, preflight_status=candidate_knowledge["status"], limit=limit,
                )
        return {
            "code": "SEMANTIC_PATCH_REHEARSAL",
            "base_ref": sha, "repository": label,
            "patch_sha256": hashlib.sha256(patch).hexdigest(),
            "patch_bytes": len(patch), "files": files,
            "status": "REHEARSED",
            "application": {"git_apply_check": "PASS", "git_apply": "PASS",
                            "changed_paths_verified": True},
            "review_basis": "DISPOSABLE_PATCH_OVERLAY_BASE_KNOWLEDGE",
            "review": review,
            **({"candidate_scene_context": {
                **scene_context, "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if scene_context is not None else {}),
            **({"candidate_source_routes": {
                **candidate_routes, "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if candidate_routes is not None else {}),
            **({"candidate_behavior": {
                **candidate_behavior, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if candidate_behavior is not None else {}),
            **({"candidate_call_contract_set": {
                **call_contract_set, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if call_contract_set is not None else {}),
            **({"call_migration": {**migration, "base_ref": sha,
                                   "patch_sha256": hashlib.sha256(patch).hexdigest()}}
               if migration is not None else {}),
            **({"candidate_call_contract_stage": {
                **call_contract_stage, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if call_contract_stage is not None else {}),
            **({"candidate_verification_set": {
                **verification_set, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if verification_set is not None else {}),
            **({"candidate_changed_test_evidence": {
                **changed_test_evidence, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if changed_test_evidence is not None else {}),
            **({"possibility_context": possibility_context}
               if possibility is not None else {}),
            **({"candidate_possibility_revisit": {
                **possibility_revisit, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if possibility_revisit is not None else {}),
            **({"candidate_revisit_sweep": {
                **revisit_sweep, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if revisit_sweep is not None else {}),
            **({"candidate_claim_evidence": {
                **claim_context, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
                "overlay_read_limit_bytes_per_file": 2_000_000,
                "overlay_read_budget_bytes": 16 * 1024 * 1024,
            }} if claim_context is not None else {}),
            **({"candidate_claim_set_evidence": {
                **claim_set_context, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
                "overlay_read_limit_bytes_per_file": _CLAIM_OVERLAY_FILE_LIMIT,
                "overlay_read_budget_bytes": _CLAIM_OVERLAY_BUDGET,
            }} if claim_set_context is not None else {}),
            **({"candidate_design_context": {
                **design_context, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if design_context is not None else {}),
            **({"candidate_claim_relation_delta": {
                **claim_relation_delta, "base_ref": sha,
                "patch_sha256": hashlib.sha256(patch).hexdigest(),
            }} if claim_relation_delta is not None else {}),
            **({"candidate_source_additions": {
                    "paths": sorted(added),
                    "status": "MECHANICALLY_REHEARSED",
                    "knowledge_preflight": "NOT_REQUESTED",
                    "action_authorized": False,
                },
                "disposable_index_used": True,
                "candidate_objects_may_remain_in_shared_git_store": True,
            } if allow_source_additions else {}),
            **({"candidate_knowledge": candidate_knowledge,
                "disposable_index_used": True,
                "candidate_objects_may_remain_in_shared_git_store": True}
               if selected_pack is not None else {}),
            **({"candidate_knowledge_set": candidate_knowledge_set,
                "disposable_index_used": True,
                "candidate_objects_may_remain_in_shared_git_store": True}
               if knowledge_pack_set else {}),
            **({"candidate_knowledge_composition": candidate_composition}
               if candidate_composition is not None else {}),
            "active_checkout_patch_applied": False,
            "target_code_executed": False, "tests_executed": False,
            "patched_bytes_indexed": False, "semantic_truth_established": False,
            "action_authorized": False, "explicit_limits": (
                [
                    "Explicit source-addition mode admits contained non-executable regular text files in existing directories and ordinary tracked text modifications, within the existing eight-path and 256 KiB budget.",
                    "Knowledge pack changes, deletions, renames, copies, mode changes, binary, linked, Git control and filter-assigned candidate paths are refused.",
                    *list(_LIMITS[2:]),
                    "The candidate index and worktree are disposable; Git candidate objects may remain in the shared object store. No knowledge proposal preflight was requested.",
                ] if allow_source_additions else list(_LIMITS) if not co_design else [
                    ("Joint co-design admits exactly 2..8 nominated new or modified direct knowledge packs and contained non-executable regular-file additions in existing directories, within the existing eight-path and 256 KiB budget." if knowledge_pack_set else
                     "Co-design update admits one existing direct knowledge pack and contained non-executable regular-file additions in existing directories, within the existing eight-path and 256 KiB budget." if updating else
                     "Co-design admits one new direct knowledge pack and contained non-executable regular-file additions in existing directories, within the existing eight-path and 256 KiB budget."),
                    "Deletion, rename, copy, mode change, binary, linked, Git control and filter-assigned candidate paths are refused.",
                    *list(_LIMITS[2:]),
                    "The candidate index and worktree are disposable; Git candidate objects may remain in the shared object store.",
                    ("Joint preflight reads only nominated candidate packs, candidate index-tracked evidence and other committed BASE packs. MECHANICALLY_VALID is not accepted knowledge, a whole-candidate build or semantic correctness; NOT_VALIDATED includes unavailable checks." if knowledge_pack_set else
                     "Single-pack preflight reads candidate index-tracked evidence and committed HEAD packs only. MECHANICALLY_VALID is not accepted knowledge, a whole-candidate build or semantic correctness; NOT_VALIDATED includes unavailable checks."),
                ]
            ),
        }
