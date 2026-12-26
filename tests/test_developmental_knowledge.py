"""Tests for Living Developmental Knowledge CLI and helpers (Wave 1)."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.developmental_knowledge import (
    append_knowledge_lesson,
)


def test_append_knowledge_lesson_creates_and_increments(tmp_path: Path) -> None:
    target = tmp_path / "docs" / "developmental-knowledge.md"
    first = append_knowledge_lesson(
        target,
        title="Cold-start init needs post-init mutations",
        status="active",
        prior_understanding="Init was the only cliff.",
        observed_surprise="First mutation stalled on JSON schema.",
        causal_explanation="Creation was easy; maintenance required internal schema knowledge.",
        newly_enabled="Uncoached multi-cycle adoption.",
        transferable_insight="Match maintenance ergonomics to creation ergonomics.",
        open_question="Does Cycle 3 succeed uncoached?",
        related_records="GDA-014, TR-026",
    )
    assert first["lesson_number"] == 1
    assert first["status"] == "active"
    assert first["action_authorized"] is False
    assert first["semantic_truth_established"] is False

    second = append_knowledge_lesson(
        target,
        title="Success can expire a strategy",
        status="delayed_observation",
        prior_understanding="Only contradictions reopen strategy.",
        observed_surprise="Stage 5 stayed stale after PRs succeeded.",
        causal_explanation="Hash sync != substantive convergence.",
        newly_enabled="Expiration-by-success checks in return bridge review.",
        transferable_insight="Check completion conditions after every clean success.",
        open_question="Does this prevent future drift?",
        related_records="stage:ad571523d9c1239db37f4e3b",
    )
    assert second["lesson_number"] == 2
    content = target.read_text(encoding="utf-8")
    assert "## Lesson 1 — Cold-start init needs post-init mutations" in content
    assert "## Lesson 2 — Success can expire a strategy" in content
    assert "- **Status:** `delayed_observation`" in content


def test_cli_knowledge_lesson_add_and_fail_closed(tmp_path: Path) -> None:
    target = tmp_path / "docs" / "developmental-knowledge.md"
    runner = CliRunner()
    res = runner.invoke(
        cli,
        [
            "semantic",
            "knowledge-lesson-add",
            "--path",
            str(target),
            "--title",
            "CLI lesson test",
            "--status",
            "revised",
            "--prior",
            "Old belief",
            "--observed",
            "Observed reality",
            "--causal",
            "Underlying mechanism",
            "--enabled",
            "New possibility",
            "--transferable",
            "Reusable rule",
            "--open-question",
            "What next?",
            "--related",
            "GDA-008",
            "--json",
        ],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_KNOWLEDGE_LESSON_ADDED"
    assert payload["lesson_number"] == 1
    assert payload["status"] == "revised"

    bad = runner.invoke(
        cli,
        [
            "semantic",
            "knowledge-lesson-add",
            "--path",
            str(target),
            "--title",
            "Invalid status",
            "--status",
            "made-up-status",
            "--prior",
            "a",
            "--observed",
            "b",
            "--causal",
            "c",
            "--enabled",
            "d",
            "--transferable",
            "e",
            "--open-question",
            "f",
            "--related",
            "g",
        ],
    )
    assert bad.exit_code != 0


def test_cli_knowledge_lesson_revise_preserves_prior_and_fails_closed(tmp_path: Path) -> None:
    target = tmp_path / "docs" / "developmental-knowledge.md"
    append_knowledge_lesson(
        target,
        title="Initial lesson",
        status="active",
        prior_understanding="Original prior belief",
        observed_surprise="Original observation",
        causal_explanation="Old causal model",
        newly_enabled="Old possibility",
        transferable_insight="Old rule",
        open_question="Old question?",
        related_records="GDA-008",
    )

    runner = CliRunner()
    res = runner.invoke(
        cli,
        [
            "semantic",
            "knowledge-lesson-revise",
            "--path",
            str(target),
            "--lesson",
            "1",
            "--status",
            "revised",
            "--revision-note",
            "Updated after Wave 3 evidence",
            "--causal",
            "Refined causal model",
            "--open-question",
            "Refined question?",
            "--json",
        ],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_KNOWLEDGE_LESSON_REVISED"
    assert payload["lesson_number"] == 1
    assert payload["status"] == "revised"

    content = target.read_text(encoding="utf-8")
    assert "- **Status:** `revised`" in content
    assert "- **Prior understanding:** Original prior belief" in content
    assert "- **Causal explanation:** Refined causal model" in content
    assert "- **Open question:** Refined question?" in content
    assert "- **Revision note:** Updated after Wave 3 evidence" in content

    missing = runner.invoke(
        cli,
        [
            "semantic",
            "knowledge-lesson-revise",
            "--path",
            str(target),
            "--lesson",
            "99",
            "--revision-note",
            "Should fail closed",
        ],
    )
    assert missing.exit_code != 0


def test_cli_knowledge_lesson_audit_tracks_delayed_observations(tmp_path: Path) -> None:
    target = tmp_path / "docs" / "developmental-knowledge.md"
    append_knowledge_lesson(
        target,
        title="Delayed check",
        status="delayed_observation",
        prior_understanding="Prior",
        observed_surprise="Observed",
        causal_explanation="Causal",
        newly_enabled="Enabled",
        transferable_insight="Transfer",
        open_question="Check in Cycle 5?",
        related_records="GDA-010",
    )
    runner = CliRunner()
    res = runner.invoke(
        cli,
        ["semantic", "knowledge-lesson-audit", "--path", str(target), "--json"],
    )
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["code"] == "SEMANTIC_KNOWLEDGE_LESSONS_AUDITED"
    assert payload["total_lessons"] == 1
    assert payload["counts_by_status"] == {"delayed_observation": 1}
    assert len(payload["delayed_observations"]) == 1
    assert payload["compression_advised"] is False


def test_compression_advised_excludes_superseded_lessons(tmp_path: Path) -> None:
    target = tmp_path / "docs" / "developmental-knowledge.md"
    for i in range(1, 11):
        append_knowledge_lesson(
            target,
            title=f"Lesson {i}",
            status="superseded" if i <= 3 else "active",
            prior_understanding="Prior",
            observed_surprise="Observed",
            causal_explanation="Causal",
            newly_enabled="Enabled",
            transferable_insight="Transfer",
            open_question="Open?",
            related_records="GDA-007",
        )
    runner = CliRunner()
    res = runner.invoke(cli, ["semantic", "knowledge-lesson-audit", "--path", str(target), "--json"])
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert payload["total_lessons"] == 10
    assert payload["counts_by_status"]["superseded"] == 3
    assert payload["counts_by_status"]["active"] == 7
    assert payload["compression_advised"] is False



