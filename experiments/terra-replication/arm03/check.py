import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from main import search


class EvidenceTests(unittest.TestCase):
    def test_matches_paths_lines_and_does_not_mutate(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "chapter_01" / "scene_01"
            p.mkdir(parents=True)
            f = p / "expression.md"
            f.write_text("First\nA Beacon is lit.\n", encoding="utf-8")
            before = f.read_bytes()
            a = search(d, "beacon")
            self.assertEqual(a, search(d, "beacon"))
            self.assertEqual(
                a["matches"],
                [
                    {
                        "path": "chapter_01/scene_01/expression.md",
                        "line": 2,
                        "text": "A Beacon is lit.",
                    }
                ],
            )
            self.assertEqual(f.read_bytes(), before)
            self.assertEqual(search(d, "absent")["matches"], [])

    def test_bad_yaml_is_reported_and_still_searched(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "chapter_01" / "scene_01"
            p.mkdir(parents=True)
            (p / "realization.yaml").write_text("beacon: [\n", encoding="utf-8")
            result = search(d, "beacon")
            self.assertEqual(result["status"], "partial")
            self.assertEqual(len(result["matches"]), 1)
            self.assertTrue(result["warnings"])

    def test_missing_and_blank_are_errors(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                search(d, "  ")
            with self.assertRaises(ValueError):
                search(Path(d) / "missing", "x")

    def test_cli_json(self):
        with tempfile.TemporaryDirectory() as d:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(Path(__file__).with_name("main.py")),
                    d,
                    "--term",
                    "x",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout)["files_discovered"], 0)


if __name__ == "__main__":
    unittest.main()
