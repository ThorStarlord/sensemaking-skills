"""The current-state digest an agent reads when it resumes work."""
import pytest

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
    # Only the direct link is marked; the reader follows the chain from there.
    assert "rests_on_replaced" not in entries["arch"]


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
    for bad in ({"operation": "adaptive-context"}, {"operation": "continuity-context", "complete": True}):
        with pytest.raises(ValueError, match="digest is supported only"):
            query_knowledge(db, **where, digest=True, **bad)
