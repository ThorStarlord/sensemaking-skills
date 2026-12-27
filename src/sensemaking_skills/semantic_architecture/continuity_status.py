"""Unified read-only continuity status dashboard (Trajectory B).

Combines Living Development Brief status, substantive reconciliation, Living
Developmental Knowledge audit, and Subsystem Living Artifacts count into a
single read-only JSON snapshot with zero mutation and zero fabricated authority.
"""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
from typing import Any

from ..development_brief import run as run_development_brief
from .developmental_knowledge import summarize_knowledge_lessons
from .substantive_reconciliation import check_substantive_reconciliation


def collect_continuity_status(repo_root: Path) -> dict[str, Any]:
    """Collect a unified read-only continuity status snapshot for *repo_root*."""
    root = repo_root.resolve()

    brief_path = root / "docs" / "development-brief.md"
    brief_exists = brief_path.is_file()
    brief_clean = False
    brief_error: str | None = None
    if brief_exists:
        try:
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                rc = run_development_brief(root, mode="read-only")
            brief_clean = rc == 0
        except Exception as exc:  # pragma: no cover - defensive boundary
            brief_clean = False
            brief_error = str(exc)

    reconcile = check_substantive_reconciliation(root)

    knowledge_path = root / "docs" / "developmental-knowledge.md"
    knowledge_exists = knowledge_path.is_file()
    knowledge_summary: dict[str, Any] = {"exists": False, "total_lessons": 0}
    if knowledge_exists:
        audit = summarize_knowledge_lessons(knowledge_path)
        knowledge_summary = {
            "exists": True,
            "total_lessons": audit["total_lessons"],
            "counts_by_status": audit["counts_by_status"],
            "delayed_observations": len(audit["delayed_observations"]),
            "revisit": audit["delayed_observations"],
            "compression_advised": audit["compression_advised"],
        }

    subsystems_dir = root / "docs" / "subsystems"
    subsystem_files: list[str] = []
    if subsystems_dir.is_dir():
        subsystem_files = sorted(
            p.stem for p in subsystems_dir.glob("*.md") if p.name != "README.md"
        )

    overall_clean = brief_clean and bool(reconcile.get("clean", False))

    return {
        "code": "SEMANTIC_CONTINUITY_STATUS",
        "repo_root": str(root),
        "overall_clean": overall_clean,
        "development_brief": {
            "exists": brief_exists,
            "clean": brief_clean,
            "error": brief_error,
        },
        "reconciliation": {
            "clean": bool(reconcile.get("clean", False)),
            "finding_count": len(reconcile.get("findings", [])),
            "advisories": reconcile["advisories"],
            "unassessed_scope": reconcile["unassessed_scope"],
            "advisory_count": len(reconcile.get("advisories", [])),
            "responsibility_count": reconcile.get("responsibility_count", 0),
        },
        "living_knowledge": knowledge_summary,
        "subsystems": {
            "index_exists": (subsystems_dir / "README.md").is_file(),
            "artifact_count": len(subsystem_files),
            "artifacts": subsystem_files,
        },
        "action_authorized": False,
        "semantic_truth_established": False,
    }
