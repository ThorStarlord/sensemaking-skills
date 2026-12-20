"""Installed Skills and the running CLI must come from the same revision."""
from __future__ import annotations

import json

from click.testing import CliRunner

from sensemaking_skills.cli import cli


import pytest


@pytest.mark.parametrize("profile", ["entrypoint", "full"])
def test_skill_compat_detects_revision_skew(tmp_path, profile):
    root = tmp_path / "skills"
    runner = CliRunner()
    setup = runner.invoke(cli, ["setup-skills", "--target", "custom", "--skills-dir", str(root),
                                "--profile", profile])
    assert setup.exit_code == 0, setup.output
    args = ["skill-compat", "--target", "custom", "--skills-dir", str(root), "--json"]
    ok = runner.invoke(cli, args)
    assert ok.exit_code == 0, ok.output
    assert json.loads(ok.output)["compatible"] is True

    # Simulate Skills written by a different CLI revision.
    skill = root / "using-sensemaking" / "SKILL.md"
    skill.write_text(skill.read_text(encoding="utf-8") + "\nnewer instruction\n", encoding="utf-8")
    skewed = runner.invoke(cli, args)
    assert skewed.exit_code == 1
    assert '"state": "skewed"' in skewed.output
    assert "setup-skills --target custom --scope user" in skewed.output
    assert "--update" in skewed.output


def test_skill_compat_reports_missing_skill(tmp_path):
    root = tmp_path / "empty"
    root.mkdir()
    result = CliRunner().invoke(cli, ["skill-compat", "--target", "custom", "--skills-dir", str(root)])
    assert result.exit_code == 1
    assert "MISSING: using-sensemaking" in result.output
