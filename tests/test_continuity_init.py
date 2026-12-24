"""Tests for lightweight opt-in Sensemaking continuity initialization."""
from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def test_continuity_init_cold_start_and_immediate_cli_usability(tmp_path: Path) -> None:
    runner = CliRunner()
    result = runner.invoke(
        cli,
        ["semantic", "continuity-init", "--repo", str(tmp_path), "--json"],
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["code"] == "SEMANTIC_CONTINUITY_INITIALIZED"
    assert payload["responsibility_id"] == "INIT-001"
    assert payload["action_authorized"] is False
    assert payload["semantic_truth_established"] is False

    register_path = tmp_path / ".sensemaking" / "register" / "developmental-responsibilities.json"
    register_md = tmp_path / "docs" / "developmental-responsibilities.md"
    history_md = tmp_path / "docs" / "developmental-history.md"
    brief_md = tmp_path / "docs" / "development-brief.md"
    for path in (register_path, register_md, history_md, brief_md):
        assert path.exists(), f"missing expected continuity file: {path}"

    brief_text = brief_md.read_text(encoding="utf-8")
    assert "<!-- sensemaking:continuation -->" in brief_text
    assert "<!-- /sensemaking:continuation -->" in brief_text
    assert "INIT-001" in brief_text

    # Immediately passes render --check, query, and impact with zero manual edits
    check_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-render",
            "--register",
            str(register_path),
            "--output",
            str(register_md),
            "--history-output",
            str(history_md),
            "--check",
            "--json",
        ],
    )
    assert check_res.exit_code == 0, check_res.output
    assert json.loads(check_res.output)["code"] == "SEMANTIC_RESPONSIBILITY_PROJECTION_CHECKED"

    query_res = runner.invoke(
        cli,
        ["semantic", "responsibility-query", "--register", str(register_path), "--json"],
    )
    assert query_res.exit_code == 0, query_res.output
    query_payload = json.loads(query_res.output)
    assert query_payload["total_count"] == 1
    assert query_payload["responsibilities"][0]["lifecycle_state"] == "proposed"

    impact_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-impact",
            "--register",
            str(register_path),
            "--id",
            "INIT-001",
            "--json",
        ],
    )
    assert impact_res.exit_code == 0, impact_res.output
    assert json.loads(impact_res.output)["code"] == "SEMANTIC_RESPONSIBILITY_IMPACT_TRACED"


def test_continuity_init_refuses_overwrite_without_force(tmp_path: Path) -> None:
    runner = CliRunner()
    first = runner.invoke(cli, ["semantic", "continuity-init", "--repo", str(tmp_path)])
    assert first.exit_code == 0, first.output

    second = runner.invoke(cli, ["semantic", "continuity-init", "--repo", str(tmp_path)])
    assert second.exit_code != 0
    assert "--force" in second.output

    forced = runner.invoke(
        cli,
        [
            "semantic",
            "continuity-init",
            "--repo",
            str(tmp_path),
            "--repository",
            "acme/widget",
            "--program",
            "Widget v1",
            "--responsibility-id",
            "WGT-001",
            "--title",
            "Ship widget export",
            "--outcome",
            "Users can export widgets cleanly.",
            "--force",
            "--json",
        ],
    )
    assert forced.exit_code == 0, forced.output
    payload = json.loads(forced.output)
    assert payload["repository"] == "acme/widget"
    assert payload["program"] == "Widget v1"
    assert payload["responsibility_id"] == "WGT-001"


def test_continuity_init_rejects_invalid_id_without_writing_files(tmp_path: Path) -> None:
    runner = CliRunner()
    res = runner.invoke(
        cli,
        [
            "semantic",
            "continuity-init",
            "--repo",
            str(tmp_path),
            "--responsibility-id",
            "bad-id",
        ],
    )
    assert res.exit_code != 0
    assert "invalid responsibility id" in res.output
    assert not (tmp_path / ".sensemaking").exists()
    assert not (tmp_path / "docs").exists()
