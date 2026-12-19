"""Real Git/index round trips for the executable continuity profile."""
import json
import subprocess

import pytest

from sensemaking_skills.semantic_architecture.continuity import development_context, prepare_pack
from sensemaking_skills.semantic_architecture.continuity_projection import project_owner_intent
from sensemaking_skills.semantic_architecture.knowledge import KnowledgeClaim, KnowledgeSnapshot, read_authored_claim
from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot
from sensemaking_skills.semantic_architecture.stewardship_validation import inspect_knowledge_proposal


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def commit(root):
    git(root, "add", ".")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "test revision")
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    (root / "authority.md").write_text("Owner source: keep typed records.\nUnresolved: retention threshold.\n")
    (root / "implementation.py").write_text("# no implementation yet\n")
    (root / ".sensemaking/knowledge").mkdir(parents=True)
    commit(root)
    return root


def intent(standing="agent_inference", quote="Unresolved: retention threshold.", revises=None):
    return dict(object_id="retention-threshold", record_type="owner_intent", role="preference",
                standing=standing, statement="Retain meaningful state", producer="owner-intent-reconstruction",
                consumes=[], sources=[dict(path="authority.md", quote=quote)], revises=revises,
                owner_attribution="Explicit source attribution; no authentication asserted",
                ratification_question="What should be retained?" if standing == "agent_inference" else None)


def state(standing, quote, previous=None, consumes=()):
    return dict(object_id="capability-state", record_type="developmental_state", dimension="capability",
                stage="design" if previous is None else "build", standing=standing,
                statement="Capability state changed" if previous else "Capability proposed",
                producer="product-design-construction", consumes=list(consumes),
                sources=[dict(path="implementation.py", quote=quote)], effect="A capability",
                claim_ceiling="Source observation only", previous_state=previous)


def write_pack(root, name, pack):
    path = root / ".sensemaking/knowledge" / name
    path.write_text(json.dumps(pack))
    return path


def build(root, db):
    ref = git(root, "rev-parse", "HEAD")
    snap = build_knowledge_snapshot(root, repository="test/target", target_ref=ref)
    store_snapshot(db, snap, source_root=root)
    return query_knowledge(db, repository="test/target", target_ref=ref, operation="continuity-context")


def test_persist_retrieve_and_transition(repo, tmp_path):
    ref = git(repo, "rev-parse", "HEAD")
    owner = prepare_pack(repo, ref, [intent()])
    owner_id = owner["claims"][0]["id"]
    path = write_pack(repo, "owner-intent.json", owner)
    assert inspect_knowledge_proposal(repo, path)["valid"]
    commit(repo)
    first = prepare_pack(repo, ref, [state("proposed", "# no implementation yet", consumes=[owner_id])])
    state_id = first["claims"][0]["id"]
    path = write_pack(repo, "development-state.json", first)
    assert inspect_knowledge_proposal(repo, path)["valid"]
    commit(repo)
    db = tmp_path / "index.sqlite"
    before = build(repo, db)
    assert before["continuity"]["owner_ratification_queue"][0]["id"] == owner_id
    assert state_id in before["continuity"]["current_ids"]
    (repo / "implementation.py").write_text("def actual_capability(): return True\n")
    next_ref = commit(repo)
    second = prepare_pack(repo, next_ref, [state("observed", "def actual_capability(): return True",
                                                  state_id, [owner_id, state_id])], previous=first)
    successor = second["claims"][-1]["id"]
    path = write_pack(repo, "development-state.json", second)
    assert inspect_knowledge_proposal(repo, path)["valid"]
    commit(repo)
    after = build(repo, db)
    assert set(after["continuity"]["current_ids"]) == {owner_id, successor}
    assert any(r["subject"] == state_id and r["object"] == successor and r["predicate"] == "transitions_to"
               for r in after["relations"])
    assert any(r["subject"] == successor and r["object"] == owner_id and r["predicate"] == "references"
               for r in after["relations"])
    assert after["action_authorized"] is False


def test_pinned_source_tamper_and_mislabeled_inference(repo, tmp_path):
    ref = git(repo, "rev-parse", "HEAD")
    with pytest.raises(ValueError, match="excerpt"):
        prepare_pack(repo, ref, [intent(quote="this does not exist")])
    pack = prepare_pack(repo, ref, [intent()])
    claim = pack["claims"][0]
    claim["authority_kind"] = "owner"
    with pytest.raises(ValueError, match="standing"):
        read_authored_claim(claim, source_ref="test", schema_version=2)
    claim["authority_kind"] = "hypothesis"
    claim["attributes"]["continuity_v1"]["sources"][0]["sha256"] = "0" * 64
    path = write_pack(repo, "owner-intent.json", pack)
    with pytest.raises(ValueError, match="pin mismatch"):
        inspect_knowledge_proposal(repo, path)
    commit(repo)
    with pytest.raises(ValueError, match="pin mismatch"):
        build(repo, tmp_path / "index.sqlite")


@pytest.mark.parametrize("standing", ["direct_owner_statement", "recorded_ratification"])
def test_no_self_ratification_by_relabeling_same_source(repo, standing):
    ref = git(repo, "rev-parse", "HEAD")
    old = prepare_pack(repo, ref, [intent()])
    current = prepare_pack(repo, ref, [intent(standing, revises=old["claims"][0]["id"])], previous=old)
    path = write_pack(repo, "owner-intent.json", current)
    with pytest.raises(ValueError, match="human evidence"):
        inspect_knowledge_proposal(repo, path)


def test_new_human_source_revises_pending_without_deleting_history(repo, tmp_path):
    ref = git(repo, "rev-parse", "HEAD")
    old = prepare_pack(repo, ref, [intent()])
    write_pack(repo, "owner-intent.json", old)
    commit(repo)
    (repo / "authority.md").write_text("Owner clarification: retain only consequential changes.\n")
    new_ref = commit(repo)
    current = prepare_pack(repo, new_ref, [intent("direct_owner_statement",
                                                 "Owner clarification: retain only consequential changes.",
                                                 old["claims"][0]["id"])], previous=old)
    path = write_pack(repo, "owner-intent.json", current)
    assert inspect_knowledge_proposal(repo, path)["valid"]
    commit(repo)
    context = build(repo, tmp_path / "index.sqlite")
    assert context["continuity"]["owner_ratification_queue"] == []
    assert len(context["claims"]) == 2
    assert context["continuity"]["current_ids"] == [current["claims"][-1]["id"]]


def test_proposal_cannot_erase_pending_intent(repo):
    ref = git(repo, "rev-parse", "HEAD")
    original = prepare_pack(repo, ref, [intent()])
    path = write_pack(repo, "owner-intent.json", original)
    commit(repo)
    path.write_text(json.dumps({"schema_version": 2, "claims": [], "relations": []}))
    with pytest.raises(ValueError, match="append-only"):
        inspect_knowledge_proposal(repo, path)


def test_evidence_file_pin_survives_shallow_clone(repo, tmp_path):
    evidence = repo / ".sensemaking/evidence/decision.md"
    evidence.parent.mkdir(parents=True)
    evidence.write_text("Owner decision: retain the evidence file.\n")
    ref = commit(repo)
    finding = dict(
        object_id="retained-evidence", record_type="owner_intent", role="preference",
        standing="direct_owner_statement", statement="Retain the evidence file",
        producer="owner-intent-reconstruction",
        consumes=[], revises=None,
        sources=[dict(path=".sensemaking/evidence/decision.md",
                      quote="Owner decision: retain the evidence file.")],
        owner_attribution="Direct test evidence; not an authentication claim",
        ratification_question=None,
    )
    pack = prepare_pack(repo, ref, [finding])
    pin = pack["claims"][0]["attributes"]["continuity_v1"]["sources"][0]
    assert "revision" not in pin and "content_sha256" in pin
    write_pack(repo, "owner-intent.json", pack)
    commit(repo)
    clone = tmp_path / "shallow"
    git(tmp_path, "clone", "--depth", "1", repo.as_uri(), str(clone))
    shallow_ref = git(clone, "rev-parse", "HEAD")
    assert git(clone, "rev-list", "--count", "HEAD") == "1"
    snapshot = build_knowledge_snapshot(
        clone, repository="test/target", target_ref=shallow_ref,
    )
    store_snapshot(tmp_path / "shallow.sqlite", snapshot, source_root=clone)
    context = query_knowledge(
        tmp_path / "shallow.sqlite", repository="test/target",
        target_ref=shallow_ref, operation="continuity-context",
    )
    assert context["continuity"]["current_ids"] == [pack["claims"][0]["id"]]


def test_complete_continuity_context_scales_beyond_the_generic_limit(tmp_path):
    root = tmp_path / "target"
    root.mkdir()
    repository = "test/target"
    revision = "a" * 40
    path = "authority.md"
    quote = "Unresolved: retention threshold."
    pin = {"revision": revision, "path": path, "quote": quote, "line": 2,
           "sha256": "b" * 64}
    reference = f"git:{revision}:{path}:line:2"
    claims = tuple(
        KnowledgeClaim(
            id=f"intent:goal-{index}", kind="goal", statement=f"Explore goal {index}",
            epistemic_status="hypothetical", authority_kind="hypothesis",
            authority_ref=reference, source_ref="file:test",
            evidence_refs=(reference,),
            attributes={"continuity_v1": {
                "object_id": f"goal-{index}", "record_type": "owner_intent",
                "role": "goal", "standing": "agent_inference",
                "sources": [pin], "producer": "owner-intent-reconstruction",
                "consumes": [], "revises": None,
                "owner_attribution": "Explicit source attribution; not authentication",
                "ratification_question": f"Should goal {index} be retained?",
            }},
        )
        for index in range(251)
    )
    snapshot = KnowledgeSnapshot(
        repository=repository, target_ref=revision,
        claims=claims, relations=(), source_scope=("test",), limits=("test",),
    )
    db = tmp_path / "index.sqlite"
    store_snapshot(db, snapshot, source_root=root)
    bounded = query_knowledge(
        db, repository=repository, target_ref=revision,
        operation="continuity-context", limit=250,
    )
    assert bounded["truncated"] is True
    assert len(bounded["claims"]) == 250
    complete = query_knowledge(
        db, repository=repository, target_ref=revision,
        operation="continuity-context", limit=250, complete=True,
    )
    assert complete["truncated"] is False
    assert len(complete["claims"]) == 251
    assert "### goal-250" in project_owner_intent(
        db, repository=repository, target_ref=revision,
    )
    with pytest.raises(ValueError, match="complete is supported only"):
        query_knowledge(
            db, repository=repository, target_ref=revision,
            operation="snapshot", complete=True,
        )


@pytest.mark.parametrize("change", [
    {"operation": "approve"}, {"operation": "combine"},
    {"recipient": " "}, {"revisit_when": ""}, {"origins": []},
    {"origins": ["poss:a", "poss:a"]}, {"authority": "owner"},
])
def test_development_refuses_invalid_proposals(repo, change):
    step = dict(origins=["poss:a"], operation="refine", change="Distinguish inputs",
                recipient="review", revisit_when="A source disappears")
    finding = state("proposed", "# no implementation yet")
    finding.update(dimension="possibility", development={**step, **change})
    with pytest.raises(ValueError, match="development"):
        prepare_pack(repo, git(repo, "rev-parse", "HEAD"), [finding])


def test_development_context_includes_version_predecessors():
    root = {"id": "poss:root", "kind": "opportunity",
            "attributes": {"concept": "ProductPossibility"}}
    previous = {"id": "devstate:previous", "kind": "lifecycle_state",
                "attributes": {"continuity_v1": {
                    "record_type": "developmental_state", "standing": "proposed",
                    "dimension": "possibility", "previous_state": None}}}
    current = {"id": "devstate:current", "kind": "lifecycle_state",
               "attributes": {"continuity_v1": {
                   "record_type": "developmental_state", "standing": "proposed",
                   "dimension": "possibility", "previous_state": "devstate:previous",
                   "development": {"origins": ["poss:root"], "operation": "refine",
                                   "change": "Preserve the prior version", "recipient": "review",
                                   "revisit_when": "A source changes"}}}}
    claims = {claim["id"]: claim for claim in (root, previous, current)}
    relations = [
        {"predicate": "derived_from", "subject": "devstate:current", "object": "poss:root"},
        {"predicate": "transitions_to", "subject": "devstate:previous",
         "object": "devstate:current"},
    ]

    found, _, extra = development_context(claims, relations, "devstate:current", 10)
    assert [claim["id"] for claim in found] == ["devstate:current", "devstate:previous", "poss:root"]
    assert extra["historical_ids"] == ["devstate:previous"]
    assert extra["missing_inputs"] == {"devstate:current": []}

    bounded, _, bounded_extra = development_context(claims, relations, "devstate:current", 2)
    assert [claim["id"] for claim in bounded[:2]] == ["devstate:current", "devstate:previous"]
    assert bounded_extra["historical_ids"] == ["devstate:previous"]
    assert bounded_extra["missing_inputs"] == {"devstate:current": ["poss:root"]}


def test_development_cannot_promote_or_derive_from_intent(repo):
    ref = git(repo, "rev-parse", "HEAD")
    pack = prepare_pack(repo, ref, [intent()])
    finding = state("observed", "# no implementation yet")
    finding.update(dimension="possibility", development=dict(
        origins=[pack["claims"][0]["id"]], operation="refine", change="Apply a preference",
        recipient="review", revisit_when="Owner confirms"))
    with pytest.raises(ValueError, match="development"):
        prepare_pack(repo, ref, [finding], pack)
    finding["standing"] = "proposed"
    write_pack(repo, "invalid.json", prepare_pack(repo, ref, [finding], pack))
    with pytest.raises(ValueError, match="development origin"):
        build_knowledge_snapshot(repo, repository="test/target", target_ref=commit(repo))
