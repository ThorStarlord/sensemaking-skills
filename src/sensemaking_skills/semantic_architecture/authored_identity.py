"""Authored pack access and producer-side identity collision checks.

Exact committed pack traversal and current index-tracked worktree reads remain
separate operands. Consumers retain their historical projection/validation
policies. This is not snapshot construction or semantic acceptance.
Detached/untracked drafts, index-only bytes and concurrent mutations are
not assessed by the worktree collision scan.
"""

from __future__ import annotations

import json
from pathlib import Path
from collections.abc import Iterator
from typing import Callable

from .source_access import contained_producer_path, producer_git_text


def iter_committed_authored_packs(root: Path, revision: str) -> Iterator[dict]:
    """Yield JSON packs at the caller's resolved revision, never working bytes.

    Keep the existing producer tree selection, ordering and guarded Git error
    contract. Shape/admission policy belongs to each consuming producer.
    """
    names = producer_git_text(
        root, "ls-tree", "-r", "-z", "--name-only", revision,
        "--", ".sensemaking/knowledge",
    ).split(chr(0))
    for name in filter(None, names):
        if name.endswith(".json"):
            yield json.loads(producer_git_text(root, "show", revision + ":" + name))


def tracked_authored_claim_ids(
    root: Path, tracked: set[str], *,
    resolve: Callable[..., tuple[Path, str]] = contained_producer_path,
) -> set[str]:
    """Return unique authored identifiers from current index-tracked worktree packs."""
    ids: set[str] = set()
    for name in sorted(tracked):
        if not name.startswith(".sensemaking/knowledge/") or not name.endswith(".json"):
            continue
        path, _ = resolve(root, name, existing=True)
        data = json.loads(path.read_text(encoding="utf-8"))
        for record in data.get("claims", []):
            identifier = record.get("id")
            if not isinstance(identifier, str) or identifier in ids:
                raise ValueError("existing knowledge has an invalid or duplicate claim id")
            ids.add(identifier)
    return ids
