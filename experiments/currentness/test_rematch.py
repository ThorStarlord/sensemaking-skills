import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from authoring import drafts


class Rematch(unittest.TestCase):
    def test_comparison(self):
        source = """
export const PLAYTEST_PARAMETER = 'trial'
export function offerPlaytestSnapshot(fn, page) {
  if (!page.location.search) return () => {}
  const board = page.__OHMYGAME_PLAYTEST__
  board.snapshot = fn
  let closed = false
  return () => {
    GUARD
    delete board.snapshot
  }
}
"""
        old = source.replace("GUARD", "")
        new = source.replace("GUARD", "if (closed) return; closed = true;")
        with patch(
            "rematch.git",
            side_effect=[
                s.encode()
                for s in (
                    "a",
                    "b",
                    old,
                    new,
                    "__OHMYGAME_PLAYTEST__",
                    "b",
                    "b",
                    new,
                    new,
                )
            ],
        ):
            (trial,) = drafts("a", "sdk/playtest.ts", "check.ts")
            self.assertEqual(list(drafts("b", "sdk/playtest.ts", "check.ts")), [])
        with tempfile.TemporaryDirectory() as folder:
            for sdk, passes in [(old, False), (new, True)]:
                Path(folder, "playtest.ts").write_text(sdk)
                result = subprocess.run(
                    ["node", "--input-type=module"],
                    cwd=folder,
                    input=trial,
                    text=True,
                    capture_output=True,
                )
                self.assertIn("delayed:", result.stdout, result.stderr)
                self.assertEqual(result.returncode == 0, passes, result.stderr)
