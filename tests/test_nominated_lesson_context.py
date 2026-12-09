"""Exact lesson nomination preserves explanatory knowledge, not inferred methods."""
from __future__ import annotations

import json

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.method_adaptation import method_context
from test_semantic_knowledge import commit, git, repo


LESSON = "lesson:source-identity"
METHOD = "lesson:source-comparison"
ORIGIN = "observation:identity-origin"
LATER = "observation:identity-return"
MISSING = "lesson:missing"
QUESTION = "Compare source identity and evidence before a return"


@pytest.fixture
def lesson_repo(repo, tmp_path):
    root, _ = repo
    pack = root / ".sensemaking/knowledge/stewardship.json"
    data = json.loads(pack.read_text(encoding="utf-8"))
    doc = "docs/adr/0031-stewardship.md"

    def claim(identifier, kind, statement, attributes=None):
        return {"id": identifier, "kind": kind, "statement": statement,
                "authority_kind": "document", "authority_ref": doc,
                "evidence_refs": [f"file:{doc}"], "attributes": attributes or {}}

    data["claims"].extend([
        claim(LESSON, "lesson", "Source identity must govern the consumed evidence.",
              {"scope": "Mixed-source handoffs", "counterevidence": "One immutable source may suffice"}),
        claim(METHOD, "lesson", "Compare source identity before a return.",
              {"method": "Open original source and compare its recorded identity."}),
        claim(ORIGIN, "observation", "A substituted source changed the result."),
        claim(LATER, "observation", "The source lesson informed a later receiving decision."),
    ])
    for identifier, subject, predicate, object_ in [
        ("edge:lesson-origin", LESSON, "learned_from", ORIGIN),
        ("edge:lesson-return", LATER, "references", LESSON),
        ("edge:method-origin", METHOD, "learned_from", ORIGIN),
    ]:
        data["relations"].append({"id": identifier, "subject": subject, "predicate": predicate,
                                  "object": object_, "evidence_refs": [f"file:{doc}"]})
    pack.write_text(json.dumps(data), encoding="utf-8")
    sha = commit(root, "record distinct explanatory and procedural lessons")
    args = ["--repo", str(root), "--ref", sha, "--index-dir", str(tmp_path / "lesson-cache"), "--json"]
    return root, sha, args


def _read(args):
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    return json.loads(result.output)


def _check_retained(entry):
    assert entry["status"] == "NOT_ASSESSED"
    assert entry["reason"] == "NO_AUTHORED_METHOD"
    assert entry["candidate"] is None
    knowledge = entry["retained_lesson"]
    assert knowledge["knowledge_role"] == "LESSON_WITHOUT_AUTHORED_METHOD"
    assert knowledge["projection_status"] == "PROJECTED"
    assert knowledge["statement"] == "Source identity must govern the consumed evidence."
    assert knowledge["recall_conditions"]["scope"] == "Mixed-source handoffs"
    assert knowledge["recall_conditions"]["counterevidence"] == "One immutable source may suffice"
    assert knowledge["source_ref"] == "file:.sensemaking/knowledge/stewardship.json"
    assert knowledge["authority_kind"] == "document"
    assert knowledge["source_sha256"]["docs/adr/0031-stewardship.md"]
    assert knowledge["source_records"][0]["id"] == ORIGIN
    assert knowledge["source_records"][0]["relation"] == "edge:lesson-origin"
    assert knowledge["later_related_records"][0]["id"] == LATER
    assert knowledge["later_related_records"][0]["relation"] == "edge:lesson-return"
    assert knowledge["applicability_to_present_task"] == "NOT_ESTABLISHED"
    assert not {"procedure", "procedure_change", "present_method_decision"} & knowledge.keys()
    return knowledge


def test_mixed_nomination_retains_knowledge_without_composing_a_method(lesson_repo):
    root, sha, args = lesson_repo
    base = ["semantic", "method", "context", "--question", QUESTION, *args]
    normal = _read(base)
    assert "nominated_methods" not in normal
    assert [c["id"] for c in normal["method_candidates"]] == [METHOD]
    payload = _read(base + ["--lesson", LESSON, "--lesson", METHOD, "--lesson", MISSING])
    nominations = payload["nominated_methods"]
    assert nominations["target_ref"] == sha
    entries = {e["id"]: e for e in nominations["results"]}
    _check_retained(entries[LESSON])
    assert entries[METHOD]["status"] == "PROJECTED"
    assert entries[METHOD]["candidate"] == normal["method_candidates"][0]
    assert "retained_lesson" not in entries[METHOD]
    assert entries[MISSING]["reason"] == "EXACT_ID_NOT_FOUND_IN_INDEXED_REVISION"
    assert "retained_lesson" not in entries[MISSING]
    assert payload["method_candidates"] == normal["method_candidates"]
    composition = nominations["composition_evidence"]
    assert composition["projected_lesson_ids"] == [METHOD]
    assert composition["shared_record_count"] == 0
    assert composition["authored_evidence_overlap"]["projected_lesson_ids"] == [METHOD]
    assert not payload["action_authorized"] and not payload["semantic_truth_established"]
    assert not git(root, "status", "--porcelain")


@pytest.mark.parametrize("operation", ["product-outline", "possibility-ecology"])
def test_developmental_consumer_retains_nominated_knowledge(lesson_repo, operation):
    _, sha, args = lesson_repo
    payload = _read(["semantic", "workspace-query", "--operation", operation,
                     "--subject", "goal:continuity", "--method-question", QUESTION,
                     "--method-lesson", LESSON, *args])
    assert payload["target_ref"] == sha
    precedents = payload["method_precedents"]
    assert precedents["target_ref"] == sha
    _check_retained(precedents["nominated_methods"]["results"][0])
    assert not precedents["nominated_methods"]["composition_selected"]


@pytest.mark.parametrize("method", [None, "", "   ", 42])
def test_exact_nomination_outside_corpus_reports_partial_not_absence(method):
    ref = "a" * 40
    claim = {"id": LESSON, "kind": "lesson", "statement": "Source identity matters",
             "attributes": {"method": method}, "recall_conditions": {"scope": "source"},
             "citing_records": [], "evidence_refs": []}
    initial = {"target_ref": ref, "claims": [], "truncated": True}
    exact = {"target_ref": ref, "claims": [claim], "relations": [], "truncated": True}

    def no_extra_read(_):
        raise AssertionError("exact nomination must not request extra reads")

    result = method_context(QUESTION, initial, no_extra_read, nominated_explanations={LESSON: exact})
    entry = result["nominated_methods"]["results"][0]
    assert entry["reason"] == "NO_AUTHORED_METHOD" and entry["candidate"] is None
    knowledge = entry["retained_lesson"]
    assert knowledge["statement"] == claim["statement"]
    assert knowledge["projection_status"] == "PARTIAL"
    assert not knowledge["related_records_complete"]
    assert not result["method_candidates"]


def test_exact_nomination_still_refuses_mismatched_revision():
    with pytest.raises(ValueError, match="source revision mismatch"):
        method_context(QUESTION, {"target_ref": "a" * 40, "claims": []}, lambda _: {},
                       nominated_explanations={LESSON: {"target_ref": "b" * 40, "claims": []}})
