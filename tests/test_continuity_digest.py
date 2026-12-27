"""The current-state digest an agent reads when it resumes work."""
import json

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.continuity import PROFILE, current_digest, select_context
from sensemaking_skills.semantic_architecture.knowledge import KnowledgeClaim, KnowledgeSnapshot
from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot


def stage(identifier, name, *, consumes=(), previous=None, statement=None, **extra):
    return {"id": identifier, "statement": statement or f"{name} decision {identifier}", "attributes": {PROFILE: {
        "object_id": name, "record_type": "forward_stage", "stage": name, "standing": "active",
        "consumes": list(consumes), "previous_state": previous, "claim_ceiling": "Not owner ratified.",
        "reconsider_when": None, "sources": [{"path": "a.md", "quote": "q"}], **extra}}}


def digest(*records):
    claims = {r["id"]: r for r in records}
    found, _, context = select_context(claims, ())
    result = current_digest(found, context)
    return result, {e["id"]: e for e in result["current_records"]}


def test_digest_marks_a_design_built_on_a_replaced_definition():
    result, entries = digest(
        stage("def1", "product-definition"),
        stage("def2", "product-definition", previous="def1", statement="A different product"),
        stage("design", "product-design", consumes=["def1"]),
        stage("arch", "product-architecture", consumes=["design"]),
    )
    assert set(entries) == {"def2", "design", "arch"}
    assert result["superseded_records_omitted"] == 1
    assert entries["design"]["rests_on_replaced"] == ["def1"]
    assert entries["design"]["claim_ceiling"] == "Not owner ratified."
    assert "rests_on_replaced" not in entries["arch"]
    assert entries["arch"]["inputs_to_check"] == ["design"]


def test_revision_citing_its_own_predecessor_is_not_marked():
    _, entries = digest(
        stage("d1", "product-design"),
        stage("d2", "product-design", previous="d1", consumes=["d1"], statement="Changed"),
    )
    assert "rests_on_replaced" not in entries["d2"]


def test_adding_reasoning_neither_restores_a_false_mark_nor_drops_a_warning():
    audit = [{"subject": "d2", "check": "assumption", "status": "strained", "evidence": "seen"}]
    revised = dict(consumes=["d1"], statement="Changed")
    _, entries = digest(
        stage("d1", "product-design"),
        stage("d2", "product-design", previous="d1", **revised),
        stage("d3", "product-design", previous="d2", rationale={"comparison": "why"}, **revised),
        stage("sel", "next-step", record_type="adaptive_selection", standing="selected",
              diagnostics={"assumption_audit": audit, "guardrail": {}}),
    )
    assert "rests_on_replaced" not in entries["d3"]
    assert entries["d3"]["audit_warnings"] == [
        {"check": "assumption", "status": "strained", "recorded_by": "sel"}]


def test_recorded_audit_warnings_appear_on_the_record_they_concern():
    audit = [{"subject": "alt", "check": "reconsider_when", "status": "fired", "evidence": "seen"},
             {"subject": "design", "check": "assumption", "status": "held", "evidence": "fine"}]
    guardrail = {"condition": "No reader benefits.", "response": "Stop."}
    _, entries = digest(
        stage("design", "product-design"),
        stage("alt", "product-design", standing="deferred", reconsider_when="A trial favors notes."),
        stage("sel", "next-step", record_type="adaptive_selection", standing="selected",
              diagnostics={"assumption_audit": audit, "guardrail": guardrail}),
    )
    assert entries["alt"]["audit_warnings"] == [
        {"check": "reconsider_when", "status": "fired", "recorded_by": "sel"}]
    assert "audit_warnings" not in entries["design"]
    assert entries["sel"]["guardrail"] == guardrail


def test_added_reasoning_is_not_a_replaced_decision():
    _, entries = digest(
        stage("def1", "product-definition", statement="Same"),
        stage("def2", "product-definition", previous="def1", statement="Same", rationale={"comparison": "why"}),
        stage("design", "product-design", consumes=["def1"]),
    )
    assert "rests_on_replaced" not in entries["design"]


def test_reopening_condition_and_unindexed_input_are_kept():
    _, entries = digest(stage("alt", "product-design", consumes=["gone"], standing="deferred",
                              alternative_to="design", reconsider_when="A trial favors notes."))
    assert entries["alt"]["reconsider_when"] == "A trial favors notes."
    assert entries["alt"]["rests_on_missing"] == ["gone"]


def test_digest_query_is_complete_at_any_limit_and_refuses_other_uses(tmp_path):
    ref = "a" * 40
    path, quote = "authority.md", "Unresolved: retention threshold."
    reference = f"git:{ref}:{path}:line:2"
    claims = tuple(KnowledgeClaim(
        id=f"intent:goal-{n}", kind="goal", statement=f"Explore goal {n}", epistemic_status="hypothetical",
        authority_kind="hypothesis", authority_ref=reference, source_ref="file:test", evidence_refs=(reference,),
        attributes={PROFILE: {
            "object_id": f"goal-{n}", "record_type": "owner_intent", "role": "goal", "standing": "agent_inference",
            "sources": [{"revision": ref, "path": path, "quote": quote, "line": 2, "sha256": "b" * 64}],
            "producer": "owner-intent-reconstruction", "consumes": [], "revises": None,
            "owner_attribution": "Source attribution only", "ratification_question": f"Keep goal {n}?"}},
    ) for n in range(3))
    db = tmp_path / "index.sqlite"
    store_snapshot(db, KnowledgeSnapshot(repository="t/t", target_ref=ref, claims=claims, relations=(),
                                         source_scope=("test",), limits=("test",)), source_root=tmp_path / "repo")
    where = {"repository": "t/t", "target_ref": ref}
    payload = query_knowledge(db, **where, operation="continuity-context", limit=1, digest=True)
    assert len(payload["digest"]["current_records"]) == 3
    assert payload["truncated"] is False and payload["claims"] == []
    command = ["semantic", "knowledge-query", "--db", str(db), "--repository", "t/t", "--target-ref", ref, "--digest"]
    shown = CliRunner().invoke(cli, [*command, "--operation", "continuity-context", "--json"])
    assert shown.exit_code == 0, shown.output
    assert [e["ratification_question"] for e in json.loads(shown.output)["digest"]["current_records"]] == [
        "Keep goal 0?", "Keep goal 1?", "Keep goal 2?"]
    focused = CliRunner().invoke(cli, [*command, "--operation", "continuity-context", "--revisit", "X", "--json"])
    assert focused.exit_code == 0, focused.output
    assert len(json.loads(focused.output)["revisit"]["pending_questions"]) == 3
    refused = CliRunner().invoke(cli, [*command, "--operation", "context-for", "--path", "a", "--path", "b"])
    assert refused.exit_code != 0 and "--digest is supported only" in refused.output
    for bad in ({"operation": "adaptive-context"}, {"operation": "continuity-context", "complete": True}):
        with pytest.raises(ValueError, match="digest is supported only"):
            query_knowledge(db, **where, digest=True, **bad)


def test_revisit_preserves_incumbent_scope_and_uncertainty():
    from sensemaking_skills.semantic_architecture.continuity import revisit_candidates

    data, entries = digest(
        stage("old", "design", standing="deferred", reconsider_when="cheap"),
        stage("new", "design", previous="old"),
        stage("rival", "design", standing="rejected", reconsider_when="Cheap storage",
              alternative_to="new", consumes=["missing"]),
        stage("other", "design", standing="deferred", reconsider_when="Cheap RAM", alternative_to="old"),
        stage("unknown", "design", standing="deferred"),
    )
    result = revisit_candidates(data, [" CHEAP ", "cheap", "storage"])
    assert result["conditions_searched"] == 2 and result["without_condition"] == 1
    pairs = {p["alternative"]["id"]: p for p in result["candidates"]}
    assert set(pairs) == {"rival", "other"}
    assert pairs["rival"]["matched_phrases"] == ["cheap", "storage"]
    assert pairs["rival"]["alternative"]["rests_on_missing"] == ["missing"]
    assert pairs["rival"]["incumbent"] == entries["new"]
    assert pairs["other"]["incumbent"] is None
    assert pairs["other"]["condition_satisfied"] is None
    assert revisit_candidates(data, ["absent"])["candidates"] == []
    with pytest.raises(ValueError):
        revisit_candidates(data, [" "])


def test_revisit_follows_only_reasoning_enrichment():
    from sensemaking_skills.semantic_architecture.continuity import revisit_candidates

    data, _ = digest(
        stage("before", "product-design", statement="Same"),
        stage("after", "product-design", previous="before", statement="Same", rationale={"comparison": "why"}),
        stage("rival", "product-design", standing="deferred", reconsider_when="cost", alternative_to="before"),
    )
    pair, = revisit_candidates(data, ["cost"])["candidates"]
    assert pair["alternative"]["alternative_to"] == "before"
    assert pair["incumbent"]["id"] == "after"
