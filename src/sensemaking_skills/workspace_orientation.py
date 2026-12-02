"""Repository orientation without importing knowledge build or retrieval.

The original checkout-backed mode preserves its workspace disclosures.
Literal-tree mode observes only committed path names and deliberately
withholds working-tree status.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from .semantic_architecture.repository_bootstrap import orient_repository
from .semantic_architecture.source_access import (
    _repository_label, committed_tree_paths, resolve_workspace_commit as _resolve_commit,
    temporary_commit_checkout, validate_workspace_ref as _validate_ref_text,
    verified_tracked_sources, workspace_checkout_root as _checkout_root,
)
from .semantic_architecture.worktree_context import inspect_worktree_context


def run_workspace_orient(
    *, repo: str | Path, ref: str = "HEAD", repository: str | None = None,
    max_files: int = 5000, sample_limit: int = 16, literal_tree: bool = False,
) -> dict[str, Any]:
    """Orient a checkout from committed paths without a prepared knowledge index.

    Reuse the same bounded name projection. The default retains the safe
    checkout contract; literal-tree mode needs no checkout or status scan.
    """
    if not 1 <= max_files <= 20000:
        raise ValueError("max_files must be 1..20000")
    if not 1 <= sample_limit <= 50:
        raise ValueError("sample_limit must be 1..50")
    _validate_ref_text(ref)
    repo_dir = Path(repo).expanduser().resolve()
    if not repo_dir.is_dir():
        raise ValueError(f"repository directory not found: {repo_dir}")
    root = _checkout_root(repo_dir)
    sha = _resolve_commit(root, ref, literal_objects=True) if literal_tree else _resolve_commit(root, ref)
    label, label_source = _repository_label(root, repository)
    if literal_tree:
        tracked = committed_tree_paths(root, sha)
        payload = orient_repository(
            root, tracked, repository=label, target_ref=sha,
            max_files=max_files, sample_limit=sample_limit,
        )
        payload["source_scope"][0] = "Literal Git commit tree leaf names (including symlink and gitlink entries)"
        payload["limits"].append(
            "Working-tree status, file types, submodule contents and checked-out source availability are not assessed."
        )
        context = {
            "status": "NOT_ASSESSED",
            "indexed_ref": sha,
            "reason": "Literal-tree orientation does not inspect working-tree status.",
        }
        source_checkout = "literal_commit_tree"
    else:
        context = inspect_worktree_context(root, sha)
        payload, source_checkout = _checkout_orientation(
            root, sha, label, context, max_files=max_files, sample_limit=sample_limit,
        )

    payload["source_checkout"] = source_checkout
    payload["workspace_context"] = context
    payload["repository_identity_source"] = label_source
    payload["repository_label_verified"] = False
    payload["working_changes_read"] = False
    payload["code"] = "SEMANTIC_REPOSITORY_ORIENTATION"
    return payload


def _checkout_orientation(
    root: Path, sha: str, label: str, context: dict[str, Any], *,
    max_files: int, sample_limit: int,
) -> tuple[dict[str, Any], str]:
    if context["head_matches_indexed_ref"] and context["worktree_clean"]:
        source_root, tracked = verified_tracked_sources(root, sha)
        payload = orient_repository(
            source_root, tracked, repository=label, target_ref=sha,
            max_files=max_files, sample_limit=sample_limit,
        )
        source_checkout = "active_checkout"
    else:
        with temporary_commit_checkout(root, sha) as checkout:
            source_root, tracked = verified_tracked_sources(checkout, sha)
            payload = orient_repository(
                source_root, tracked, repository=label, target_ref=sha,
                max_files=max_files, sample_limit=sample_limit,
            )
        source_checkout = "temporary_worktree"

    return payload, source_checkout
