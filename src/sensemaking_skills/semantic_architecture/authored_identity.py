"""Identity collision checks over index-tracked authored worktree packs.

This is a producer-side collision guard, not an index or historical evidence
reader. Callers supply their existing contained path resolver. Detached and
untracked drafts, index-only bytes and concurrent mutations are not assessed.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Callable


def tracked_authored_claim_ids(
    root: Path, tracked: set[str], *, resolve: Callable[..., tuple[Path, str]],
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
