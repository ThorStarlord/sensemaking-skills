"""Experimental preflight for disposable workspaces. Inspection may recover writes."""

import argparse
import unittest
from pathlib import Path
from unittest.mock import patch

import click
from click.testing import CliRunner

import campaign_return as fixture
from sensemaking_skills.campaign_decision_cli import (
    CampaignService,
    _generated_transition_id,
    register_campaign_decision_commands,
)
from sensemaking_skills.campaigns import CampaignLineageService


def preflight(root, campaign, key=None):
    lineage = CampaignLineageService(root).inspect()
    if campaign != lineage.campaign_id:
        return "wrong campaign"
    if key is None:
        key = _generated_transition_id(CampaignService(root).resume_for_transition())
    finding = fixture.classify(lineage, campaign, key)
    if lineage.orphan_intent_refs:
        return f"{key}: {finding}. Reconcile prepared evidence before closure."
    return f"{key}: {finding}"


class CallerTest(unittest.TestCase):
    setUp = fixture.ReturnTest.setUp

    def test_fresh(self):
        self.assertNotIn("Reconcile prepared", preflight(self.root, "CMP-RETURN"))

    def invoke(self, terminal):
        # Use a fresh command group and the actual close callback each time.
        group = click.Group()

        def fail(exc, **kwargs):
            raise exc

        register_campaign_decision_commands(
            group,
            emit_error=fail,
            status_payload=lambda snapshot: {},
            json_echo=click.echo,
            echo_status=click.echo,
        )
        return CliRunner().invoke(
            group,
            [
                "close",
                "--workspace",
                str(self.root),
                "--terminal-state",
                terminal,
                "--decision",
                "review completed",
                "--evidence",
                "evidence/result.md",
                "--json",
            ],
        )

    def test_changed_outcome(self):
        with patch.object(
            CampaignService, "record_transition", side_effect=TimeoutError
        ):
            first = self.invoke("qualified_pr_ready")
        self.assertIsInstance(first.exception, TimeoutError)
        self.assertIn(
            "TR-AUTO-0001: evidence prepared", preflight(self.root, "CMP-RETURN")
        )
        self.assertIn(
            "Reconcile prepared", preflight(self.root, "CMP-RETURN", "TR-NEW")
        )
        self.assertEqual(preflight(self.root, "CMP-OTHER"), "wrong campaign")
        # Ignore the warning only as a sandbox control.
        second = self.invoke("external_blocker")
        self.assertEqual(second.exit_code, 0, repr(second.exception))
        snapshot = CampaignService(self.root).resume_for_transition()
        self.assertEqual(snapshot.transitions[0].id, "TR-AUTO-0001")
        self.assertEqual(snapshot.state.terminal_state.value, "external_blocker")
        self.assertIn(
            "committed ID", preflight(self.root, "CMP-RETURN", "TR-AUTO-0001")
        )
        self.assertIn("TR-AUTO-0002: unknown", preflight(self.root, "CMP-RETURN"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("campaign")
    parser.add_argument("--key")
    args = parser.parse_args()
    print(preflight(args.workspace, args.campaign, args.key))
