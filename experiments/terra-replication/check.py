import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from retry import exercise
from stage import preview


class Receiving(unittest.TestCase):
    def test_retry(self):
        self.assertEqual(exercise(False), ("TR-001", "TR-002", "TR-003", 3))
        first, retry, second, count = exercise(True)
        self.assertEqual((first, second, count), ("TR-901", "TR-902", 2))
        self.assertIn("duplicate transition id", retry)

    def test_earlier_and_later_change(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for c, n in [(1, 2), (1, 3), (1, 4), (1, 5), (2, 1)]:
                path = root / f"chapter_{c:02}/scene_{n:02}/expression.md"
                path.parent.mkdir(parents=True)
                path.write_text(f"ledger match {n}")
            report = preview(root)
            self.assertNotEqual(report["keep"], report["delay Mara and reader"])
            for rel in ["chapter_01/scene_02", "chapter_02/scene_01"]:
                before = preview(root)
                (root / rel / "expression.md").write_text("change")
                with self.assertRaisesRegex(ValueError, "stale"):
                    preview(root, before["fingerprint"])

    def test_paired_candidate_cannot_mutate_original(self):
        from receive import receive

        with TemporaryDirectory() as folder:
            root = Path(folder) / "source"
            scene = root / "chapter_01/scene_03/expression.md"
            scene.parent.mkdir(parents=True)
            scene.write_bytes(b"river mud")
            program = Path(folder) / "candidate.py"
            program.write_text(
                "import sys, pathlib\n(pathlib.Path(sys.argv[1]) / 'extra').touch()\n"
            )
            with self.assertRaisesRegex(RuntimeError, "modified"):
                receive(program, root, [], paired=True)
            self.assertFalse((root / "extra").exists())
            scene.write_bytes(b"other")
            with self.assertRaisesRegex(ValueError, "wording control"):
                receive(program, root, [])
