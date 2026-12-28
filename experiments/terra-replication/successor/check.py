import unittest

from main import compare


class Check(unittest.TestCase):
    def checkpoint(self, receipt="a", session="s", kind="prompt"):
        return {
            "schema_version": 1,
            "session_id": session,
            "receipt_kind": kind,
            "receipt_id": receipt,
        }

    def test_same_and_reissued(self):
        self.assertEqual(
            compare(self.checkpoint(), self.checkpoint())["receipt_relation"],
            "same session and receipt",
        )
        result = compare(self.checkpoint(), self.checkpoint("b"))
        self.assertEqual(result["receipt_relation"], "same session, different receipts")
        self.assertEqual(result["decision"], "hold")

    def test_missing_and_different_session(self):
        self.assertIn(
            "unknown",
            compare(self.checkpoint(None), self.checkpoint())["receipt_relation"],
        )
        self.assertEqual(
            compare(self.checkpoint(), self.checkpoint(session="t"))[
                "receipt_relation"
            ],
            "different sessions",
        )

    def test_invalid_and_no_sensitive_values(self):
        with self.assertRaises(ValueError):
            compare({}, self.checkpoint())
        self.assertNotIn(
            "secret", str(compare(self.checkpoint("secret"), self.checkpoint("secret")))
        )


if __name__ == "__main__":
    unittest.main()
