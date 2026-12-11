"""The draft inquiry reads explicit committed designs without an index or admission."""
from __future__ import annotations

import hashlib
import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli


@pytest.fixture
def draft_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    path_a = "artifacts/history/a.json"
    path_b = "artifacts/history/b.json"

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo).decode().strip()

    def claim(identifier, kind, statement):
        return {"id": identifier, "kind": kind, "statement": statement,
                "authority_kind": "hypothesis", "authority_ref": "purpose.md",
                "epistemic_status": "hypothetical", "evidence_refs": ["file:purpose.md"]}

    def edge(identifier, subject, predicate, obj, conceptual=None):
        row = {"id": identifier, "subject": subject, "object": obj, "predicate": predicate,
               "epistemic_status": "hypothetical", "evidence_refs": ["file:purpose.md"]}
        if conceptual is not None:
            row["attributes"] = {"conceptual_relation": conceptual}
        return row

    condition = claim("hyp:source-access", "hypothesis", "Receiver can inspect original source")
    a = {"schema_version": 2, "claims": [
        claim("poss:direct-reading", "opportunity", "Receiver reads originals directly"), condition,
    ], "relations": [
        edge("rel:a-assumes", "poss:direct-reading", "references", "hyp:source-access", "assumes"),
        edge("rel:a-incoming", "hyp:source-access", "references", "poss:direct-reading", "assumes"),
        edge("rel:a-goal", "poss:direct-reading", "references", "hyp:other", "assumes"),
    ]}
    b = {"schema_version": 2, "claims": [
        claim("poss:source-delivery", "opportunity", "Receiver receives nominated original source"),
    ], "relations": [
        edge("rel:b-origin", "poss:source-delivery", "derived_from", "hyp:source-access"),
        edge("rel:b-delivery", "poss:source-delivery", "references", "hyp:delivered", "assumes"),
    ]}
    (repo / "purpose.md").write_text("# Purpose\nDevelop an evidence-grounded design.\n")
    (repo / "artifacts/history").mkdir(parents=True)
    (repo / path_a).write_text(json.dumps(a), encoding="utf-8")
    (repo / path_b).write_text(json.dumps(b), encoding="utf-8")
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    ref = git("rev-parse", "HEAD")
    return repo, path_a, path_b, ref, git


def _run(repo, a, b, conditions=("hyp:source-access", "hyp:delivered", "hyp:absent")):
    args = ["semantic", "possibility", "draft-condition-contrast", "--repo", str(repo),
            "--draft-a", a, "--candidate-a", "poss:direct-reading",
            "--draft-b", b, "--candidate-b", "poss:source-delivery", "--json"]
    for condition in conditions:
        args.extend(["--condition", condition])
    return CliRunner().invoke(cli, args)


def test_draft_condition_contrast_preserves_roles_and_original_bytes(draft_repo):
    repo, path_a, path_b, ref, git = draft_repo
    original = (repo / path_a).read_bytes()
    (repo / path_a).write_text("dirty working bytes must not be read")
    before = git("status", "--porcelain")
    result = _run(repo, f"{ref}:{path_a}", f"{ref}:{path_b}")
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    a = payload["candidate_a"]
    b = payload["candidate_b"]
    condition = "hyp:source-access"
    assert a["source"]["git_blob"] == git("rev-parse", f"{ref}:{path_a}")
    assert a["source"]["sha256"] == hashlib.sha256(original).hexdigest()
    assert a["conditions"][condition]["roles"] == ["EXPLICIT_ASSUMPTION", "INCOMING_RELATION"]
    assert b["conditions"][condition]["roles"] == ["ORIGIN"]
    assert b["conditions"][condition]["endpoint_status"] == "NOT_IN_SELECTED_PACK"
    assert b["conditions"]["hyp:delivered"]["roles"] == ["EXPLICIT_ASSUMPTION"]
    assert payload["condition_contrast"][0]["authored_role_comparison"] == "DIFFERENT_VISIBLE_ROLES"
    assert payload["condition_contrast"][0]["endpoint_record_comparison"] == "NOT_ASSESSED"
    assert a["conditions"]["hyp:absent"]["roles"] == []
    assert b["conditions"]["hyp:absent"]["roles"] == []
    assert payload["condition_contrast"][2]["authored_role_comparison"] == "NO_VISIBLE_ROLE_EITHER_SIDE"
    assert not payload["active_knowledge_admitted"] and not payload["action_authorized"]
    assert not (repo / ".sensemaking").exists()
    assert git("status", "--porcelain") == before


def test_draft_condition_contrast_refuses_ambiguous_or_unpinned_input(draft_repo):
    repo, path_a, path_b, ref, git = draft_repo
    for a, b, conditions, error in (
        (f"HEAD:{path_a}", f"{ref}:{path_b}", ("hyp:source-access",), "full lowercase commit"),
        (f"{ref}:purpose.md", f"{ref}:{path_b}", ("hyp:source-access",), "artifacts/history"),
        (f"{ref}:{path_a}", f"{ref}:{path_b}", ("hyp:source-access", "hyp:source-access"), "distinct condition IDs"),
        (f"{ref}:{path_a}", f"{ref}:{path_a}", ("hyp:source-access",), "hypothetical opportunity"),
    ):
        result = _run(repo, a, b, conditions)
        assert result.exit_code != 0 and error in result.output, result.output
    (repo / path_b).write_text('{"schema_version":2,"schema_version":1,"claims":[],"relations":[]}')
    git("add", path_b)
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "duplicate")
    new_ref = git("rev-parse", "HEAD")
    result = _run(repo, f"{ref}:{path_a}", f"{new_ref}:{path_b}")
    assert result.exit_code != 0 and "duplicate JSON key" in result.output, result.output


def test_draft_condition_contrast_does_not_equate_changed_authored_fields(draft_repo):
    repo, path_a, path_b, ref, git = draft_repo
    pack_a = json.loads((repo / path_a).read_text())
    pack_b = json.loads((repo / path_b).read_text())
    condition = pack_a["claims"][1]
    condition["attributes"] = {"flag": True}
    pack_b["claims"].append({**condition, "attributes": {"flag": 1}})
    (repo / path_a).write_text(json.dumps(pack_a))
    (repo / path_b).write_text(json.dumps(pack_b))
    git("add", path_a, path_b)
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "different typed fields")
    new_ref = git("rev-parse", "HEAD")
    result = _run(repo, f"{new_ref}:{path_a}", f"{new_ref}:{path_b}", ("hyp:source-access",))
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["condition_contrast"][0]["endpoint_record_comparison"] == "DIFFERENT_AUTHORED_FIELDS"
