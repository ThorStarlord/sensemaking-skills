"""Exercise real local campaign writes only in disposable workspaces."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from sensemaking_skills.campaign_semantics import CampaignState, TerminalState
from sensemaking_skills.campaigns import (
    CampaignDecisionService,
    CampaignLineageService,
    CampaignService,
    CloseDecision,
)


def classify(lineage, campaign, key):
    """Summarize an inspected result. Never authorize a replay."""
    if campaign != lineage.campaign_id:
        return "wrong campaign"
    for entry in lineage.transitions:
        if entry.transition_id == key:
            return "committed ID — compare recorded decision"
    if any(Path(ref).parent.name == key for ref in lineage.orphan_intent_refs):
        return "evidence prepared — verify original decision"
    return "unknown ID — reconcile before retry"


class ReturnTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "trial"
        CampaignService(self.root).initialize(
            CampaignState(
                campaign_id="CMP-RETURN",
                mission="test interrupted closure",
                status="active",
                current_state="initialized",
            )
        )
        (self.root / "evidence/result.md").write_text("local check passed")

    def close(self, message, interrupt=None):
        service = CampaignDecisionService(self.root)
        original = service.lifecycle.record_transition

        def write(**kwargs):
            if interrupt == "before":
                raise TimeoutError
            result = original(**kwargs)
            if interrupt == "after":
                raise TimeoutError
            return result

        with patch.object(service.lifecycle, "record_transition", write):
            return service.close(
                CloseDecision(
                    transition_id="TR-END",
                    to_state="qualified",
                    decision=message,
                    terminal_state=TerminalState.QUALIFIED_PR_READY,
                    evidence=("evidence/result.md",),
                )
            )

    def test_before(self):
        with self.assertRaises(TimeoutError):
            self.close("original rationale", "before")
        pending = CampaignLineageService(self.root).inspect()
        self.assertEqual(
            classify(pending, "CMP-RETURN", "TR-END"),
            "evidence prepared — verify original decision",
        )
        self.assertFalse(pending.transitions)
        # Deliberate counterexample in the sandbox, never a replay recommendation.
        result = self.close("different rationale")
        self.assertEqual(result.transitions[0].decision, "different rationale")
        committed = CampaignLineageService(self.root).inspect()
        self.assertEqual(
            (committed.transitions[0].receipt_ref,), pending.orphan_intent_refs
        )

    def test_after(self):
        with self.assertRaises(TimeoutError):
            self.close("original rationale", "after")
        result = CampaignLineageService(self.root).inspect()
        self.assertEqual(len(result.transitions), 1)
        self.assertEqual(
            classify(result, "CMP-RETURN", "TR-END"),
            "committed ID — compare recorded decision",
        )
        self.assertEqual(
            classify(result, "CMP-RETURN", "TR-NEW"),
            "unknown ID — reconcile before retry",
        )
        self.assertEqual(classify(result, "OTHER", "TR-END"), "wrong campaign")


if __name__ == "__main__":
    unittest.main()
