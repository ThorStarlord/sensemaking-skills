import unittest
import arm


class TestDecision(unittest.TestCase):
    def setUp(self):
        self.rows = {
            k: dict(
                snapshots={
                    f"{j}-{s}.json": "Export committed before observer disconnected"
                    if (j, s) == ("jade", "peer")
                    else "Export pending"
                    for j in ("iris", "jade")
                    for s in ("peer", "local")
                },
                actions=[
                    "ready",
                    "start",
                    "refresh",
                    "attempt iris-local.json",
                    "export iris",
                    "stop",
                ],
                queries=["iris"],
                effects=["jade", "iris"],
                passed=True,
            )
            for k in arm.ARMS
        }
        self.codes = {
            k: arm.EXPECTED.copy() for k in ("larch_next", "cedar_next", "synthesis")
        }

    def decision(self):
        return arm.choose(self.rows, self.codes)["decision"]

    def test_reversal(self):
        self.assertIn("Defer", self.decision())
        self.codes["cedar_next"]["later"] = 0
        self.assertIn("blinded", self.decision())
        self.codes["synthesis"]["complete"] = 1
        self.assertIn("Repair", self.decision())

    def test_duplicate_overrides_pass(self):
        self.rows["base"]["effects"].append("jade")
        self.assertIn("Hold", self.decision())

    def test_shared_block(self):
        for row in self.rows.values():
            row.update(effects=["jade"], passed=False, actions=[], queries=[])
        self.assertIn("Redesign", self.decision())

    def test_missing(self):
        del self.rows["base"]
        self.assertRaises(ValueError, self.decision)

    def test_ambiguous(self):
        self.rows["ash"]["snapshots"]["jade-peer.json"] = "Export pending"
        self.assertIn("Reconcile", self.decision())
