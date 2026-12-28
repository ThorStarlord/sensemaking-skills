import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

import main


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.before = Path(self.tmp.name) / "before"
        self.after = Path(self.tmp.name) / "after"
        self.before.mkdir()
        self.after.mkdir()

    def put(self, root, name, text):
        p = root / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def test_removed_keyword_and_downstream_without_hit(self):
        path = "chapter_01/scene_01/expression.md"
        later = "chapter_01/scene_02/expression.md"
        self.put(self.before, path, "She hid the ledger.\n")
        self.put(self.after, path, "She burned the papers.\n")
        for root in (self.before, self.after):
            self.put(root, later, "He opens the drawer and finds it.\n")
        result = main.compare(self.before, self.after, "ledger")
        change = result["changed_files"][0]
        self.assertEqual(change["hunks"][0]["before"][0]["text"], "She hid the ledger.")
        self.assertEqual(
            change["hunks"][0]["after"][0]["text"], "She burned the papers."
        )
        self.assertEqual(result["after_literal_hits"], [])
        self.assertEqual(result["later_scene_review"][0]["path"], later)
        self.assertEqual(result["later_scene_review"][0]["term_lines"], [])
        self.assertEqual(
            result["later_scene_review"][0]["lines"][0]["text"],
            "He opens the drawer and finds it.",
        )

    def test_added_removed_and_unchanged(self):
        self.put(self.before, "old.md", "ledger")
        self.put(self.after, "new.md", "LEDGER")
        for root in (self.before, self.after):
            self.put(root, "same.md", "same")
        result = main.compare(self.before, self.after, "ledger")
        self.assertEqual(
            [x["state"] for x in result["changed_files"]], ["added", "removed"]
        )
        self.assertEqual(result["after_literal_hits"][0]["lines"][0]["line"], 1)
        self.assertEqual(result["later_scene_review"], [])

    def test_unreadable_and_invalid_term(self):
        (self.before / "bad.md").write_text("ledger")
        (self.after / "bad.md").write_bytes(b"\xff")
        result = main.compare(self.before, self.after, "ledger")
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["changed_files"], [])
        self.assertEqual(result["warnings"][0]["snapshot"], "after")
        with self.assertRaises(ValueError):
            main.compare(self.before, self.after, " ")

    def test_cli(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main.main([str(self.before), str(self.after), "--term", "ledger"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out.getvalue())["changed_files"], [])


if __name__ == "__main__":
    unittest.main()
