"""Tests for unified read-only semantic continuity-status command."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from sensemaking_skills.cli import cli

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_cli_continuity_status_on_live_repo() -> None:
    runner = CliRunner()
    res = runner.invoke(
        cli,
        ["semantic", "continuity-status", "--repo", str(REPO_ROOT), "--json"],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_CONTINUITY_STATUS"
    assert payload["action_authorized"] is False
    assert payload["semantic_truth_established"] is False
    assert payload["development_brief"]["exists"] is True
    assert payload["reconciliation"]["responsibility_count"] >= 1
    assert payload["living_knowledge"]["exists"] is True
    assert payload["living_knowledge"]["total_lessons"] >= 1
    assert payload["subsystems"]["index_exists"] is True
    assert payload["subsystems"]["artifact_count"] >= 7
