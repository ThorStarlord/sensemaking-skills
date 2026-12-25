"""Tests for Subsystem 2: semantic cli-map discovery command."""

from __future__ import annotations

import json

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def test_cli_surface_map_classifies_all_semantic_commands() -> None:
    runner = CliRunner()
    res = runner.invoke(cli, ["semantic", "cli-map", "--json"])
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_CLI_SURFACE_MAPPED"
    tiers = payload["tiers"]
    assert "continuity-init" in tiers["core_continuity"]
    assert "responsibility-transition" in tiers["core_continuity"]
    assert "knowledge-lesson-revise" in tiers["core_continuity"]
    assert "knowledge-lesson-audit" in tiers["core_continuity"]
    assert "adaptive-supersede-draft" in tiers["core_continuity"]
    assert "continuity-reconcile-check" in tiers["core_continuity"]
    assert "continuity-prepare" in tiers["steward_and_projections"]
    assert payload["total_commands"] == (
        len(tiers["core_continuity"])
        + len(tiers["steward_and_projections"])
        + len(tiers["specialized_or_domain"])
    )
    assert payload["action_authorized"] is False
    assert payload["semantic_truth_established"] is False
    descriptions = payload["descriptions"]
    assert len(descriptions) == payload["total_commands"]
    assert descriptions["knowledge-audit"]
    assert descriptions["continuity-init"]
    assert all(isinstance(v, str) for v in descriptions.values())

