"""Literal source identities at the returning-agent handoff boundary."""
import hashlib
import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.continuity_revision import compare_selected_knowledge, compare_selected_receipts
from sensemaking_skills.reentry_context import _project, selected_committed_claims
from sensemaking_skills.semantic_architecture.source_access import commit_ancestry_status

PACK = ".sensemaking/knowledge/lesson.json"
ADDRESS = PACK + "#lesson:continuity"
RECEIPT = ".sensemaking/receipts/2026-12-08-return.session.yaml"


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def write_pack(root, statement):
    path = root / PACK
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"schema_version": 1, "claims": [{
        "id": "lesson:continuity", "kind": "lesson", "statement": statement,
        "authority_kind": "document", "authority_ref": "README.md",
        "evidence_refs": ["file:README.md"],
    }], "relations": []}), encoding="utf-8")
    return path


@pytest.fixture
def repository(tmp_path):
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Reentry Test")
    git(root, "config", "user.email", "reentry@example.invalid")
    (root / "README.md").write_text("# Original evidence\n", encoding="utf-8")
    write_pack(root, "Original lesson")
    git(root, "add", ".")
    git(root, "commit", "-qm", "base")
    base = git(root, "rev-parse", "HEAD")
    receipt = root / RECEIPT
    receipt.parent.mkdir(parents=True)
    receipt.write_text("original receipt bytes\n", encoding="utf-8")
    write_pack(root, "Developed lesson")
    (root / "README.md").write_text("# Developed evidence\n", encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-qm", "target")
    target = git(root, "rev-parse", "HEAD")
    write_pack(root, "Substituted lesson")
    receipt.write_text("substituted receipt bytes\n", encoding="utf-8")
    (root / "README.md").write_text("# Original evidence\n", encoding="utf-8")
    git(root, "add", ".")
    git(root, "commit", "-qm", "substitute")
    substitute = git(root, "rev-parse", "HEAD")
    git(root, "reset", "--hard", target)
    return root, base, target, substitute


def handoff(root, tmp_path, *flags):
    skill = tmp_path / "using-sensemaking"
    skill.mkdir(exist_ok=True)
    (skill / "SKILL.md").write_text("---\nname: using-sensemaking\ndescription: test\n---\n", encoding="utf-8")
    return CliRunner().invoke(cli, ["handoff", "--repo", str(root), "--skill-path", str(skill),
        "--output", str(tmp_path / "out"), "--resume-claim", ADDRESS, "--json", *flags])


def test_handoff_claim_preserves_literal_commit_and_blob(repository, tmp_path):
    root, _, target, substitute = repository
    original = git(root, "rev-parse", f"{target}:{PACK}")
    substituted = git(root, "rev-parse", f"{substitute}:{PACK}")
    digest = hashlib.sha256((root / PACK).read_bytes()).hexdigest()
    git(root, "replace", target, substitute)
    git(root, "replace", original, substituted)
    write_pack(root, "Uncommitted lesson")
    result = handoff(root, tmp_path)
    assert result.exit_code == 0, result.output
    record = json.loads(result.output)["continuity"]["selected_claims"][0]
    assert record["target_ref"] == target and record["git_blob"] == original
    assert record["sha256"] == digest and record["claim"]["statement"] == "Developed lesson"
    assert record["status"] == "PROJECTED" and not record["action_authorized"]
    assert (root / PACK).read_text().find("Uncommitted lesson") >= 0
    written = json.loads((tmp_path / "out/handoff.json").read_text())
    assert written["continuity"]["selected_claims"][0] == record
    assert ADDRESS in (tmp_path / "out/handoff.md").read_text()


def test_literal_receipt_and_claim_comparison_preserve_both_revisions(repository, monkeypatch):
    root, base, target, substitute = repository
    # Exercise the consumer of a projected receipt, not the canonical receipt validator.
    receipt = {"path": RECEIPT, "validation": "VALID", "projection_status": "AVAILABLE",
        "sha256": hashlib.sha256((root / RECEIPT).read_bytes()).hexdigest(),
        "historical_projection": _project({"session_ref": "2026-12-08-return", "state": "final",
            "target_repository": "fixture", "source_identity": {"end_ref": base}})}
    git(root, "replace", target, substitute)
    claims = selected_committed_claims(root, target, (ADDRESS,))
    comparison = compare_selected_receipts(root, target, [receipt], claims)
    row = comparison["receipts"][0]
    assert row["receipt_at_target"] == "MATCH" and row["status"] == "OBSERVED"
    assert row["ancestry_status"] == "ANCESTOR"
    assert row["claim_comparisons"][0]["changed_authored_fields"] == ["statement"]
    assert row["claim_comparisons"][0]["base"]["claim"]["statement"] == "Original lesson"
    evidence = next(p for p in row["path_comparisons"] if p["path"] == "README.md")
    assert evidence["status"] == "CHANGED_AT_PATH"
    from sensemaking_skills import workspace_knowledge
    def must_not_index(**kwargs):
        pytest.fail("replacement-sensitive index should not be opened")
    monkeypatch.setattr(workspace_knowledge, "run_workspace_changes", must_not_index)
    result = compare_selected_knowledge(root, comparison, claims)["comparisons"][0]
    assert result["status"] == "NOT_ASSESSED" and "replacements or grafts" in result["detail"]
    # A dirty substituted receipt cannot be anchored to the literal target.
    receipt["sha256"] = hashlib.sha256(b"substituted receipt bytes\n").hexdigest()
    result = compare_selected_receipts(root, target, [receipt], claims)["receipts"][0]
    assert result["receipt_at_target"] == "MISMATCH" and result["status"] == "NOT_ASSESSED"


def test_redirected_git_paths_and_grafted_ancestry(repository, tmp_path, monkeypatch):
    root, base, target, _ = repository
    assert commit_ancestry_status(root, base, target, literal_objects=True) == "ANCESTOR"
    with monkeypatch.context() as m:
        m.setenv("GIT_INDEX_FILE", str(root / "other-index"))
        result = handoff(root, tmp_path)
        assert result.exit_code != 0 and "unset Git path overrides: GIT_INDEX_FILE" in result.output
        with pytest.raises(ValueError, match="unset Git path overrides"):
            selected_committed_claims(root, target, (ADDRESS,))
    with monkeypatch.context() as m:
        m.setenv("GIT_GRAFT_FILE", str(root / "alternate-grafts"))
        assert commit_ancestry_status(root, base, target, literal_objects=True) == "UNAVAILABLE"
        assert selected_committed_claims(root, target, (ADDRESS,))[0]["status"] == "PROJECTED"
    (root / ".git/info/grafts").write_text(target + "\n", encoding="ascii")
    assert commit_ancestry_status(root, base, target, literal_objects=True) == "UNAVAILABLE"
    (root / ".git/info/grafts").unlink()


def test_ordinary_unmodified_literal_handoff(repository, tmp_path):
    root, base, target, _ = repository
    result = handoff(root, tmp_path, "--resume-source", f"{base}:README.md")
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["continuity"]["selected_claims"][0]["claim"]["statement"] == "Developed lesson"
    assert payload["continuity"]["selected_sources"]["documents"][0]["text"] == "# Original evidence\n"
    assert payload["target"]["git"]["head"] == target
    assert git(root, "status", "--porcelain") == ""
