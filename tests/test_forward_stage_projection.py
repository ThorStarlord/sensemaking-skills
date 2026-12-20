"""Forward Logical-Causal stage records and deterministic projections."""
from __future__ import annotations

import copy
import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.continuity import prepare_pack as _prepare_pack
from sensemaking_skills.semantic_architecture.continuity_projection import render_owner_intent
from sensemaking_skills.semantic_architecture.forward_projection import (
    FORWARD_VIEWS,
    render_forward_view,
)
from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot


def prepare_pack(*args, **kwargs):
    """Legacy fixtures: packs prepared before the Stage 5 / Adaptive forcing contracts."""
    kwargs.setdefault("require_forcing", False)
    return _prepare_pack(*args, **kwargs)

REPOSITORY = "test/target"


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


def commit(root, message="test revision"):
    git(root, "add", ".")
    git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
        "commit", "-qm", message)
    return git(root, "rev-parse", "HEAD")


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "target"
    root.mkdir()
    git(root, "init", "-q")
    (root / "authority.md").write_text(
        "Owner purpose: durable product understanding.\n"
        "Owner constraint: keep author control.\n"
        "Product definition: serve maintainers with a local semantic store.\n"
        "Design: a guided workflow with explicit review.\n"
        "Design alternative: manual workflow only.\n"
        "Design rejected alternative: automatic selection.\n"
        "Adequacy finding: the guided workflow is adequate for the current scope.\n"
        "Architecture: a typed store with generated projections.\n"
        "Architecture alternative: standalone files.\n"
        "Alignment finding: the typed store aligns with the guided workflow.\n"
        "Roadmap: build the adaptive stage selector next.\n"
        "Roadmap alternative: defer adaptive selection.\n",
        encoding="utf-8",
    )
    (root / ".sensemaking/knowledge").mkdir(parents=True)
    commit(root)
    return root


def finding(object_id, role, statement, quote):
    return {
        "object_id": object_id,
        "record_type": "owner_intent",
        "role": role,
        "standing": "recorded_ratification",
        "statement": statement,
        "producer": "owner-intent-reconstruction",
        "consumes": [],
        "sources": [{"path": "authority.md", "quote": quote}],
        "revises": None,
        "owner_attribution": "Repository-recorded authority; not independent authentication.",
        "ratification_question": None,
    }


def forward(object_id, stage, standing, producer, statement, quote, consumes, *,
            effect, claim_ceiling, alternative_to=None, reconsider_when=None, previous_state=None,
            rationale=None):
    record = {
        "object_id": object_id,
        "record_type": "forward_stage",
        "stage": stage,
        "standing": standing,
        "statement": statement,
        "producer": producer,
        "consumes": consumes,
        "sources": [{"path": "authority.md", "quote": quote}],
        "effect": effect,
        "claim_ceiling": claim_ceiling,
        "previous_state": previous_state,
        "alternative_to": alternative_to,
        "reconsider_when": reconsider_when,
    }
    if rationale is not None:
        record["rationale"] = rationale
    return record


RATIONALE = {
    "intent_fit": "Serves the owner purpose of durable understanding but drops author control.",
    "definition_fit": "Differs in beneficiary: one-off readers instead of maintainers.",
    "prerequisites": "Needs no store; authority.md is the only verified source.",
    "comparison": "Loses because reuse across sessions matters; reopen for a one-off commission.",
}


def state(object_id, dimension, producer, statement, quote, consumes):
    return {
        "object_id": object_id,
        "record_type": "developmental_state",
        "dimension": dimension,
        "stage": "review",
        "standing": "observed",
        "statement": statement,
        "producer": producer,
        "consumes": consumes,
        "sources": [{"path": "authority.md", "quote": quote}],
        "effect": "The stage assessment is recorded for the next layer.",
        "claim_ceiling": "Source-grounded stage assessment only.",
        "previous_state": None,
    }


def write_pack(root, name, pack):
    path = root / ".sensemaking/knowledge" / name
    path.write_text(json.dumps(pack), encoding="utf-8")
    return path


def build_forward_chain(root, tmp_path):
    ref = git(root, "rev-parse", "HEAD")
    owner = prepare_pack(root, ref, [
        finding("owner-purpose", "purpose", "Develop durable product understanding.",
                "Owner purpose: durable product understanding."),
        finding("owner-constraint", "constraint", "Keep author control.",
                "Owner constraint: keep author control."),
    ])
    owner_ids = {claim["attributes"]["continuity_v1"]["object_id"]: claim["id"]
                 for claim in owner["claims"]}
    forward_pack = prepare_pack(root, ref, [
        forward("product-definition", "product-definition", "active",
                "domain-understanding-development",
                "Serve maintainers with a local semantic store.",
                "Product definition: serve maintainers with a local semantic store.",
                [owner_ids["owner-purpose"], owner_ids["owner-constraint"]],
                effect="The product boundary is defined for the next stage.",
                claim_ceiling="Definition only; no design or implementation claim."),
    ])
    definition_id = forward_pack["claims"][-1]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("product-design", "product-design", "active",
                "product-design-construction",
                "Use a guided workflow with explicit review.",
                "Design: a guided workflow with explicit review.",
                [definition_id],
                effect="The intended experience is defined for adequacy review.",
                claim_ceiling="Design choice; adequacy and architecture remain separate."),
    ], previous=forward_pack)
    design_id = forward_pack["claims"][-1]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("product-design-manual", "product-design", "deferred",
                "product-design-construction",
                "Use a manual workflow only.", "Design alternative: manual workflow only.",
                [design_id], effect="A manual alternative remains available.",
                claim_ceiling="Deferred alternative; not the active design.",
                alternative_to=design_id,
                reconsider_when="If guided workflow blocks expert control."),
        forward("product-design-auto", "product-design", "rejected",
                "product-design-construction",
                "Select automatically without explicit review.",
                "Design rejected alternative: automatic selection.",
                [design_id], effect="Automatic selection was rejected.",
                claim_ceiling="Rejected alternative; not the active design.",
                alternative_to=design_id,
                reconsider_when="If author control is explicitly withdrawn."),
    ], previous=forward_pack)
    devstate = prepare_pack(root, ref, [
        state("design-adequacy", "adequacy", "product-design-adequacy-assessment",
              "The guided workflow is adequate for the current scope.",
              "Adequacy finding: the guided workflow is adequate for the current scope.",
              [design_id]),
    ])
    adequacy_id = devstate["claims"][-1]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("product-architecture", "product-architecture", "active",
                "product-architecture-alignment-review",
                "Use a typed store with generated projections.",
                "Architecture: a typed store with generated projections.",
                [design_id, adequacy_id],
                effect="The architecture carries the active design into structure.",
                claim_ceiling="Architecture choice; implementation and alignment remain separate."),
    ], previous=forward_pack)
    architecture_id = forward_pack["claims"][-1]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("product-architecture-files", "product-architecture", "rejected",
                "product-architecture-alignment-review",
                "Use standalone files instead of the typed store.",
                "Architecture alternative: standalone files.",
                [architecture_id, design_id],
                effect="The file-only alternative was rejected.",
                claim_ceiling="Rejected alternative; not the active architecture.",
                alternative_to=architecture_id,
                reconsider_when="If the typed store cannot serve the design."),
    ], previous=forward_pack)
    devstate = prepare_pack(root, ref, [
        state("architecture-alignment", "architecture", "product-architecture-alignment-review",
              "The typed store aligns with the guided workflow.",
              "Alignment finding: the typed store aligns with the guided workflow.",
              [architecture_id]),
    ], previous=devstate)
    alignment_id = devstate["claims"][-1]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("development-roadmap", "development-roadmap", "active",
                "development-strategy-review",
                "Build the adaptive stage selector next.",
                "Roadmap: build the adaptive stage selector next.",
                [architecture_id, alignment_id],
                effect="The next development milestone is selected.",
                claim_ceiling="Roadmap only; no implementation authority."),
    ], previous=forward_pack)
    roadmap_id = forward_pack["claims"][-1]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("development-roadmap-defer", "development-roadmap", "deferred",
                "development-strategy-review",
                "Defer adaptive selection until later.",
                "Roadmap alternative: defer adaptive selection.",
                [roadmap_id, architecture_id, alignment_id],
                effect="Adaptive selection remains deferred.",
                claim_ceiling="Deferred alternative; not the active roadmap.",
                alternative_to=roadmap_id,
                reconsider_when="If a live target needs stage selection earlier."),
    ], previous=forward_pack)
    write_pack(root, "owner-intent.json", owner)
    write_pack(root, "forward-stages.json", forward_pack)
    write_pack(root, "development-state.json", devstate)
    commit(root)
    ref = git(root, "rev-parse", "HEAD")
    db = tmp_path / "index.sqlite"
    snapshot = build_knowledge_snapshot(root, repository=REPOSITORY, target_ref=ref)
    store_snapshot(db, snapshot, source_root=root)
    payload = query_knowledge(
        db, repository=REPOSITORY, target_ref=ref,
        operation="continuity-context", limit=250, complete=True,
    )
    return {
        "ref": ref, "db": db, "payload": payload,
        "owner": owner_ids, "definition": definition_id, "design": design_id,
        "adequacy": adequacy_id, "architecture": architecture_id,
        "alignment": alignment_id, "roadmap": roadmap_id,
    }


def test_forward_stage_projection_and_cli(repo, tmp_path):
    built = build_forward_chain(repo, tmp_path)
    payload = built["payload"]
    assert payload["truncated"] is False
    assert payload["continuity"]["owner_ratification_queue"] == []
    relations = {(r["subject"], r["predicate"], r["object"]) for r in payload["relations"]}
    assert (built["design"], "derived_from", built["definition"]) in relations
    assert (built["architecture"], "derived_from", built["design"]) in relations
    assert (built["architecture"], "derived_from", built["adequacy"]) in relations
    assert (built["roadmap"], "derived_from", built["architecture"]) in relations
    assert (built["roadmap"], "derived_from", built["alignment"]) in relations
    assert render_owner_intent(payload).startswith("# Living owner intent")
    for view in FORWARD_VIEWS:
        rendered = render_forward_view(payload, view)
        assert "Do not edit this view." in rendered
        assert "## Consumed records and context" in rendered
        assert "## Deferred or rejected alternatives" in rendered
    design_text = render_forward_view(payload, "product-design")
    assert built["design"] in design_text
    assert built["definition"] in design_text
    assert built["adequacy"] in design_text
    assert "Adequacy finding: the guided workflow is adequate" in design_text
    assert "If guided workflow blocks expert control." in design_text
    assert "If author control is explicitly withdrawn." in design_text
    assert "Deferred or rejected alternatives" in design_text
    assert render_forward_view(payload, "product-design") == design_text
    invalid = copy.deepcopy(payload)
    design_claim = next(claim for claim in invalid["claims"] if claim["id"] == built["design"])
    design_claim["attributes"]["continuity_v1"]["consumes"] = [built["owner"]["owner-purpose"]]
    with pytest.raises(ValueError, match="must consume the active product-definition"):
        render_forward_view(invalid, "product-design")

    output = tmp_path / "product-design.md"
    runner = CliRunner()
    args = ["semantic", "forward-render", "--db", str(built["db"]),
            "--repository", REPOSITORY, "--target-ref", built["ref"],
            "--stage", "product-design", "--output", str(output)]
    assert runner.invoke(cli, args + ["--check"]).exit_code != 0
    result = runner.invoke(cli, args)
    assert result.exit_code == 0, result.output
    assert output.read_text(encoding="utf-8") == design_text
    assert runner.invoke(cli, args + ["--check"]).exit_code == 0
    assert "SEMANTIC_FORWARD_PROJECTION_RENDERED" in result.output


def test_forward_alternative_requires_reconsideration_trigger(repo):
    ref = git(repo, "rev-parse", "HEAD")
    invalid = forward(
        "product-design-manual", "product-design", "deferred",
        "product-design-construction", "Manual workflow only.",
        "Design alternative: manual workflow only.",
        ["stage:missing"], effect="Manual option.", claim_ceiling="Alternative.",
        alternative_to="stage:missing", reconsider_when=None,
    )
    with pytest.raises(ValueError, match="invalid forward stage alternative"):
        prepare_pack(repo, ref, [invalid])


def test_forward_stage_successor_supersedes_previous_active(repo, tmp_path):
    ref = git(repo, "rev-parse", "HEAD")
    owner = prepare_pack(repo, ref, [
        finding("owner-purpose", "purpose", "Develop durable product understanding.",
                "Owner purpose: durable product understanding."),
    ])
    owner_id = owner["claims"][0]["id"]
    forward_pack = prepare_pack(repo, ref, [
        forward("product-definition", "product-definition", "active",
                "domain-understanding-development", "First definition.",
                "Product definition: serve maintainers with a local semantic store.",
                [owner_id], effect="First definition.", claim_ceiling="Definition only."),
    ])
    first_id = forward_pack["claims"][0]["id"]
    forward_pack = prepare_pack(repo, ref, [
        forward("product-definition", "product-definition", "active",
                "domain-understanding-development", "Revised definition.",
                "Product definition: serve maintainers with a local semantic store.",
                [owner_id], effect="Revised definition.", claim_ceiling="Definition only.",
                previous_state=first_id),
    ], previous=forward_pack)
    second_id = forward_pack["claims"][-1]["id"]
    write_pack(repo, "owner-intent.json", owner)
    write_pack(repo, "forward-stages.json", forward_pack)
    commit(repo)
    ref = git(repo, "rev-parse", "HEAD")
    db = tmp_path / "successor.sqlite"
    snapshot = build_knowledge_snapshot(repo, repository=REPOSITORY, target_ref=ref)
    store_snapshot(db, snapshot, source_root=repo)
    payload = query_knowledge(
        db, repository=REPOSITORY, target_ref=ref,
        operation="continuity-context", limit=250, complete=True,
    )
    assert second_id in payload["continuity"]["current_ids"]
    assert first_id not in payload["continuity"]["current_ids"]
    assert "Revised definition." in render_forward_view(payload, "product-definition")


def test_forward_alternative_successor_supersedes_previous_alternative(repo, tmp_path):
    ref = git(repo, "rev-parse", "HEAD")
    owner = prepare_pack(repo, ref, [
        finding("owner-purpose", "purpose", "Develop durable product understanding.",
                "Owner purpose: durable product understanding."),
    ])
    owner_id = owner["claims"][0]["id"]
    forward_pack = prepare_pack(repo, ref, [
        forward("product-definition", "product-definition", "active",
                "domain-understanding-development", "First definition.",
                "Product definition: serve maintainers with a local semantic store.",
                [owner_id], effect="First definition.", claim_ceiling="Definition only."),
    ])
    first_active = forward_pack["claims"][0]["id"]
    forward_pack = prepare_pack(repo, ref, [
        forward("product-definition-history", "product-definition", "deferred",
                "domain-understanding-development",
                "Keep the prior definition only in prose instead of a typed local record.",
                "Product definition: serve maintainers with a local semantic store.",
                [first_active], effect="A prose-only definition alternative.",
                claim_ceiling="Deferred alternative; not the active definition.",
                alternative_to=first_active,
                reconsider_when="The owner commissions a one-off definition with no durable reuse.",
                rationale=RATIONALE),
    ], previous=forward_pack)
    first_alternative = forward_pack["claims"][-1]["id"]
    forward_pack = prepare_pack(repo, ref, [
        forward("product-definition", "product-definition", "active",
                "domain-understanding-development", "Revised definition.",
                "Product definition: serve maintainers with a local semantic store.",
                [owner_id], effect="Revised definition.", claim_ceiling="Definition only.",
                previous_state=first_active),
    ], previous=forward_pack)
    second_active = forward_pack["claims"][-1]["id"]
    forward_pack = prepare_pack(repo, ref, [
        forward("product-definition-history", "product-definition", "deferred",
                "domain-understanding-development",
                "Retain the definition as prose while the revised typed definition is active.",
                "Product definition: serve maintainers with a local semantic store.",
                [second_active], effect="A revised prose-only definition alternative.",
                claim_ceiling="Deferred alternative; not the active definition.",
                alternative_to=second_active,
                reconsider_when="The owner retires typed continuity for this stage.",
                previous_state=first_alternative, rationale=RATIONALE),
    ], previous=forward_pack)
    second_alternative = forward_pack["claims"][-1]["id"]
    write_pack(repo, "owner-intent.json", owner)
    write_pack(repo, "forward-stages.json", forward_pack)
    commit(repo)
    ref = git(repo, "rev-parse", "HEAD")
    db = tmp_path / "alternative-successor.sqlite"
    snapshot = build_knowledge_snapshot(repo, repository=REPOSITORY, target_ref=ref)
    store_snapshot(db, snapshot, source_root=repo)
    payload = query_knowledge(
        db, repository=REPOSITORY, target_ref=ref,
        operation="continuity-context", limit=250, complete=True,
    )
    current = set(payload["continuity"]["current_ids"])
    assert {second_active, second_alternative} <= current
    assert first_active not in current and first_alternative not in current
    rendered = render_forward_view(payload, "product-definition")
    assert "Revised definition." in rendered
    assert "product-definition-history" in rendered


def test_downstream_build_state_does_not_block_forward_handoff(repo, tmp_path):
    """Build/verify records citing a stage are not unresolved findings (Auteur #11)."""
    built = build_forward_chain(repo, tmp_path)
    ref = built["ref"]
    (repo / "authority.md").write_text(
        (repo / "authority.md").read_text(encoding="utf-8")
        + "Build result: the definition was exercised in construction.\n", encoding="utf-8")
    ref = commit(repo)
    downstream = state("definition-build", "capability", "build-loop",
                       "The product definition was exercised in construction.",
                       "Build result: the definition was exercised in construction.",
                       [built["definition"]])
    downstream["stage"] = "build"
    path = repo / ".sensemaking/knowledge/development-state.json"
    pack = prepare_pack(repo, ref, [downstream], previous=json.loads(path.read_text(encoding="utf-8")))
    write_pack(repo, "development-state.json", pack)
    ref = commit(repo)
    db = tmp_path / "downstream.sqlite"
    store_snapshot(db, build_knowledge_snapshot(repo, repository=REPOSITORY, target_ref=ref), source_root=repo)
    payload = query_knowledge(db, repository=REPOSITORY, target_ref=ref,
                              operation="continuity-context", limit=250, complete=True)
    for view in FORWARD_VIEWS:
        render_forward_view(payload, view)  # must not demand supersession
    # A review-stage finding against the same stage still has to be consumed.
    review = state("definition-review", "capability", "domain-review",
                   "The product definition was exercised in construction.",
                   "Build result: the definition was exercised in construction.",
                   [built["definition"]])
    pack = prepare_pack(repo, ref, [review], previous=pack)
    write_pack(repo, "development-state.json", pack)
    ref = commit(repo)
    db2 = tmp_path / "review.sqlite"
    store_snapshot(db2, build_knowledge_snapshot(repo, repository=REPOSITORY, target_ref=ref), source_root=repo)
    payload = query_knowledge(db2, repository=REPOSITORY, target_ref=ref,
                              operation="continuity-context", limit=250, complete=True)
    with pytest.raises(ValueError, match="must consume all current findings"):
        render_forward_view(payload, "product-design")
