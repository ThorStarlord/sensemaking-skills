"""Adaptive Stage-Selection records, deterministic inputs, projection and packaging."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.adaptive_selection import (
    adaptive_inputs,
    render_adaptive_view,
)
from sensemaking_skills.semantic_architecture.continuity import (
    PROFILE,
    prepare_pack as _prepare_pack,
    verify_pins,
)
from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot


def prepare_pack(*args, **kwargs):
    """Legacy fixtures: packs prepared before the Stage 5 / Adaptive forcing contracts."""
    kwargs.setdefault("require_forcing", False)
    return _prepare_pack(*args, **kwargs)

REPOSITORY = "test/target"
ROOT = Path(__file__).resolve().parents[1]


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
        "Adequacy finding: the guided workflow is adequate for the current scope.\n"
        "Architecture: a typed store with generated projections.\n"
        "Alignment finding: the typed store aligns with the guided workflow.\n"
        "Roadmap: build the adaptive stage selector next.\n"
        "Adaptive advance evidence: the guided design holds and the next stage is ready.\n"
        "Adaptive execute evidence: architecture and alignment support a bounded construction step.\n"
        "Adaptive reconsider evidence: the manual-workflow reconsideration trigger fired.\n"
        "Adaptive return evidence: build evidence contradicted the guided design assumption.\n"
        "Adaptive owner evidence: a product intent conflict needs owner confirmation.\n"
        "Trigger observed: a live manual workflow restored expert control.\n"
        "Contradiction observed: build tests contradicted the guided design assumption.\n"
        "Owner clarification evidence: should the next milestone prioritize Adaptive selection?\n",
        encoding="utf-8",
    )
    (root / ".sensemaking/knowledge").mkdir(parents=True)
    commit(root)
    return root


def intent(object_id, role, statement, quote):
    return {
        "object_id": object_id, "record_type": "owner_intent", "role": role,
        "standing": "recorded_ratification", "statement": statement,
        "producer": "owner-intent-reconstruction", "consumes": [],
        "sources": [{"path": "authority.md", "quote": quote}],
        "revises": None, "owner_attribution": "Repository-recorded authority; not independent authentication.",
        "ratification_question": None,
    }


def question(object_id, statement, quote, ratification_question):
    return {
        "object_id": object_id, "record_type": "owner_intent", "role": "question",
        "standing": "unresolved", "statement": statement,
        "producer": "owner-intent-reconstruction", "consumes": [],
        "sources": [{"path": "authority.md", "quote": quote}],
        "revises": None,
        "owner_attribution": "Agent-raised plain-language owner question; no owner answer is inferred.",
        "ratification_question": ratification_question,
    }


def forward(object_id, stage, standing, producer, statement, quote, consumes, *,
            effect="Stage effect.", claim_ceiling="Stage ceiling.",
            alternative_to=None, reconsider_when=None):
    return {
        "object_id": object_id, "record_type": "forward_stage", "stage": stage,
        "standing": standing, "statement": statement, "producer": producer,
        "consumes": consumes, "sources": [{"path": "authority.md", "quote": quote}],
        "effect": effect, "claim_ceiling": claim_ceiling, "previous_state": None,
        "alternative_to": alternative_to, "reconsider_when": reconsider_when,
    }


def state(object_id, dimension, producer, statement, quote, consumes):
    return {
        "object_id": object_id, "record_type": "developmental_state", "dimension": dimension,
        "stage": "review", "standing": "observed", "statement": statement,
        "producer": producer, "consumes": consumes,
        "sources": [{"path": "authority.md", "quote": quote}],
        "effect": "The finding is recorded for the next layer.",
        "claim_ceiling": "Source-grounded finding only.", "previous_state": None,
    }


def selection(object_id, disposition, target, quote, consumes, *, alternative_ref=None,
              previous_state=None, reconsider_when="If the grounding evidence changes."):
    return {
        "object_id": object_id, "record_type": "adaptive_selection", "standing": "selected",
        "disposition": disposition, "target": target, "alternative_ref": alternative_ref,
        "statement": f"Select {disposition} toward {target}.",
        "producer": "using-sensemaking", "consumes": consumes,
        "sources": [{"path": "authority.md", "quote": quote}],
        "effect": "Records the warranted next stage responsibility.",
        "claim_ceiling": "A declared selection, not implementation authority or beneficiary benefit.",
        "previous_state": previous_state, "reconsider_when": reconsider_when,
    }


def write_pack(root, name, pack):
    path = root / ".sensemaking/knowledge" / name
    path.write_text(json.dumps(pack), encoding="utf-8")
    return path


def build_context(root, tmp_path):
    ref = git(root, "rev-parse", "HEAD")
    owner = prepare_pack(root, ref, [
        intent("owner-purpose", "purpose", "Develop durable product understanding.",
               "Owner purpose: durable product understanding."),
        intent("owner-constraint", "constraint", "Keep author control.",
               "Owner constraint: keep author control."),
        question("owner-adaptive-priority-question",
                 "Should the next milestone prioritize Adaptive selection?",
                 "Owner clarification evidence: should the next milestone prioritize Adaptive selection?",
                 "Should the next milestone prioritize Adaptive selection? Answer yes or no."),
    ])
    owner_ids = {claim["attributes"][PROFILE]["object_id"]: claim["id"] for claim in owner["claims"]}
    forward_pack = prepare_pack(root, ref, [
        forward("product-definition", "product-definition", "active",
                "domain-understanding-development",
                "Serve maintainers with a local semantic store.",
                "Product definition: serve maintainers with a local semantic store.",
                [owner_ids["owner-purpose"], owner_ids["owner-constraint"]],
                effect="The product boundary is defined.", claim_ceiling="Definition only."),
    ])
    definition_id = forward_pack["claims"][-1]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("product-design", "product-design", "active", "product-design-construction",
                "Use a guided workflow with explicit review.",
                "Design: a guided workflow with explicit review.",
                [definition_id], effect="The intended experience is defined.",
                claim_ceiling="Design choice only."),
    ], previous=forward_pack)
    design_id = forward_pack["claims"][-1]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("product-design-manual", "product-design", "deferred", "product-design-construction",
                "Use a manual workflow only.", "Design alternative: manual workflow only.",
                [design_id], effect="A manual alternative remains available.",
                claim_ceiling="Deferred alternative; not the active design.",
                alternative_to=design_id,
                reconsider_when="If guided workflow blocks expert control."),
    ], previous=forward_pack)
    manual_id = forward_pack["claims"][-1]["id"]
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
                [design_id, adequacy_id], effect="The architecture carries the active design.",
                claim_ceiling="Architecture choice only."),
    ], previous=forward_pack)
    architecture_id = forward_pack["claims"][-1]["id"]
    devstate = prepare_pack(root, ref, [
        state("architecture-alignment", "architecture", "product-architecture-alignment-review",
              "The typed store aligns with the guided workflow.",
              "Alignment finding: the typed store aligns with the guided workflow.",
              [architecture_id]),
        state("manual-trigger-observed", "evidence", "using-sensemaking",
              "A live manual workflow restored expert control.",
              "Trigger observed: a live manual workflow restored expert control.",
              [manual_id, design_id]),
        state("guided-design-contradicted", "adequacy", "using-sensemaking",
              "Build tests contradicted the guided design assumption.",
              "Contradiction observed: build tests contradicted the guided design assumption.",
              [design_id, architecture_id]),
    ], previous=devstate)
    alignment_id = devstate["claims"][(-3)]["id"]
    trigger_id = devstate["claims"][(-2)]["id"]
    contradiction_id = devstate["claims"][(-1)]["id"]
    forward_pack = prepare_pack(root, ref, [
        forward("development-roadmap", "development-roadmap", "active",
                "development-strategy-review", "Build the adaptive stage selector next.",
                "Roadmap: build the adaptive stage selector next.",
                [architecture_id, alignment_id], effect="The next development milestone is selected.",
                claim_ceiling="Roadmap only; no implementation authority."),
    ], previous=forward_pack)
    roadmap_id = forward_pack["claims"][-1]["id"]
    adaptive = prepare_pack(root, ref, [
        selection("advance-to-design", "advance-forward", "product-design",
                  "Adaptive advance evidence: the guided design holds and the next stage is ready.",
                  [definition_id, owner_ids["owner-purpose"]]),
        selection("execute-construction", "execute", "construction",
                  "Adaptive execute evidence: architecture and alignment support a bounded construction step.",
                  [architecture_id, alignment_id, roadmap_id]),
        selection("reconsider-manual-design", "reconsider-alternative", "product-design",
                  "Adaptive reconsider evidence: the manual-workflow reconsideration trigger fired.",
                  [manual_id, design_id, trigger_id], alternative_ref=manual_id),
        selection("return-to-design", "return-upstream", "product-design",
                  "Adaptive return evidence: build evidence contradicted the guided design assumption.",
                  [design_id, architecture_id, contradiction_id]),
        selection("confirm-product-intent", "owner-question", "owner-intent",
                  "Adaptive owner evidence: a product intent conflict needs owner confirmation.",
                  [owner_ids["owner-adaptive-priority-question"]]),
    ])
    write_pack(root, "owner-intent.json", owner)
    write_pack(root, "forward-stages.json", forward_pack)
    write_pack(root, "development-state.json", devstate)
    write_pack(root, "adaptive-selections.json", adaptive)
    commit(root)
    ref = git(root, "rev-parse", "HEAD")
    db = tmp_path / "index.sqlite"
    snapshot = build_knowledge_snapshot(root, repository=REPOSITORY, target_ref=ref)
    store_snapshot(db, snapshot, source_root=root)
    payload = query_knowledge(
        db, repository=REPOSITORY, target_ref=ref, operation="adaptive-context",
        limit=250, complete=True,
    )
    return {
        "ref": ref, "db": db, "payload": payload, "owner": owner_ids,
        "definition": definition_id, "design": design_id, "manual": manual_id,
        "adequacy": adequacy_id, "architecture": architecture_id,
        "alignment": alignment_id, "trigger": trigger_id,
        "contradiction": contradiction_id, "roadmap": roadmap_id,
        "adaptive": adaptive,
    }


def test_adaptive_context_exposes_all_dispositions_and_inputs(repo, tmp_path):
    built = build_context(repo, tmp_path)
    payload = built["payload"]
    assert payload["operation"] == "adaptive-context"
    assert payload["truncated"] is False
    adaptive = payload["adaptive"]
    assert [item["stage"] for item in adaptive["active_stages"]] == [
        "product-definition", "product-design", "product-architecture", "development-roadmap",
    ]
    assert adaptive["next_forward_stage"] is None
    assert {item["id"] for item in adaptive["deferred_alternatives"]} == {built["manual"]}
    assert adaptive["deferred_alternatives"][0]["reconsider_when"] == (
        "If guided workflow blocks expert control."
    )
    assert {item["id"] for item in adaptive["developmental_states"]} == {
        built["adequacy"], built["alignment"], built["trigger"], built["contradiction"],
    }
    assert adaptive["pending_owner_questions"] == [{
        "id": built["owner"]["owner-adaptive-priority-question"],
        "question": "Should the next milestone prioritize Adaptive selection? Answer yes or no.",
    }]
    assert {item["disposition"] for item in adaptive["current_selections"]} == {
        "advance-forward", "execute", "reconsider-alternative", "return-upstream", "owner-question",
    }
    reconsider = next(item for item in adaptive["current_selections"]
                      if item["disposition"] == "reconsider-alternative")
    assert reconsider["alternative_ref"] == built["manual"]
    assert built["trigger"] in built["payload"]["continuity"]["current_ids"]
    return_selection = next(item for item in adaptive["current_selections"]
                            if item["disposition"] == "return-upstream")
    assert return_selection["target"] == "product-design"
    assert built["contradiction"] in payload["continuity"]["current_ids"]
    relations = {(r["subject"], r["predicate"], r["object"]) for r in payload["relations"]}
    for claim in built["adaptive"]["claims"]:
        profile = claim["attributes"][PROFILE]
        for consumed in profile["consumes"]:
            assert (claim["id"], "references", consumed) in relations
    for claim in payload["claims"]:
        verify_pins(repo, claim["attributes"][PROFILE], built["ref"])


def test_adaptive_projection_and_cli_round_trip(repo, tmp_path):
    built = build_context(repo, tmp_path)
    payload = built["payload"]
    rendered = render_adaptive_view(payload)
    assert rendered.startswith("# Adaptive stage selection")
    assert "Do not edit this view." in rendered
    assert "## Current adaptive selections" in rendered
    assert "## Selection inputs" in rendered
    assert "**advance-forward**; target: **product-design**" in rendered
    assert "Deferred or rejected alternatives" in rendered
    assert "If guided workflow blocks expert control." in rendered
    assert render_adaptive_view(payload) == rendered
    for claim in built["adaptive"]["claims"]:
        assert claim["id"] in rendered

    output = tmp_path / "adaptive-stage-selection.md"
    runner = CliRunner()
    base = ["semantic", "adaptive-render", "--db", str(built["db"]),
            "--repository", REPOSITORY, "--target-ref", built["ref"], "--output", str(output)]
    assert runner.invoke(cli, base + ["--check"]).exit_code != 0
    result = runner.invoke(cli, base)
    assert result.exit_code == 0, result.output
    assert output.read_text(encoding="utf-8") == rendered
    assert runner.invoke(cli, base + ["--check"]).exit_code == 0
    output.write_text("stale\n", encoding="utf-8")
    assert runner.invoke(cli, base + ["--check"]).exit_code != 0

    query = runner.invoke(cli, [
        "semantic", "knowledge-query", "--db", str(built["db"]), "--repository", REPOSITORY,
        "--target-ref", built["ref"], "--operation", "adaptive-context", "--complete", "--json",
    ])
    assert query.exit_code == 0, query.output
    assert json.loads(query.output)["adaptive"]["next_forward_stage"] is None
    bounded = runner.invoke(cli, [
        "semantic", "knowledge-query", "--db", str(built["db"]), "--repository", REPOSITORY,
        "--target-ref", built["ref"], "--operation", "snapshot", "--complete",
    ])
    assert bounded.exit_code != 0


def test_adaptive_selection_requires_valid_disposition_and_trigger(repo):
    ref = git(repo, "rev-parse", "HEAD")
    bad = [
        selection("ask", "owner-question", "owner-intent", "Owner constraint: keep author control.",
                  ["intent:missing"], reconsider_when=None),
        selection("reconsider", "reconsider-alternative", "product-design",
                  "Owner purpose: durable product understanding.",
                  ["stage:missing"]),
        selection("execute", "execute", "product-design",
                  "Owner constraint: keep author control.", ["stage:missing"]),
    ]
    for finding in bad:
        with pytest.raises(ValueError, match="invalid adaptive selection"):
            prepare_pack(repo, ref, [finding])


def test_adaptive_selection_successor_supersedes_previous(repo, tmp_path):
    ref = git(repo, "rev-parse", "HEAD")
    owner = prepare_pack(repo, ref, [
        intent("owner-purpose", "purpose", "Develop durable product understanding.",
               "Owner purpose: durable product understanding."),
    ])
    owner_id = owner["claims"][0]["id"]
    first = prepare_pack(repo, ref, [
        selection("next-responsibility", "execute", "construction",
                  "Adaptive execute evidence: architecture and alignment support a bounded construction step.",
                  [owner_id]),
    ])
    first_id = first["claims"][0]["id"]
    second = prepare_pack(repo, ref, [
        selection("next-responsibility", "advance-forward", "product-definition",
                  "Adaptive advance evidence: the guided design holds and the next stage is ready.",
                  [owner_id], previous_state=first_id),
    ], previous=first)
    second_id = second["claims"][-1]["id"]
    assert second_id != first_id
    write_pack(repo, "owner-intent.json", owner)
    write_pack(repo, "adaptive-selections.json", second)
    commit(repo)
    ref = git(repo, "rev-parse", "HEAD")
    db = tmp_path / "index.sqlite"
    snapshot = build_knowledge_snapshot(repo, repository=REPOSITORY, target_ref=ref)
    store_snapshot(db, snapshot, source_root=repo)
    payload = query_knowledge(
        db, repository=REPOSITORY, target_ref=ref, operation="adaptive-context", limit=250, complete=True,
    )
    assert [item["id"] for item in payload["adaptive"]["current_selections"]] == [second_id]
    assert second_id in payload["continuity"]["current_ids"]
    assert first_id not in payload["continuity"]["current_ids"]
    assert payload["adaptive"]["current_selections"][0]["previous_state"] == first_id
    relations = {(r["subject"], r["predicate"], r["object"]) for r in payload["relations"]}
    assert (second_id, "supersedes", first_id) in relations


def test_setup_skills_installs_the_adaptive_contract(tmp_path):
    from sensemaking_skills.setup_skills import find_skills_in_package, setup_skill_profile

    source = ROOT / "skills"
    assert "using-sensemaking" in find_skills_in_package(source)
    target = tmp_path / "installed"
    assert setup_skill_profile(
        target="custom", skills_dir=str(target), profile="entrypoint",
    ) is True
    installed = target / "using-sensemaking" / "references" / "adaptive-stage-selection-v1.md"
    assert installed.is_file()
    assert installed.read_bytes() == (
        source / "using-sensemaking" / "references" / "adaptive-stage-selection-v1.md"
    ).read_bytes()
    assert "adaptive-stage-selection-v1.md" in (
        target / "using-sensemaking" / "SKILL.md"
    ).read_text(encoding="utf-8")
    assert (target / "repository-semantic-steward" / "references" / "continuity.md").is_file()


def test_adaptive_selection_successor_may_rename_object(repo, tmp_path):
    """A Series-era identity need not stick to a Studio-era selection (Auteur #7)."""
    ref = git(repo, "rev-parse", "HEAD")
    owner = prepare_pack(repo, ref, [
        intent("owner-purpose", "purpose", "Develop durable product understanding.",
               "Owner purpose: durable product understanding."),
    ])
    owner_id = owner["claims"][0]["id"]
    first = prepare_pack(repo, ref, [
        selection("series-authority-disclosure", "execute", "construction",
                  "Adaptive execute evidence: architecture and alignment support a bounded construction step.",
                  [owner_id]),
    ])
    first_id = first["claims"][0]["id"]
    second = prepare_pack(repo, ref, [
        selection("studio-next-responsibility", "advance-forward", "product-definition",
                  "Adaptive advance evidence: the guided design holds and the next stage is ready.",
                  [owner_id], previous_state=first_id),
    ], previous=first)
    second_id = second["claims"][-1]["id"]
    write_pack(repo, "owner-intent.json", owner)
    write_pack(repo, "adaptive-selections.json", second)
    commit(repo)
    ref = git(repo, "rev-parse", "HEAD")
    db = tmp_path / "index.sqlite"
    store_snapshot(db, build_knowledge_snapshot(repo, repository=REPOSITORY, target_ref=ref), source_root=repo)
    payload = query_knowledge(
        db, repository=REPOSITORY, target_ref=ref, operation="adaptive-context", limit=250, complete=True,
    )
    current = payload["adaptive"]["current_selections"]
    assert [item["object_id"] for item in current] == ["studio-next-responsibility"]
    assert current[0]["previous_state"] == first_id
    relations = {(r["subject"], r["predicate"], r["object"]) for r in payload["relations"]}
    assert (second_id, "supersedes", first_id) in relations


def test_adaptive_context_is_a_query_operation_hint():
    from click.testing import CliRunner
    from sensemaking_skills.cli import cli

    result = CliRunner().invoke(cli, ["semantic", "adaptive-context"])
    assert result.exit_code == 2
    assert "--operation adaptive-context --complete" in result.output
