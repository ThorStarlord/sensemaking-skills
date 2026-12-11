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


def _discover(repo, ref, condition="hyp:source-access", prefix=""):
    return CliRunner().invoke(cli, ["semantic", "possibility", "draft-condition-discover",
                                   "--repo", str(repo), "--ref", ref, "--condition", condition,
                                   "--prefix", prefix, "--json"])


def test_discovery_finds_unselected_candidates_and_preserves_source_scope(draft_repo):
    repo, path_a, path_b, ref, git = draft_repo
    a = "artifacts/history/a-DRAFT.json"
    b = "artifacts/history/b-DRAFT.json"
    # The same candidate ID in another pack is a different source witness.
    duplicate = "artifacts/history/duplicate-DRAFT.json"
    for source, dest in ((path_a, a), (path_b, b), (path_a, duplicate)):
        (repo / dest).write_bytes((repo / source).read_bytes())
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "draft corpus")
    ref = git("rev-parse", "HEAD")
    (repo / a).write_text("dirty source must not be read")
    (repo / "artifacts/history/untracked-DRAFT.json").write_text("untracked")
    before = git("status", "--porcelain")
    result = _discover(repo, ref)
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert data["scope_status"] == "ALL_NOMINATED_SCOPE_PACKS_PARSED"
    assert data["matched_path_count"] == data["parsed_pack_count"] == 3
    assert [row["source"]["path"] for row in data["matches"]] == [a, b, duplicate]
    assert data["matches"][0]["roles"] == ["EXPLICIT_ASSUMPTION", "INCOMING_RELATION"]
    assert data["matches"][1]["roles"] == ["ORIGIN"]
    assert data["matches"][1]["endpoint_status"] == "NOT_IN_SELECTED_PACK"
    assert data["matches"][0]["source"]["git_blob"] == git("rev-parse", f"{ref}:{a}")
    assert not data["active_knowledge_admitted"] and not data["action_authorized"]
    assert not (repo / ".sensemaking").exists()
    assert git("status", "--porcelain") == before
    narrowed = json.loads(_discover(repo, ref, prefix="b-").output)
    assert narrowed["matched_path_count"] == 1 and len(narrowed["matches"]) == 1
    empty = json.loads(_discover(repo, ref, prefix="missing-").output)
    assert empty["scope_status"] == "NO_MATCHING_DRAFT_PATHS" and not empty["matches"]


def test_discovery_discloses_incomplete_and_refuses_unbounded_scope(draft_repo):
    repo, path_a, _, ref, git = draft_repo
    (repo / "artifacts/history/a-DRAFT.json").write_bytes((repo / path_a).read_bytes())
    (repo / "artifacts/history/b-DRAFT.json").write_text('{"schema_version":2,"schema_version":1}')
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "partial corpus")
    ref = git("rev-parse", "HEAD")
    data = json.loads(_discover(repo, ref).output)
    assert data["scope_status"] == "PARTIAL" and data["unassessed_path_count"] == 1
    assert len(data["matches"]) == 1
    assert data["inspected_paths"][1]["status"] == "INVALID_OR_UNSUPPORTED_PACK"
    (repo / "artifacts/history/c-DRAFT.json").write_text("x" * (256 * 1024 + 1))
    (repo / "artifacts/history/d-DRAFT.json").write_bytes((repo / path_a).read_bytes())
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "over budget")
    ref = git("rev-parse", "HEAD")
    data = json.loads(_discover(repo, ref).output)
    assert data["scope_status"] == "PARTIAL"
    assert [row["status"] for row in data["inspected_paths"]][-2:] == [
        "SOURCE_UNAVAILABLE_OR_OVER_BUDGET", "NOT_READ_AFTER_SOURCE_FAILURE"]
    assert _discover(repo, "HEAD").exit_code != 0
    assert _discover(repo, ref, prefix="../").exit_code != 0
    for index in range(33):
        (repo / f"artifacts/history/extra-{index:02d}-DRAFT.json").write_bytes((repo / path_a).read_bytes())
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "too many paths")
    result = _discover(repo, git("rev-parse", "HEAD"))
    assert result.exit_code != 0 and "narrow --prefix" in result.output
