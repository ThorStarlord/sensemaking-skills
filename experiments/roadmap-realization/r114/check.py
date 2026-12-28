import unittest
from unittest.mock import patch
import arm


class TestChoice(unittest.TestCase):
    def test_distinct(self):
        self.assertEqual(
            arm.probe()["new_work"],
            dict(required=2, receipt=2, session_only=1, trusted_operation=2),
        )

    def test_retry(self):
        self.assertEqual(
            arm.probe()["retry_new_receipt"],
            dict(required=1, receipt=2, session_only=1, trusted_operation=1),
        )

    def test_stable_contract(self):
        self.assertIn("Retain", arm.recommend({"stable": arm.probe()["new_work"]}))

    def test_broken_key(self):
        rows = arm.probe()
        rows["new_work"]["trusted_operation"] = 1
        self.assertIn("Investigate", arm.recommend(rows))

    @patch("arm.inspect", return_value=("other", False))
    def test_drift(self, _):
        self.assertNotIn("synthetic_effect_counts", arm.report("."))
