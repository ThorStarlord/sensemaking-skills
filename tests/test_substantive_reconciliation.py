"""Tests for read-only substantive reconciliation checks (Wave 2: P0 #7-#9)."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.substantive_reconciliation import (
    check_substantive_reconciliation,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_live_repo_substantive_reconciliation_clean() -> None:
    """P0 #9: live sensemaking-skills main must pass substantive reconciliation cleanly."""
    runner = CliRunner()
    res = runner.invoke(
        cli,
        ["semantic", "continuity-reconcile-check", "--repo", str(REPO_ROOT), "--json"],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_SUBSTANTIVE_RECONCILIATION_CHECKED"
    assert payload["clean"] is True, payload["findings"]
    assert payload["findings"] == []
    assert payload["knowledge_summary"]["exists"] is True
    assert payload["action_authorized"] is False
    assert payload["semantic_truth_established"] is False


def test_detects_expiration_by_success_orphaned_id_and_unlinked_knowledge(tmp_path: Path) -> None:
    """P0 #7-#8: flags fulfilled responsibility in active selection, orphaned ID, and unlinked knowledge."""
    reg_dir = tmp_path / ".sensemaking" / "register"
    reg_dir.mkdir(parents=True)
    (reg_dir / "developmental-responsibilities.json").write_text(
        json.dumps({
            "responsibilities": [
                {"id": "GDA-001", "lifecycle_state": "fulfilled"},
            ],
            "transitions": [],
        }),
        encoding="utf-8",
    )
    (tmp_path / "docs" / "forward").mkdir(parents=True)
    (tmp_path / "docs" / "adaptive-stage-selection.md").write_text(
        "# Adaptive\n- Statement: Proceed to build GDA-001 now.\n",
        encoding="utf-8",
    )
    (tmp_path / "docs" / "forward" / "development-roadmap.md").write_text(
        "# Roadmap\n- Statement: Deliver GDA-001 and GDA-999.\n",
        encoding="utf-8",
    )
    (tmp_path / "docs" / "developmental-knowledge.md").write_text(
        "# Knowledge\n- **Status:** `active`\nRelated: GDA-888\n",
        encoding="utf-8",
    )
    (tmp_path / "docs" / "development-brief.md").write_text(
        "# Brief\nNo knowledge link here.\n",
        encoding="utf-8",
    )

    result = check_substantive_reconciliation(tmp_path)
    assert result["clean"] is False
    kinds = {f["kind"] for f in result["findings"]}
    assert "expiration_by_success" in kinds
    assert "orphaned_responsibility_id" in kinds
    assert "unlinked_developmental_knowledge" in kinds

    runner = CliRunner()
    res = runner.invoke(
        cli,
        ["semantic", "continuity-reconcile-check", "--repo", str(tmp_path), "--json"],
    )
    assert res.exit_code == 1


def test_3b0cae0_natural_language_baseline_exposes_unassessed_scope(tmp_path: Path) -> None:
    """Reproduces the 3b0cae0 baseline: natural-language stale moves without explicit IDs
    return clean=True mechanically while explicitly declaring unassessed_scope."""
    reg_dir = tmp_path / ".sensemaking" / "register"
    reg_dir.mkdir(parents=True)
    (reg_dir / "developmental-responsibilities.json").write_text(
        json.dumps({
            "responsibilities": [
                {"id": "GDA-001", "lifecycle_state": "evaluated"},
            ],
            "transitions": [],
        }),
        encoding="utf-8",
    )
    (tmp_path / "docs" / "forward").mkdir(parents=True)
    (tmp_path / "docs" / "adaptive-stage-selection.md").write_text(
        "# Adaptive\n- Statement: Proceed to Increment 3 and Increment 4.\n",
        encoding="utf-8",
    )
    (tmp_path / "docs" / "forward" / "development-roadmap.md").write_text(
        "# Roadmap\n- Statement: Consolidate the unified three-surface architecture.\n",
        encoding="utf-8",
    )

    result = check_substantive_reconciliation(tmp_path)
    assert result["clean"] is True
    assert result["semantic_truth_established"] is False
    assert any("3b0cae0" in item for item in result["unassessed_scope"])
    assert any("developmental moves" in item for item in result["unassessed_scope"])
    assert len(result["checked_scope"]) >= 4


def test_lightweight_continuity_init_treats_absent_forward_surfaces_as_advisories(tmp_path: Path) -> None:
    """Lesson 14: lightweight continuity-init repos without .sensemaking/knowledge/*.json
    report absent Forward/Adaptive projections as advisories (clean=True), whereas repos
    with knowledge packs still flag missing projections as hard findings (clean=False)."""
    reg_dir = tmp_path / ".sensemaking" / "register"
    reg_dir.mkdir(parents=True)
    (reg_dir / "developmental-responsibilities.json").write_text(
        json.dumps({"responsibilities": [{"id": "SDK-001", "lifecycle_state": "proposed"}], "transitions": []}),
        encoding="utf-8",
    )

    # Lightweight continuity-init repo (no .sensemaking/knowledge/*.json)
    lightweight = check_substantive_reconciliation(tmp_path)
    assert lightweight["clean"] is True
    assert lightweight["findings"] == []
    advisory_kinds = [a["kind"] for a in lightweight["advisories"]]
    assert advisory_kinds.count("optional_surface_absent") == 2

    # Once a knowledge pack exists, missing projections become hard findings
    k_dir = tmp_path / ".sensemaking" / "knowledge"
    k_dir.mkdir(parents=True)
    (k_dir / "sample.json").write_text("{}", encoding="utf-8")
    with_packs = check_substantive_reconciliation(tmp_path)
    assert with_packs["clean"] is False
    finding_kinds = [f["kind"] for f in with_packs["findings"]]
    assert finding_kinds.count("missing_surface") == 2


