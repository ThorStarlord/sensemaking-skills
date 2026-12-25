"""Tests for Subsystem 1: adaptive-supersede-draft helper and CLI."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from sensemaking_skills.cli import cli

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_cli_adaptive_supersede_draft_on_live_repo() -> None:
    runner = CliRunner()
    res = runner.invoke(
        cli,
        [
            "semantic",
            "adaptive-supersede-draft",
            "--repo",
            str(REPO_ROOT),
            "--statement",
            "Draft next frontier statement.",
            "--effect",
            "Retires completed move.",
            "--reconsider-when",
            "Reconsider if new evidence contradicts.",
            "--move",
            "Execute next bounded move.",
            "--evidence-path",
            ".sensemaking/evidence/2026-12-24-integrated-pass-reconciliation.md",
            "--json",
        ],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_ADAPTIVE_SUPERSESSION_DRAFTED"
    assert payload["previous_adaptive_id"].startswith("adaptive:")
    assert len(payload["findings"]) == 1
    draft = payload["findings"][0]
    assert draft["previous_state"] == payload["previous_adaptive_id"]
    assert draft["statement"] == "Draft next frontier statement."
    assert draft["diagnostics"]["reality_check"]["verdict"] == "compounding"
    assert draft["diagnostics"]["competing_moves"][0]["move"] == "Execute next bounded move."
    assert payload["action_authorized"] is False
    assert payload["semantic_truth_established"] is False
