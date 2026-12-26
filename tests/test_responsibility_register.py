"""Tests for the Living Developmental Responsibility Register and projections."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.responsibility_register import (
    load_register,
    render_responsibility_history,
    render_responsibility_register,
    validate_register,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
REPO_REGISTER = REPO_ROOT / ".sensemaking" / "register" / "developmental-responsibilities.json"
REPO_REGISTER_MD = REPO_ROOT / "docs" / "developmental-responsibilities.md"
REPO_HISTORY_MD = REPO_ROOT / "docs" / "developmental-history.md"


def _minimal_register() -> dict:
    return {
        "schema_version": 1,
        "repository": "example/repo",
        "program": "Test Program",
        "responsibilities": [
            {
                "id": "GDA-001",
                "title": "First commitment",
                "parent_program": "Test Program",
                "origin_authority": "Owner approval",
                "intended_accomplishment": "Deliver verifiable continuity.",
                "rationale": "Prevents lost commitments.",
                "priority": "P0",
                "lifecycle_state": "in_progress",
                "dependencies": [],
                "realization_strategy": "Build typed register.",
                "fulfillment_criteria": "Fresh agent recovers unfinished work.",
                "evidence_and_limits": "Unit tests only; no field use yet.",
                "reconsideration_conditions": "Simplify if notes suffice.",
                "related_responsibilities": [],
                "transition_refs": ["TR-001", "TR-002"],
            }
        ],
        "transitions": [
            {
                "id": "TR-001",
                "responsibility_id": "GDA-001",
                "prior_state": None,
                "resulting_state": "authorized",
                "reason": "Owner approved.",
                "evidence": "owner-decisions.md",
                "authority": "Owner",
                "successor_links": [],
            },
            {
                "id": "TR-002",
                "responsibility_id": "GDA-001",
                "prior_state": "authorized",
                "resulting_state": "in_progress",
                "reason": "Started implementation.",
                "evidence": "commit abc",
                "authority": "Authorized scope",
                "successor_links": [],
            },
        ],
    }


def test_validate_and_render_minimal_register() -> None:
    data = _minimal_register()
    assert validate_register(data) is data
    reg_md = render_responsibility_register(data)
    hist_md = render_responsibility_history(data)
    assert "`GDA-001`" in reg_md
    assert "**in_progress**" in reg_md
    assert "`TR-001`" in hist_md
    assert "`TR-002`" in hist_md


def test_broken_transition_chain_rejected() -> None:
    data = _minimal_register()
    data["transitions"][1]["prior_state"] = "proposed"
    with pytest.raises(ValueError, match="broken transition chain"):
        validate_register(data)


def test_lifecycle_state_mismatch_rejected() -> None:
    data = _minimal_register()
    data["responsibilities"][0]["lifecycle_state"] = "evaluated"
    with pytest.raises(ValueError, match="lifecycle_state mismatch"):
        validate_register(data)


def test_fulfilled_without_transition_rejected() -> None:
    data = _minimal_register()
    data["responsibilities"][0]["lifecycle_state"] = "fulfilled"
    data["responsibilities"][0]["transition_refs"] = []
    data["transitions"] = []
    with pytest.raises(ValueError, match="cannot be fulfilled without a recorded transition"):
        validate_register(data)


def test_orphan_transition_rejected() -> None:
    data = _minimal_register()
    data["responsibilities"][0]["transition_refs"] = ["TR-001"]
    data["responsibilities"][0]["lifecycle_state"] = "authorized"
    with pytest.raises(ValueError, match="unreferenced orphan transitions"):
        validate_register(data)


def test_cli_render_and_readonly_check(tmp_path: Path) -> None:
    reg_path = tmp_path / "register.json"
    out_md = tmp_path / "responsibilities.md"
    hist_md = tmp_path / "history.md"
    reg_path.write_text(json.dumps(_minimal_register(), indent=2), encoding="utf-8")

    runner = CliRunner()
    # --check fails before rendering without creating files (strict read-only)
    res_before = runner.invoke(
        cli,
        [
            "semantic", "responsibility-render",
            "--register", str(reg_path),
            "--output", str(out_md),
            "--history-output", str(hist_md),
            "--check",
        ],
    )
    assert res_before.exit_code != 0
    assert not out_md.exists()
    assert not hist_md.exists()

    # Render creates both projections
    res_render = runner.invoke(
        cli,
        [
            "semantic", "responsibility-render",
            "--register", str(reg_path),
            "--output", str(out_md),
            "--history-output", str(hist_md),
            "--json",
        ],
    )
    assert res_render.exit_code == 0, res_render.output
    payload = json.loads(res_render.output)
    assert payload["code"] == "SEMANTIC_RESPONSIBILITY_PROJECTION_RENDERED"
    assert payload["responsibility_count"] == 1
    assert payload["transition_count"] == 2

    # --check now passes
    res_check = runner.invoke(
        cli,
        [
            "semantic", "responsibility-render",
            "--register", str(reg_path),
            "--output", str(out_md),
            "--history-output", str(hist_md),
            "--check",
            "--json",
        ],
    )
    assert res_check.exit_code == 0, res_check.output
    assert json.loads(res_check.output)["code"] == "SEMANTIC_RESPONSIBILITY_PROJECTION_CHECKED"


def test_repo_register_and_projections_in_sync() -> None:
    data = load_register(REPO_REGISTER)
    ids = [r["id"] for r in data["responsibilities"]]
    assert ids == [f"GDA-{i:03d}" for i in range(1, 16)] + ["HIST-001", "HIST-002"]
    assert REPO_REGISTER_MD.read_text(encoding="utf-8") == render_responsibility_register(data)
    assert REPO_HISTORY_MD.read_text(encoding="utf-8") == render_responsibility_history(data)


def test_cli_responsibility_query() -> None:
    runner = CliRunner()
    res = runner.invoke(
        cli,
        [
            "semantic", "responsibility-query",
            "--register", str(REPO_REGISTER),
            "--state", "evaluated,in_progress,blocked",
            "--json",
        ],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_RESPONSIBILITY_QUERIED"
    assert payload["total_count"] == 17
    matched_ids = [r["id"] for r in payload["responsibilities"]]
    assert matched_ids == [
        "GDA-001", "GDA-002", "GDA-003", "GDA-004", "GDA-005",
        "GDA-006", "GDA-007", "GDA-009", "GDA-011", "GDA-012", "HIST-001", "HIST-002",
    ]
    assert payload["action_authorized"] is False
    assert payload["semantic_truth_established"] is False

    bad = runner.invoke(
        cli,
        ["semantic", "responsibility-query", "--register", str(REPO_REGISTER), "--state", "bogus"],
    )
    assert bad.exit_code != 0


def test_lifecycle_superseded_transformed_reopened_retired() -> None:
    """P1 #14: exercise superseded, transformed, reopened, and retired transitions."""
    base = _minimal_register()
    r1 = base["responsibilities"][0]
    r1["lifecycle_state"] = "reopened"
    r1["transition_refs"] = ["TR-001", "TR-002", "TR-003", "TR-004"]
    base["transitions"].extend([
        {
            "id": "TR-003",
            "responsibility_id": "GDA-001",
            "prior_state": "in_progress",
            "resulting_state": "transformed",
            "reason": "Scope transformed after discovering 3-surface drift.",
            "evidence": "PR #1453",
            "authority": "Authorized development",
            "successor_links": ["GDA-002"],
        },
        {
            "id": "TR-004",
            "responsibility_id": "GDA-001",
            "prior_state": "transformed",
            "resulting_state": "reopened",
            "reason": "Reopened to verify continuation under changed premises.",
            "evidence": "P1 #15 exercise",
            "authority": "Authorized development",
            "successor_links": [],
        },
    ])
    r2 = dict(r1, id="GDA-002", title="Superseded item", lifecycle_state="superseded", transition_refs=["TR-005"])
    r3 = dict(r1, id="GDA-003", title="Retired item", lifecycle_state="retired", transition_refs=["TR-006"])
    base["responsibilities"].extend([r2, r3])
    base["transitions"].extend([
        {
            "id": "TR-005",
            "responsibility_id": "GDA-002",
            "prior_state": None,
            "resulting_state": "superseded",
            "reason": "Superseded by unified 3-surface check.",
            "evidence": "PR #1453",
            "authority": "Owner decision",
            "successor_links": ["GDA-001"],
        },
        {
            "id": "TR-006",
            "responsibility_id": "GDA-003",
            "prior_state": None,
            "resulting_state": "retired",
            "reason": "Retired after ordinary notes proved equivalent.",
            "evidence": "P1 #15 negative finding",
            "authority": "Owner decision",
            "successor_links": [],
        },
    ])

    assert validate_register(base) is base
    reg_md = render_responsibility_register(base)
    hist_md = render_responsibility_history(base)
    for state in ("reopened", "superseded", "retired"):
        assert f"**{state}**" in reg_md
    assert "(`in_progress` -> `transformed`)" in hist_md
    assert "(`transformed` -> `reopened`)" in hist_md
    assert "(`initial` -> `superseded`)" in hist_md
    assert "(`initial` -> `retired`)" in hist_md


def test_cli_responsibility_impact_and_signal_classes() -> None:
    """GDA-003 + GDA-009: mechanical backward/forward impact trace and fail-closed unknown ID."""
    runner = CliRunner()
    # Trace GDA-001 on the live repo register (has linked stage/intent/adaptive records and dependents)
    res = runner.invoke(
        cli,
        [
            "semantic", "responsibility-impact",
            "--register", str(REPO_REGISTER),
            "--id", "GDA-001",
            "--json",
        ],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_RESPONSIBILITY_IMPACT_TRACED"
    assert payload["responsibility"]["id"] == "GDA-001"
    assert payload["action_authorized"] is False
    assert payload["semantic_truth_established"] is False
    downstream_ids = {d["id"] for d in payload["downstream_dependents"]}
    assert "GDA-002" in downstream_ids
    assert "GDA-003" in downstream_ids
    assert "GDA-009" in downstream_ids
    assert any(ref.startswith("stage:") for ref in payload["linked_continuity_records"])
    assert any(ref.startswith("intent:") for ref in payload["linked_continuity_records"])

    # Trace GDA-009 (has upstream dependencies GDA-001 and GDA-003)
    res9 = runner.invoke(
        cli,
        [
            "semantic", "responsibility-impact",
            "--register", str(REPO_REGISTER),
            "--id", "GDA-009",
            "--json",
        ],
    )
    assert res9.exit_code == 0, res9.output
    p9 = json.loads(res9.output)
    upstream_ids = [u["id"] for u in p9["upstream_dependencies"]]
    assert upstream_ids == ["GDA-001", "GDA-003"]

    # Unknown responsibility ID fails closed
    bad = runner.invoke(
        cli,
        ["semantic", "responsibility-impact", "--register", str(REPO_REGISTER), "--id", "NOPE-999"],
    )
    assert bad.exit_code != 0



