"""The human-facing Owner Decision & Roadmap Brief projection."""
from __future__ import annotations

import copy
import re

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.owner_brief import render_owner_brief

from test_forward_stage_projection import REPOSITORY, build_forward_chain, repo  # noqa: F401


def test_owner_brief_sections_options_and_cli(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    text = render_owner_brief(built["payload"])
    for heading in ("## 1. Upstream stage choices (Stages 1 -> 4)",
                    "## 2. All explored options (divergent exploration review)",
                    "## 3. Final development roadmap (Stage 5)",
                    "## 4. Independent critic objections and owner choice points"):
        assert heading in text
    # Every alternative appears with its meaning and revisit condition, in plain words.
    assert "Use a manual workflow only." in text
    assert "If guided workflow blocks expert control." in text
    assert "Select automatically without explicit review." in text
    assert "If author control is explicitly withdrawn." in text
    assert "Defer adaptive selection until later." in text
    assert 'Swap Option to "Product design manual"' in text
    assert "Adjust Priority" in text
    # No bare counts of persisted alternatives.
    assert not re.search(r"\d+ alternatives? (recorded|persisted)", text)
    # Record identities only appear as explained trace lines.
    for line in text.splitlines():
        if "stage:" in line:
            assert line.startswith("<sub>Traceable record:")
    assert render_owner_brief(built["payload"]) == text

    output = tmp_path / "owner-decision-brief.md"
    runner = CliRunner()
    args = ["semantic", "owner-brief-render", "--db", str(built["db"]),
            "--repository", REPOSITORY, "--target-ref", built["ref"], "--output", str(output)]
    assert runner.invoke(cli, args + ["--check"]).exit_code != 0
    result = runner.invoke(cli, args)
    assert result.exit_code == 0, result.output
    assert output.read_text(encoding="utf-8") == text
    assert runner.invoke(cli, args + ["--check"]).exit_code == 0


def test_owner_brief_requires_complete_context(repo, tmp_path):  # noqa: F811
    payload = copy.deepcopy(build_forward_chain(repo, tmp_path)["payload"])
    payload["truncated"] = True
    with pytest.raises(ValueError, match="complete continuity-context"):
        render_owner_brief(payload)
