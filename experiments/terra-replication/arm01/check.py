import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from main import inventory, main


class InventoryTests(unittest.TestCase):
    def test_shapes_hash_and_no_mutation(self):
        with tempfile.TemporaryDirectory() as tmp:
            scene = Path(tmp) / "chapter_01" / "scene_01"
            scene.mkdir(parents=True)
            source = scene / "realization.yaml"
            source.write_text(
                "scene_id: one\nevents:\n  - finds lamp\n", encoding="utf8"
            )
            expression = scene / "expression.md"
            expression.write_text("A light.", encoding="utf8")
            before = {p: p.read_bytes() for p in (source, expression)}
            result = inventory(tmp)
            self.assertEqual(result["scenes"][0]["metadata"]["events"], ["finds lamp"])
            self.assertEqual(len(result["scenes"][0]["sha256"]), 64)
            self.assertEqual(result["scenes"][0]["expression"]["bytes"], 8)
            self.assertEqual(before, {p: p.read_bytes() for p in before})
            source.write_text("participants: [Mara, Tomas]\n", encoding="utf8")
            self.assertNotEqual(
                result["scenes"][0]["sha256"], inventory(tmp)["scenes"][0]["sha256"]
            )

    def test_malformed_yaml_is_visible(self):
        with tempfile.TemporaryDirectory() as tmp:
            scene = Path(tmp) / "chapter_01" / "scene_01"
            scene.mkdir(parents=True)
            (scene / "realization.yaml").write_text("bad: [", encoding="utf8")
            result = inventory(tmp)
            self.assertEqual(result["scenes"], [])
            self.assertTrue(result["warnings"])

    def test_cli_and_missing_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main([tmp]), 0)
            self.assertEqual(json.loads(output.getvalue())["scenes"], [])
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(Path(tmp) / "missing")]), 2)

    def test_outside_symlink_is_not_read(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            tempfile.TemporaryDirectory() as outside,
        ):
            scene = Path(tmp) / "chapter_01" / "scene_01"
            scene.mkdir(parents=True)
            other = Path(outside) / "secret.yaml"
            other.write_text("secret: value", encoding="utf8")
            (scene / "realization.yaml").symlink_to(other)
            result = inventory(tmp)
            self.assertEqual(result["scenes"], [])
            self.assertIn("outside story", result["warnings"][0])


if __name__ == "__main__":
    unittest.main()
