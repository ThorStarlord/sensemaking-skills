import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from resume import Store
from sensemaking_skills.semantic_architecture.responsibility_register import (
    build_starter_register,
)


class ResumeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = Store(Path(self.tmp.name) / "register.db")
        self.store.initialize(build_starter_register("trial"))
        self.request = dict(
            responsibility_id="INIT-001",
            transition_id="TR-001",
            expected_state="proposed",
            resulting_state="authorized",
            reason="test",
            evidence="test",
            authority="test",
        )

    def test_lost_ack_and_reissued_receipt(self):
        first = self.store.transition(
            "intent-1", **self.request
        )  # pretend reply is lost
        self.assertEqual(
            first, Store(self.store.path).transition("intent-1", **self.request)
        )
        self.assertEqual(len(self.store.read()["transitions"]), 1)
        self.assertIn("TR-001", self.store.projections()[1])

    def test_iterator_links_match_receipt(self):
        links = ["INIT-002"]
        self.store.transition("intent", **self.request, successor_links=iter(links))
        self.assertEqual(self.store.read()["transitions"][0]["successor_links"], links)
        self.store.transition("intent", **self.request, successor_links=links)
        self.assertEqual(len(self.store.read()["transitions"]), 1)

    def test_collision_and_distinct_intent(self):
        self.store.transition("intent-1", **self.request)
        with self.assertRaises(ValueError):
            self.store.transition("intent-1", **dict(self.request, reason="different"))
        with self.assertRaises(ValueError):
            self.store.transition("intent-2", **self.request)
        self.store.transition(
            "intent-2",
            **dict(
                self.request,
                transition_id="TR-002",
                expected_state="authorized",
                resulting_state="in_progress",
            ),
        )
        self.assertEqual(len(self.store.read()["transitions"]), 2)

    def test_concurrent_duplicate(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(
                pool.map(
                    lambda _: self.store.transition("intent-1", **self.request),
                    range(16),
                )
            )
        self.assertTrue(all(x == results[0] for x in results))
        self.assertEqual(len(self.store.read()["transitions"]), 1)

    def test_invalid_does_not_persist(self):
        with self.assertRaises(ValueError):
            self.store.transition("intent-1", **dict(self.request, authority=""))
        self.assertEqual(self.store.read()["transitions"], [])
        self.store.transition("intent-1", **self.request)


if __name__ == "__main__":
    unittest.main()
