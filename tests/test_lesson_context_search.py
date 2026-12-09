"""Explicit contextual lexical recall; a counterevidence hit is not applicability."""
from __future__ import annotations

import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.knowledge_retrieval import search_matches


def _claims():
    lesson = {
        "id": "lesson:preserve-identity", "kind": "lesson",
        "statement": "Verify identity before receipt publication",
        "authority_kind": "document", "authority_ref": "design.md",
        "evidence_refs": ["file:design.md"],
        "attributes": {
            "scope": "Producer consumer handoffs",
            "conditions": "Consumer accepts nominated bytes",
            "counterevidence": "An immutable operation needs no extra machinery",
            "revisit_when": "Storage migration",
            "staleness_condition": "Transport changes",
            "method": "undisclosedprocedure",
            "claim_ceiling": "unqualifiedceiling",
        },
    }
    observation = {
        "id": "observation:receipt", "kind": "observation", "statement": "Receipt observed",
        "authority_kind": "document", "authority_ref": "design.md",
        "evidence_refs": ["file:design.md"], "attributes": {"scope": "Producer consumer handoffs"},
    }
    return {c["id"]: c for c in (lesson, observation)}


def _search(text, *, enabled=True, **kwargs):
    return search_matches(_claims(), subject=None, query_text=text,
                          include_lesson_context=enabled, **kwargs)


def test_scope_only_hits_preserve_field_and_kind():
    assert _search("producer consumer handoffs", enabled=False)[0] == []
    rows, meta = _search("producer consumer handoffs")
    assert [r["id"] for r in rows] == ["lesson:preserve-identity"]
    assert meta["match_details"] == [{
        "claim_id": "lesson:preserve-identity",
        "matched_tokens": ["producer", "consumer", "handoffs"],
        "matched_fields": {"attributes.scope": ["producer", "consumer", "handoffs"],
                           "attributes.conditions": ["consumer"]},
    }]
    assert _search("producer", search_kinds=("observation",))[0] == []


def test_counterevidence_and_reconsideration_have_distinct_field_provenance():
    _, meta = _search("immutable operation storage transport")
    assert meta["match_details"][0]["matched_fields"] == {
        "attributes.counterevidence": ["immutable", "operation"],
        "attributes.revisit_when": ["storage"],
        "attributes.staleness_condition": ["transport"],
    }
    assert "not support for" in meta["lesson_context_limit"]
    assert _search("undisclosedprocedure unqualifiedceiling")[0] == []


def test_default_modes_unchanged_and_nonstring_context_ignored():
    _, default = _search("identity", enabled=False)
    assert default["match_details"] == [{"claim_id": "lesson:preserve-identity", "matched_tokens": ["identity"]}]
    assert "lesson_context_fields" not in default
    rows, metadata = search_matches(_claims(), subject="handoffs")
    assert rows == [] and metadata["search_mode"] == "literal"
    claims = _claims()
    claims["lesson:preserve-identity"]["attributes"]["scope"] = {"secret": "wrongshape"}
    assert search_matches(claims, subject=None, query_text="wrongshape", include_lesson_context=True)[0] == []


def test_repeated_matches_do_not_change_distinct_token_order_or_limit():
    claims = _claims()
    claims["lesson:second"] = {"id": "lesson:second", "kind": "lesson", "statement": "consumer handoffs"}
    rows, meta = search_matches(claims, subject=None, query_text="producer consumer handoffs consumer",
                                include_lesson_context=True, limit=1)
    assert [r["id"] for r in rows] == ["lesson:preserve-identity", "lesson:second"]
    assert meta["search_hit_total"] == 2 and meta["match_details_truncated"] is True
    assert meta["match_details"][0]["matched_tokens"] == ["producer", "consumer", "handoffs"]


@pytest.fixture
def target(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / ".sensemaking/knowledge").mkdir(parents=True)
    (repo / "design.md").write_text("# Source identity\n", encoding="utf-8")
    (repo / ".sensemaking/knowledge/records.json").write_text(json.dumps({
        "schema_version": 1, "claims": list(_claims().values()), "relations": [],
    }), encoding="utf-8")
    for command in (("init", "-q"), ("add", "-A"), ("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")):
        subprocess.run(["git", *command], cwd=repo, check=True, capture_output=True)
    return repo, tmp_path / "cache"


def test_actual_cli_workspace_and_exact_index_agree(target):
    repo, cache = target
    args = ["--operation", "search", "--search-kind", "lesson", "--query-text", "immutable operation", "--json"]
    workspace = ["semantic", "workspace-query", "--repo", str(repo), "--index-dir", str(cache)]
    runner = CliRunner()
    before = runner.invoke(cli, workspace + args)
    assert before.exit_code == 0, before.output
    assert json.loads(before.output)["search_hit_total"] == 0
    after = runner.invoke(cli, workspace + args + ["--include-lesson-context"])
    assert after.exit_code == 0, after.output
    payload = json.loads(after.output)
    assert payload["claims"][0]["recall_conditions"]["applicability_to_current_question"] == "NOT_ESTABLISHED"
    assert payload["semantic_truth_established"] is False and payload["action_authorized"] is False
    index = payload["workspace_index"]
    exact = runner.invoke(cli, ["semantic", "knowledge-query", "--db", index["index_path"],
                               "--repository", payload["repository"], "--target-ref", payload["target_ref"]]
                          + args + ["--include-lesson-context"])
    assert exact.exit_code == 0, exact.output
    assert json.loads(exact.output)["match_details"] == payload["match_details"]


def test_invalid_cli_modes_refused(target):
    repo, cache = target
    runner = CliRunner()
    prefix = ["semantic", "workspace-query", "--repo", str(repo), "--index-dir", str(cache)]
    for args in (["--operation", "search", "--subject", "receipt"],
                 ["--operation", "explain", "--subject", "lesson:preserve-identity", "--query-text", "receipt"]):
        result = runner.invoke(cli, prefix + args + ["--include-lesson-context"])
        assert result.exit_code != 0 and "--include-lesson-context" in result.output
