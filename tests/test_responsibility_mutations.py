"""Tests for schema-validated responsibility register mutation CLI commands."""
from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def test_cold_start_then_add_and_transition_without_manual_json(tmp_path: Path) -> None:
    runner = CliRunner()
    init_res = runner.invoke(
        cli,
        ["semantic", "continuity-init", "--repo", str(tmp_path), "--json"],
    )
    assert init_res.exit_code == 0, init_res.output

    register_path = tmp_path / ".sensemaking" / "register" / "developmental-responsibilities.json"
    register_md = tmp_path / "docs" / "developmental-responsibilities.md"
    history_md = tmp_path / "docs" / "developmental-history.md"

    # Record first lifecycle transition on INIT-001 (auto-generates TR-001)
    tr1_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-transition",
            "--register",
            str(register_path),
            "--output",
            str(register_md),
            "--history-output",
            str(history_md),
            "--id",
            "INIT-001",
            "--to-state",
            "in_progress",
            "--reason",
            "Started implementing initial beneficiary outcome.",
            "--evidence",
            "Initial prototype commit and unit test.",
            "--authority",
            "Delegated development session (no owner ratification claimed)",
            "--successor-link",
            "src/app.py",
            "--json",
        ],
    )
    assert tr1_res.exit_code == 0, tr1_res.output
    tr1 = json.loads(tr1_res.output)
    assert tr1["code"] == "SEMANTIC_RESPONSIBILITY_TRANSITION_RECORDED"
    assert tr1["transition_id"] == "TR-001"
    assert tr1["prior_state"] == "proposed"
    assert tr1["resulting_state"] == "in_progress"
    assert tr1["action_authorized"] is False
    assert tr1["semantic_truth_established"] is False

    # Add a second responsibility without hand-editing JSON
    add_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-add",
            "--register",
            str(register_path),
            "--output",
            str(register_md),
            "--history-output",
            str(history_md),
            "--id",
            "INIT-002",
            "--title",
            "Add export verification",
            "--outcome",
            "Exports are verified before release.",
            "--priority",
            "P1",
            "--dependency",
            "INIT-001",
            "--json",
        ],
    )
    assert add_res.exit_code == 0, add_res.output
    added = json.loads(add_res.output)
    assert added["code"] == "SEMANTIC_RESPONSIBILITY_ADDED"
    assert added["responsibility_id"] == "INIT-002"
    assert added["lifecycle_state"] == "proposed"
    assert added["responsibility_count"] == 2
    assert added["action_authorized"] is False
    assert added["semantic_truth_established"] is False

    # Record a second transition (auto-generates TR-002)
    tr2_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-transition",
            "--register",
            str(register_path),
            "--output",
            str(register_md),
            "--history-output",
            str(history_md),
            "--id",
            "INIT-001",
            "--to-state",
            "exercised",
            "--reason",
            "Exercised initial outcome end-to-end.",
            "--evidence",
            "pytest -q passed.",
            "--authority",
            "Delegated development session (held below fulfilled)",
            "--evidence-and-limits",
            "Exercised locally; pending external user observation.",
            "--json",
        ],
    )
    assert tr2_res.exit_code == 0, tr2_res.output
    tr2 = json.loads(tr2_res.output)
    assert tr2["transition_id"] == "TR-002"
    assert tr2["prior_state"] == "in_progress"
    assert tr2["resulting_state"] == "exercised"

    # Projections must immediately pass --check with zero manual render step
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

    # Verify rendered markdown contains both responsibilities and transitions
    assert "INIT-002" in register_md.read_text(encoding="utf-8")
    history_text = history_md.read_text(encoding="utf-8")
    assert "TR-001" in history_text
    assert "TR-002" in history_text


def test_mutation_commands_fail_closed_on_invalid_inputs(tmp_path: Path) -> None:
    runner = CliRunner()
    assert runner.invoke(cli, ["semantic", "continuity-init", "--repo", str(tmp_path)]).exit_code == 0

    register_path = tmp_path / ".sensemaking" / "register" / "developmental-responsibilities.json"
    register_md = tmp_path / "docs" / "developmental-responsibilities.md"
    history_md = tmp_path / "docs" / "developmental-history.md"
    before_bytes = register_path.read_text(encoding="utf-8")

    # Unknown responsibility ID
    unknown_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-transition",
            "--register",
            str(register_path),
            "--output",
            str(register_md),
            "--history-output",
            str(history_md),
            "--id",
            "NOPE-999",
            "--to-state",
            "in_progress",
            "--reason",
            "Test",
            "--evidence",
            "Test",
            "--authority",
            "Test",
        ],
    )
    assert unknown_res.exit_code != 0
    assert "unknown responsibility_id" in unknown_res.output

    # Invalid lifecycle state
    bad_state_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-transition",
            "--register",
            str(register_path),
            "--output",
            str(register_md),
            "--history-output",
            str(history_md),
            "--id",
            "INIT-001",
            "--to-state",
            "shipped_forever",
            "--reason",
            "Test",
            "--evidence",
            "Test",
            "--authority",
            "Test",
        ],
    )
    assert bad_state_res.exit_code != 0
    assert "invalid lifecycle_state" in bad_state_res.output

    # Missing required --authority (zero fabricated authority)
    missing_auth_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-transition",
            "--register",
            str(register_path),
            "--id",
            "INIT-001",
            "--to-state",
            "in_progress",
            "--reason",
            "Test",
            "--evidence",
            "Test",
        ],
    )
    assert missing_auth_res.exit_code != 0
    assert "--authority" in missing_auth_res.output

    # Duplicate responsibility ID
    dup_res = runner.invoke(
        cli,
        [
            "semantic",
            "responsibility-add",
            "--register",
            str(register_path),
            "--output",
            str(register_md),
            "--history-output",
            str(history_md),
            "--id",
            "INIT-001",
            "--title",
            "Duplicate",
            "--outcome",
            "Should fail.",
        ],
    )
    assert dup_res.exit_code != 0
    assert "duplicate responsibility id" in dup_res.output

    # Register file remained untouched after all failed mutations
    assert register_path.read_text(encoding="utf-8") == before_bytes
