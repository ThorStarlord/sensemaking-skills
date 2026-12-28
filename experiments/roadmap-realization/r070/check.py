import unittest
import arm


def ballot(last):
    return {
        str(i): dict(key="SSSSSBBBBB", picks=p)
        for i, p in enumerate([[1, 2, 6], [3, 4, 7], last])
    }


class Decision(unittest.TestCase):
    def setUp(self):
        report = "Both successors made the same decisions"
        digest = arm.hashlib.sha256(report.encode()).hexdigest()
        row = dict(
            queries=["iris"],
            passed=True,
            effects=["iris", "jade"],
            snapshots={"iris-peer.json": "Export pending"},
        )
        self.actions = {k: row.copy() for k in ["base", "a", "b", "c", "d"]}
        self.files = {
            arm.ROAD: "## Active development-roadmap record\n- Statement: GDA-006 tie changed receipt identities\n"
            + digest,
            arm.REPORT: report,
            arm.GAME: "Overall verdict: Functional tie",
            "README.md": "**Source version:** 1",
            "STATUS.md": "**Source version:** 2",
            "pyproject.toml": 'project.version="2"',
        }

    def run_case(self, votes=None):
        self.files[arm.ACTIONS] = arm.json.dumps(self.actions)
        return arm.decide(self.files.__getitem__, votes)

    def test_drift(self):
        self.assertEqual(self.run_case()["stale_or_missing"], {"README.md": ["1"]})
        self.files["README.md"] = self.files["STATUS.md"]
        self.assertFalse(self.run_case()["stale_or_missing"])

    def test_control(self):
        self.assertIn("blinded", self.run_case()["recommendation"])
        self.actions["base"]["passed"] = False
        self.assertIn("Review", self.run_case()["recommendation"])

    def test_threshold(self):
        self.assertIn("Study", self.run_case(ballot([6, 7, 8]))["recommendation"])
        self.assertIn("approval", self.run_case(ballot([1, 7, 8]))["recommendation"])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            self.run_case(ballot([1, 1, 8]))

    def test_changed_report(self):
        self.files[arm.REPORT] += " update"
        self.assertIn("Review", self.run_case()["recommendation"])


if __name__ == "__main__":
    unittest.main()
