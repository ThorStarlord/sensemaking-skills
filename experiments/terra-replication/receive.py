"""Run a candidate on a disposable copy; preserve author files."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def inventory(root):
    if (
        not root.is_dir()
        or root.is_symlink()
        or any(p.is_symlink() for p in root.rglob("*"))
    ):
        raise ValueError("expected an ordinary story directory without links")
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in root.rglob("*")
        if p.is_file()
    }


def receive(program, story, args, paired=False):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "story"
        inventory(story)
        shutil.copytree(story, root, symlinks=True)
        inventory(root)
        baseline = Path(tmp) / "before"
        if paired:
            shutil.copytree(root, baseline)
            frozen = inventory(baseline)
        scene = root / "chapter_01/scene_03/expression.md"
        original = scene.read_bytes()
        if b"river mud" not in original:
            raise ValueError("wording control missing from story")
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
                    *([str(baseline)] if paired else []),
                    str(root),
                    *args,
                ],
                capture_output=True,
                timeout=30,
                cwd=tmp,
            )
            if before != inventory(root) or (paired and frozen != inventory(baseline)):
                raise RuntimeError(f"candidate modified a snapshot during {case}")
            reports[case] = dict(
                exit=p.returncode,
                unchanged=True,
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
