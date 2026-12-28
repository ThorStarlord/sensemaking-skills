import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from main import scan


class EvidenceTests(unittest.TestCase):
    def test_occurrences_fingerprint_and_exclusions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scene.md").write_text(
                "Mara lights the beacon.\nBEACON dims.\n", encoding="utf-8"
            )
            (root / "reasoning").mkdir()
            (root / "reasoning" / "report.md").write_text("beacon", encoding="utf-8")
            report = scan(root, ["beacon", "Mara"])
            self.assertEqual([f["path"] for f in report["files"]], ["scene.md"])
            self.assertEqual([m["line"] for m in report["files"][0]["matches"]], [1, 2])
            self.assertEqual(
                report["files"][0]["matches"][0]["terms"], ["beacon", "Mara"]
            )
            self.assertEqual(len(report["files"][0]["sha256"]), 64)
            self.assertEqual(
                (root / "scene.md").read_text(),
                "Mara lights the beacon.\nBEACON dims.\n",
            )

    def test_no_match_is_not_a_claim_of_no_impact(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = scan(tmp, ["mercy"])
            self.assertEqual(report["files"], [])
            self.assertIn("not a dependency graph", report["limitations"])

    def test_read_failure_is_visible_and_cli_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "bad.md").write_bytes(b"\xff")
            result = subprocess.run(
                [sys.executable, "main.py", tmp, "--term", "x"],
                cwd=Path(__file__).parent,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["errors"][0]["path"], "bad.md")

    def test_rejects_empty_or_multiline_terms(self):
        with tempfile.TemporaryDirectory() as tmp:
            for term in ["", "x\ny"]:
                with self.assertRaises(ValueError):
                    scan(tmp, [term])


if __name__ == "__main__":
    unittest.main()
