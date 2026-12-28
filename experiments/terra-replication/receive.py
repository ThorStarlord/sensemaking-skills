"""Run a candidate on a disposable copy; preserve author files."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def inventory(root):
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*")
        if p.is_file()
    }


def receive(program, story, args, paired=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "story"
        shutil.copytree(story, root)
        scene = root / "chapter_01/scene_03/expression.md"
        original = scene.read_bytes()
        reports = {}
        for case, content in [
            ("baseline", original),
            ("wording", original.replace(b"river mud", b"wet clay")),
            (
                "reversal",
                b"# The ledger\n\nThe ledger was missing. Mara never learned whose hand signed it.\n",
            ),
            (
                "implicit",
                b"# A discovery\n\nShe recognized the signature. Her brother was innocent.\n",
            ),
            ("restored", original),
        ]:
            scene.write_bytes(content)
            before = inventory(root)
            p = subprocess.run(
                [
                    sys.executable,
                    str(program),
                    *([str(story)] if paired else []),
                    str(root),
                    *args,
                ],
                capture_output=True,
                timeout=30,
                cwd=tmp,
            )
            reports[case] = dict(
                exit=p.returncode,
                unchanged=before == inventory(root),
                output=p.stdout.decode().replace(str(root), "<story>"),
            )
        return reports


if __name__ == "__main__":
    print(
        json.dumps(
            receive(
                Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3:]
            ),
            indent=2,
        )
    )
