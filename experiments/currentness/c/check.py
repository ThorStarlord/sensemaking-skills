import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from sensemaking_skills.semantic_architecture.responsibility_register import (
    build_starter_register,
    load_register,
    render_responsibility_history,
)
from resume import resume


class Recovery(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        d = Path(self.tmp.name)
        self.r = d / "register.json"
        self.p = d / "view.md"
        self.h = d / "history.md"
        self.r.write_text(json.dumps(build_starter_register("test")))
        self.kw = dict(
            transition_id="TR-001",
            responsibility_id="INIT-001",
            prior_state="proposed",
            resulting_state="authorized",
            reason="decision",
            evidence="record",
            authority="owner",
        )

    def call(self, **changes):
        return resume(self.r, self.p, self.h, **(self.kw | changes))

    def test_lost_ack_and_projection_repair(self):
        self.assertEqual(self.call()["status"], "applied")
        self.h.unlink()
        self.assertEqual(self.call()["status"], "already_applied")
        self.assertEqual(len(load_register(self.r)["transitions"]), 1)
        self.assertEqual(
            self.h.read_text(), render_responsibility_history(load_register(self.r))
        )

    def test_commit_then_projection_failure(self):
        import resume as module

        original = module._atomic

        def fail(path, content):
            if path == self.p.resolve():
                raise OSError("lost projection")
            return original(path, content)

        with patch("resume._atomic", side_effect=fail):
            with self.assertRaises(OSError):
                self.call()
        self.assertEqual(self.call()["status"], "already_applied")
        self.assertEqual(len(load_register(self.r)["transitions"]), 1)

    def test_changed_authority_action_or_identity_rejected(self):
        self.call()
        before = self.r.read_bytes()
        for changes in (
            {"authority": "delegate"},
            {"resulting_state": "fulfilled"},
            {"transition_id": "TR-002"},
        ):
            with self.assertRaises(ValueError):
                self.call(**changes)
            self.assertEqual(self.r.read_bytes(), before)

    def test_distinct_later_action_and_old_retry(self):
        self.call()
        self.call(
            transition_id="TR-002",
            prior_state="authorized",
            resulting_state="in_progress",
        )
        self.assertEqual(self.call()["status"], "already_applied")
        self.assertEqual(len(load_register(self.r)["transitions"]), 2)

    def test_invalid_write_leaves_register_untouched(self):
        before = self.r.read_bytes()
        with self.assertRaises(ValueError):
            self.call(resulting_state="invalid")
        self.assertEqual(self.r.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
