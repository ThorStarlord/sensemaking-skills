"""The live proposal must not borrow a different committed authority or identity."""
import hashlib
import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture import stewardship_validation as steward


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def pack(root, name, claim_id, *, serves=None):
    path = root / ".sensemaking/knowledge" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    claim = {"id": claim_id, "kind": "goal" if claim_id.startswith("goal:") else "capability",
             "statement": "A meaningful product responsibility", "authority_kind": "document",
             "authority_ref": "README.md", "evidence_refs": ["file:README.md"]}
    relations = [] if serves is None else [{"id": "rel:" + claim_id.split(":")[1],
        "subject": claim_id, "predicate": "serves_goal", "object": serves,
        "evidence_refs": ["file:README.md"]}]
    path.write_text(json.dumps({"schema_version": 1, "claims": [claim], "relations": relations}),
                    encoding="utf-8")
    return path


@pytest.fixture
def repository(tmp_path):
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.name", "Preflight Test")
    git(root, "config", "user.email", "preflight@example.invalid")
    (root / "README.md").write_text("# Product\n", encoding="utf-8")
    pack(root, "old.json", "goal:original")
    git(root, "add", ".")
    git(root, "commit", "-qm", "original")
    original = git(root, "rev-parse", "HEAD")
    pack(root, "old.json", "goal:substitute")
    git(root, "add", ".")
    git(root, "commit", "-qm", "substitute")
    substitute = git(root, "rev-parse", "HEAD")
    git(root, "reset", "--hard", original)
    return root, original, substitute


def invoke(root, proposal=".sensemaking/knowledge/new.json", *extra):
    return CliRunner().invoke(cli, ["semantic", "knowledge-proposal-check", "--repo", str(root),
                                     "--proposal", proposal, "--json", *extra])


def test_literal_committed_authority_not_replacement_or_dirty_pack(repository):
    root, original, substitute = repository
    git(root, "replace", original, substitute)
    try:
        path = pack(root, "new.json", "cap:new", serves="goal:substitute")
        result = invoke(root)
        assert result.exit_code != 0 and "unresolved relationship endpoint" in result.output
        # Dirty unrelated working bytes are still ignored, even under replacement refs.
        pack(root, "old.json", "goal:dirty")
        path = pack(root, "new.json", "cap:new", serves="goal:original")
        result = invoke(root)
        assert result.exit_code == 0, result.output
        payload = json.loads(result.output)
        assert payload["head_sha"] == original
        assert payload["other_packs_source"] == "committed_HEAD_only"
        assert payload["proposal_sha256"] == hashlib.sha256(path.read_bytes()).hexdigest()
        assert payload["dirty_other_packs_ignored"] == [".sensemaking/knowledge/old.json"]
        assert not payload["build_equivalence_established"] and not payload["action_authorized"]
    finally:
        git(root, "replace", "-d", original)


def test_moving_head_never_rebinds_committed_authority(repository, monkeypatch):
    root, original, substitute = repository
    pack(root, "new.json", "cap:new", serves="goal:original")
    read = steward._head_pack
    sampled = []

    def move_and_read(repo, target_ref, path):
        if not sampled:
            git(root, "update-ref", "HEAD", substitute, original)
        sampled.append(target_ref)
        return read(repo, target_ref, path)

    with monkeypatch.context() as m:
        m.setattr(steward, "_head_pack", move_and_read)
        result = invoke(root)
    assert sampled == [original]
    assert result.exit_code != 0 and "HEAD changed during proposal inspection" in result.output
    assert git(root, "rev-parse", "HEAD") == substitute
    # Retry on the new committed basis, not stale prior approval.
    pack(root, "new.json", "cap:new", serves="goal:substitute")
    result = invoke(root)
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["head_sha"] == substitute


def test_selected_proposal_and_tracked_scope_changes_refused(repository, monkeypatch):
    root, _, _ = repository
    path = pack(root, "new.json", "cap:new", serves="goal:original")
    check = steward._validate_authored_contract_flows

    def change_pack(*args):
        check(*args)
        pack(root, "new.json", "cap:changed", serves="goal:original")

    with monkeypatch.context() as m:
        m.setattr(steward, "_validate_authored_contract_flows", change_pack)
        result = invoke(root)
    assert result.exit_code != 0 and "proposal changed during inspection" in result.output
    assert "cap:changed" in path.read_text()

    def change_index(*args):
        check(*args)
        (root / "extra.txt").write_text("source", encoding="utf-8")
        git(root, "add", "extra.txt")

    with monkeypatch.context() as m:
        m.setattr(steward, "_validate_authored_contract_flows", change_index)
        result = invoke(root)
    assert result.exit_code != 0 and "tracked-path inventory changed" in result.output


def test_joint_and_detached_digests_and_redirected_index(repository, monkeypatch):
    root, original, _ = repository
    first = pack(root, "new.json", "cap:new", serves="goal:original")
    second = pack(root, "second.json", "cap:second", serves="goal:original")
    joint = steward.inspect_knowledge_proposal_set(root, (first, second))
    assert joint["head_sha"] == original
    assert {r["proposal"]: r["proposal_sha256"] for r in joint["proposals"]} == {
        p.relative_to(root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (first, second)}
    detached = root / ".sensemaking/proposals/draft.json"
    detached.parent.mkdir()
    first.rename(detached)
    result = invoke(root, ".sensemaking/proposals/draft.json", "--destination", ".sensemaking/knowledge/new.json")
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["proposal_sha256"] == hashlib.sha256(detached.read_bytes()).hexdigest()
    assert not first.exists() and payload["destination_state"] == "ABSENT_AT_INSPECTION"
    with monkeypatch.context() as m:
        m.setenv("GIT_INDEX_FILE", str(root / "other-index"))
        result = invoke(root, ".sensemaking/knowledge/second.json")
    assert result.exit_code != 0 and "unset Git path overrides: GIT_INDEX_FILE" in result.output


def test_patch_rehearsal_rejects_validation_for_different_proposal(repository, tmp_path, monkeypatch):
    from sensemaking_skills import patch_rehearsal

    root, original, _ = repository
    proposal = pack(root, "new.json", "cap:new", serves="goal:original")
    relative = proposal.relative_to(root).as_posix()
    git(root, "add", "-N", relative)
    patch = tmp_path / "new.patch"
    patch.write_bytes(subprocess.check_output(["git", "-C", str(root), "diff", "--", relative]))
    git(root, "reset", "-q", "HEAD", "--", relative)
    proposal.unlink()
    command = ["semantic", "patch-rehearsal", "--repo", str(root), "--ref", original,
               "--patch-file", str(patch), "--knowledge-proposal", relative, "--json"]
    result = CliRunner().invoke(cli, command)
    assert result.exit_code == 0, result.output
    candidate = json.loads(result.output)["candidate_knowledge"]
    assert candidate["status"] == "MECHANICALLY_VALID"
    assert candidate["validation"]["proposal_sha256"] == candidate["proposal_sha256"]
    validate = patch_rehearsal.inspect_knowledge_proposal

    def wrong_digest(*args, **kwargs):
        result = validate(*args, **kwargs)
        result["proposal_sha256"] = "0" * 64
        return result

    monkeypatch.setattr(patch_rehearsal, "inspect_knowledge_proposal", wrong_digest)
    result = CliRunner().invoke(cli, command)
    assert result.exit_code != 0 and "did not preserve the intended scope" in result.output
    assert git(root, "status", "--porcelain") == ""
