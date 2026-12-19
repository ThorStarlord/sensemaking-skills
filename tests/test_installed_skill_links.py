"""Relative Markdown links must resolve inside an actual external Skill install.

A link that only resolves inside the repository checkout (for example
``../../docs/x.md``) breaks once ``setup-skills`` copies the tree into a
harness root. Repository-only material is linked by absolute URL instead.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
LINK = re.compile(r"\]\(([^)\s]+)\)")
FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)


def _broken_links(root):
    broken = []
    for md in sorted(root.rglob("*.md")):
        for match in LINK.finditer(FENCE.sub("", md.read_text(encoding="utf-8", errors="replace"))):
            target = match.group(1).split("#", 1)[0]
            if not target or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", target):
                continue
            if not (md.parent / target).exists():
                broken.append(f"{md.relative_to(root).as_posix()} -> {target}")
    return broken


@pytest.mark.parametrize("profile", ["entrypoint", "full"])
def test_installed_skill_tree_links_resolve(tmp_path, profile):
    root = tmp_path / "skills"
    result = subprocess.run(
        [sys.executable, "-m", "sensemaking_skills.cli", "setup-skills", "--target", "custom",
         "--skills-dir", str(root), "--profile", profile],
        capture_output=True, text=True,
        env={**os.environ, "PYTHONPATH": str(SRC) + os.pathsep + os.environ.get("PYTHONPATH", "")},
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert (root / "using-sensemaking" / "SKILL.md").is_file()
    assert _broken_links(root) == []
