"""A receiving agent needs the authored decision contract, not just its label."""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import pytest
from click.testing import CliRunner

from sensemaking_skills.campaign_semantics import (
    CampaignState, Dependency, DependencyType, TerminalState, TransitionRecord, canonicalize,
)
from sensemaking_skills.campaign_semantics.io import load_campaign_state
from sensemaking_skills.campaigns import CampaignService
from sensemaking_skills.campaigns.bundle import CampaignBundleService
from sensemaking_skills.cli import cli


TEMPLATE = Path(__file__).resolve().parents[1] / "templates" / "campaign-state.yaml"


def _invoke(*args):
    result = CliRunner().invoke(cli, ["campaign", *map(str, args), "--json"])
    assert result.exit_code == 0, result.output
    return json.loads(result.output)


def _initialize(tmp_path, *, changed=False):
    state = load_campaign_state(TEMPLATE)
    if changed:
        # Mechanical countercase: identical compact labels and authority, but
        # different authored scope, completion conditions, and uncertainty.
        state = replace(
            state,
            active_responsibility=replace(
                state.active_responsibility,
                scope="inspection only; no candidate mutation",
                success_conditions=("source reviewed", "external blocker identified"),
                dependencies=(Dependency(DependencyType.AUTHORITY, "explicit promotion decision"),),
            ),
            active_uncertainty=replace(
                state.active_uncertainty,
                consequences={"yes": "report inspection evidence", "no": "escalate"},
            ),
        )
    workspace = tmp_path / ("changed" if changed else "original")
    CampaignService(workspace).initialize(state)
    return workspace, state


@pytest.mark.parametrize("profile", ["working", "audit"])
@pytest.mark.parametrize("transport", ["local", "bundle"])
def test_decision_contract_survives_receiving_projection(tmp_path, profile, transport):
    workspace, state = _initialize(tmp_path, changed=True)
    if transport == "bundle":
        bundle = tmp_path / "return.zip"
        CampaignBundleService(workspace).export(bundle)
        payload = _invoke("bundle-resume-context", "--bundle", bundle,
                          "--profile", profile, "--max-items", 1)
        assert payload["durable_import_performed"] is False
    else:
        payload = _invoke("resume-profile", "--workspace", workspace,
                          "--profile", profile, "--max-items", 1)
    assert payload["active_responsibility"] == canonicalize(state.active_responsibility)
    assert payload["active_uncertainty"] == canonicalize(state.active_uncertainty)
    assert payload["semantic_recommendation_included"] is False
    assert payload["semantic_truth_established"] is False


def test_same_orientation_different_decision_contract(tmp_path):
    a, original = _initialize(tmp_path)
    b, changed = _initialize(tmp_path, changed=True)
    minimal = [_invoke("resume-profile", "--workspace", w, "--profile", "minimal")
               for w in (a, b)]
    assert minimal[0]["active_responsibility"] == minimal[1]["active_responsibility"]
    assert minimal[0]["active_uncertainty"] == minimal[1]["active_uncertainty"]
    assert "scope" not in minimal[0]["active_responsibility"]
    assert "consequences" not in minimal[0]["active_uncertainty"]
    for workspace, state in ((a, original), (b, changed)):
        working = _invoke("resume-profile", "--workspace", workspace, "--profile", "working")
        full = _invoke("resume-context", "--workspace", workspace)
        for key in ("active_responsibility", "active_uncertainty"):
            assert working[key] == full[key] == canonicalize(getattr(state, key))
        compact = _invoke("resume-context", "--workspace", workspace, "--compact")
        assert compact["active_responsibility"] == minimal[0]["active_responsibility"]
        assert compact["active_uncertainty"] == minimal[0]["active_uncertainty"]


def test_blocked_resume_preserves_context_without_authorizing_continuation(tmp_path):
    workspace, state = _initialize(tmp_path)
    (workspace / ".transactions" / "invalid-entry!").write_text("invalid\n", encoding="utf-8")
    payload = _invoke("resume-profile", "--workspace", workspace, "--profile", "working")
    assert payload["orientation_only"] is True
    assert payload["continuation_safe"] is False
    assert payload["active_responsibility"] == canonicalize(state.active_responsibility)
    assert payload["active_uncertainty"] == canonicalize(state.active_uncertainty)
    assert payload["semantic_recommendation_included"] is False


def test_terminal_campaign_retains_absent_active_records(tmp_path):
    state = CampaignState(campaign_id="CMP-COMPLETE", mission="completed objective",
                          status="active", current_state="review")
    workspace = tmp_path / "terminal"
    service = CampaignService(workspace)
    service.initialize(state)
    service.record_transition(
        new_state=replace(state, status="terminal", current_state="done",
                          terminal_state=TerminalState.GOAL_ACHIEVED),
        transition=TransitionRecord(id="T-DONE", from_state="review", to_state="done",
                                    evidence=(), decision="objective complete",
                                    terminal_state=TerminalState.GOAL_ACHIEVED),
    )
    for profile in ("minimal", "working", "audit"):
        payload = _invoke("resume-profile", "--workspace", workspace, "--profile", profile)
        assert payload["active_responsibility"] is None
        assert payload["active_uncertainty"] is None
        assert payload["terminal_state"] == "goal_achieved"


def test_fresh_context_navigation_requests_decision_bearing_profile():
    payload = _invoke("workflow", "show", "fresh-context")
    assert payload["steps"][0] == {
        "id": "resume", "surface": "campaign resume-profile --profile working",
        "decision_gate": False,
    }
    assert next(step for step in payload["steps"] if step["id"] == "interpret")["decision_gate"]
    assert not payload["authority_granted"] and not payload["steps_executed"]
