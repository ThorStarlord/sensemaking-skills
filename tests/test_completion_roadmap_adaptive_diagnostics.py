"""Stage 5 multi-horizon roadmap, Adaptive diagnostics and non-substantive enrichment."""
from __future__ import annotations

import copy
import json

import pytest

from sensemaking_skills.semantic_architecture.adaptive_selection import render_adaptive_view
from sensemaking_skills.semantic_architecture.continuity import PROFILE, prepare_pack
from sensemaking_skills.semantic_architecture.forward_projection import FORWARD_VIEWS, render_forward_view
from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot
from sensemaking_skills.semantic_architecture.owner_brief import render_owner_brief

from test_forward_stage_projection import (  # noqa: F401
    REPOSITORY, build_forward_chain, commit, repo, write_pack,
)


def rationale(tag):
    return {
        "intent_fit": f"{tag} serves the owner purpose of durable product understanding.",
        "definition_fit": f"{tag} advances the maintainer-facing local semantic store.",
        "prerequisites": f"{tag} needs the typed store and projections already verified in code.",
        "comparison": f"{tag} was compared on completion speed and adapter debt across horizons.",
    }


def completion_roadmap():
    def trajectory(name, steps):
        return {
            "name": name, "steps": steps, "rationale": rationale(name),
            "ceiling": {
                "adapter_debt_risk": f"{name} adds at most one adapter at the projection boundary.",
                "harder_later": f"{name} makes later horizon migrations of the store schema costlier.",
                "pivot_condition": f"{name} pivots when a second adapter is needed at the same seam.",
            },
        }
    return {
        "horizons": [
            {"horizon": "horizon-1", "outcome": "A working adaptive stage selector on real packs.",
             "steps": ["Build the selector against the typed continuity store."],
             "builds_toward": "Gives every later horizon a routing decision to evaluate."},
            {"horizon": "horizon-2", "outcome": "Evidence that maintainers find the routing useful.",
             "steps": ["Run a cold-start maintainer trial on an external repository."],
             "builds_toward": "Replaces code-only verification with real outcome evidence."},
            {"horizon": "completion", "outcome": "A usable product maintainers rely on across repos.",
             "steps": ["Package, document and support the selector for external maintainers."],
             "builds_toward": "This is the complete, usable product the definition promises."},
        ],
        "trajectories": [
            trajectory("seam-first", ["Stabilize the store seam before adding views.",
                                      "Build the selector on the stabilized seam."]),
            trajectory("adapter-probe", ["Ship a thin adapter probe to real packs quickly.",
                                         "Refactor the seam once the probe shows the need."]),
            trajectory("trial-gate", ["Run a maintainer trial on the current build first.",
                                      "Build only what the trial shows is missing."]),
        ],
        "selected_trajectory": "seam-first",
    }


def diagnostics(audit, disposition="execute", target="construction"):
    return {
        "reality_check": {"verdict": "mixed", "evidence": [
            "Two recent cycles added projection adapters at the same store boundary."]},
        "outcome_evidence": {
            "code_verification": "Unit tests and renders pass for every recorded stage.",
            "real_outcome_data": "No maintainer or external evaluator has used the selector yet.",
            "real_outcome_observations": 0,
        },
        "assumption_audit": audit,
        "competing_moves": [
            {"disposition": disposition, "target": target,
             "move": "Build the next selector increment on the stabilized seam.",
             "rationale": rationale("Execute")},
            {"disposition": "return-upstream", "target": "product-architecture",
             "move": "Stop adding adapters and revise the store architecture first.",
             "rationale": rationale("Return")},
            {"disposition": "execute", "target": "verification",
             "move": "Pause coding and run an empirical maintainer outcome trial.",
             "rationale": rationale("Trial")},
        ],
        "guardrail": {
            "condition": "A second adapter is needed at the same store seam in the next cycle.",
            "response": "Stop coding and return upstream to Product Architecture.",
        },
    }


def full_audit(claims):
    profiles = {c["id"]: c["attributes"][PROFILE] for c in claims}
    old = {p.get("previous_state") for p in profiles.values() if p.get("previous_state")}
    return [
        {"subject": i, "check": "assumption" if p["standing"] == "active" else "reconsider_when",
         "status": "held", "evidence": "Checked against the current source and recent cycles."}
        for i, p in sorted(profiles.items())
        if p["record_type"] == "forward_stage" and i not in old
    ]


def selection(consumes, diag):
    return {
        "object_id": "next-responsibility", "record_type": "adaptive_selection",
        "standing": "selected", "disposition": "execute", "target": "construction",
        "alternative_ref": None, "statement": "Build the adaptive stage selector now.",
        "producer": "using-sensemaking", "consumes": consumes,
        "sources": [{"path": "authority.md", "quote": "Roadmap: build the adaptive stage selector next."}],
        "effect": "Selects construction.", "claim_ceiling": "Selection only.",
        "previous_state": None, "reconsider_when": "If a live target needs a different stage.",
        "diagnostics": diag,
    }


def packs(root):
    knowledge = root / ".sensemaking/knowledge"
    return {p.name: json.loads(p.read_text(encoding="utf-8")) for p in knowledge.glob("*.json")}


def all_claims(root):
    return [c for pack in packs(root).values() for c in pack["claims"]]


def successor(claim, ref_root, **changes):
    """A finding that supersedes ``claim``, re-citing its sources."""
    profile = copy.deepcopy(claim["attributes"][PROFILE])
    profile["sources"] = [{"path": s["path"], "quote": s["quote"]} for s in profile["sources"]]
    profile["previous_state"] = claim["id"]
    profile["statement"] = claim["statement"]
    profile.update(changes)
    return profile


def index(root, tmp_path, name, operation="continuity-context"):
    ref = commit(root)
    db = tmp_path / f"{name}.sqlite"
    store_snapshot(db, build_knowledge_snapshot(root, repository=REPOSITORY, target_ref=ref),
                   source_root=root)
    return query_knowledge(db, repository=REPOSITORY, target_ref=ref, operation=operation,
                           limit=250, complete=True), db, ref


def claim_by_id(root, identifier):
    return next(c for c in all_claims(root) if c["id"] == identifier)


# --- Part 3: non-substantive upstream enrichment (Auteur #867 scenario) ---------

def test_stage2_rationale_enrichment_keeps_stages_3_and_4_valid(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    forward = packs(repo)["forward-stages.json"]
    definition = claim_by_id(repo, built["definition"])
    enriched = successor(definition, repo, rationale=rationale("Maintainers"))
    forward = prepare_pack(repo, built["ref"], [enriched], previous=forward)
    write_pack(repo, "forward-stages.json", forward)
    payload, _, _ = index(repo, tmp_path, "enriched")
    current = set(payload["continuity"]["current_ids"])
    assert built["definition"] not in current
    for view in FORWARD_VIEWS:  # Stages 3-5 still consume the enriched predecessor.
        render_forward_view(payload, view)
    assert "Maintainers serves the owner purpose" in render_owner_brief(payload)

    # A fresh review of the enriched record does not force Stage 3 to be re-authored.
    devstate = packs(repo)["development-state.json"]
    enriched_id = forward["claims"][-1]["id"]
    devstate = prepare_pack(repo, built["ref"], [{
        "object_id": "definition-enrichment-review", "record_type": "developmental_state",
        "dimension": "evidence", "stage": "review", "standing": "reviewed",
        "statement": "The added rationale is consistent with the unchanged definition.",
        "producer": "fresh-context-substantive-review", "consumes": [enriched_id],
        "sources": [{"path": "authority.md", "quote": "Product definition: serve maintainers with a local semantic store."}],
        "effect": "Enrichment reviewed.", "claim_ceiling": "Review of added reasoning only.",
        "previous_state": None,
    }], previous=devstate)
    write_pack(repo, "development-state.json", devstate)
    payload, _, _ = index(repo, tmp_path, "reviewed")
    render_forward_view(payload, "product-design")


def test_substantive_stage2_change_still_invalidates_downstream(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    forward = packs(repo)["forward-stages.json"]
    definition = claim_by_id(repo, built["definition"])
    changed = successor(definition, repo, effect="A different product boundary is defined.")
    write_pack(repo, "forward-stages.json", prepare_pack(repo, built["ref"], [changed], previous=forward))
    payload, _, _ = index(repo, tmp_path, "changed")
    with pytest.raises(ValueError, match="must consume the active product-definition"):
        render_forward_view(payload, "product-design")


# --- Part 1: Stage 5 multi-horizon completion roadmap --------------------------

def roadmap_finding(built, roadmap=None):
    record = {
        "object_id": "development-roadmap-next", "record_type": "forward_stage",
        "stage": "development-roadmap", "standing": "active",
        "statement": "Build the adaptive stage selector next.", "producer": "development-strategy-review",
        "consumes": [built["architecture"], built["alignment"]],
        "sources": [{"path": "authority.md", "quote": "Roadmap: build the adaptive stage selector next."}],
        "effect": "Next milestone.", "claim_ceiling": "Roadmap only.", "previous_state": None,
        "alternative_to": None, "reconsider_when": None,
    }
    if roadmap is not None:
        record["completion_roadmap"] = roadmap
    return record


def test_thin_single_pr_roadmaps_are_refused(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    ref = built["ref"]
    with pytest.raises(ValueError, match="needs a completion_roadmap"):
        prepare_pack(repo, ref, [roadmap_finding(built)])
    cases = {
        "exactly horizon-1, horizon-2 and completion": lambda r: r["horizons"].pop(),
        "two or three distinct": lambda r: r["trajectories"].__delitem__(slice(1, 3)),
        "at least two concrete steps": lambda r: r["trajectories"][0]["steps"].pop(),
        "architectural-ceiling": lambda r: r["trajectories"][1]["ceiling"].pop("pivot_condition"),
        "four-part rationale": lambda r: r["trajectories"][2]["rationale"].__setitem__("comparison", "TBD"),
        "concrete outcome": lambda r: r["horizons"][2].__setitem__("outcome", "open"),
        "selected_trajectory": lambda r: r.__setitem__("selected_trajectory", "unknown-path"),
    }
    for message, damage in cases.items():
        roadmap = completion_roadmap()
        damage(roadmap)
        with pytest.raises(ValueError, match=message):
            prepare_pack(repo, ref, [roadmap_finding(built, roadmap)])
    assert prepare_pack(repo, ref, [roadmap_finding(built, completion_roadmap())])["claims"]


# --- Part 2: Adaptive diagnostics ----------------------------------------------

def test_adaptive_diagnostic_refusals(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    ref, context = built["ref"], all_claims(repo)
    audit = full_audit(context)
    with pytest.raises(ValueError, match="needs diagnostics"):
        record = selection([built["roadmap"]], None)
        del record["diagnostics"]
        prepare_pack(repo, ref, [record], context=context)
    cases = {
        "hard-gains health check": lambda d: d["reality_check"].__setitem__("evidence", []),
        "separate code/unit-test verification": lambda d: d["outcome_evidence"].pop("real_outcome_data"),
        "stop/pivot guardrail": lambda d: d.pop("guardrail") and d.__setitem__("guardrail", {"condition": "none"}),
        "at least two": lambda d: d.__setitem__("competing_moves", d["competing_moves"][:1]),
        "#1 move": lambda d: d["competing_moves"].reverse(),
        "concrete evidence": lambda d: d["assumption_audit"][0].__setitem__("evidence", "none observed"),
    }
    for message, damage in cases.items():
        diag = diagnostics(copy.deepcopy(audit))
        damage(diag)
        with pytest.raises(ValueError, match=message):
            prepare_pack(repo, ref, [selection([built["roadmap"]], diag)], context=context)
    trigger = next(a for a in audit if a["check"] == "reconsider_when")
    omitted = [a for a in audit if a is not trigger]
    with pytest.raises(ValueError, match="omits active upstream assumptions.*" + trigger["subject"]):
        prepare_pack(repo, ref, [selection([built["roadmap"]], diagnostics(omitted))], context=context)


def test_detailed_roadmap_and_adaptive_brief_render(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    forward = packs(repo)["forward-stages.json"]
    old_roadmap = claim_by_id(repo, built["roadmap"])
    # Adding the completion roadmap to the existing Stage 5 decision is an enrichment.
    forward = prepare_pack(repo, built["ref"], [successor(old_roadmap, repo, completion_roadmap=completion_roadmap())],
                           previous=forward)
    write_pack(repo, "forward-stages.json", forward)
    context = all_claims(repo)
    adaptive = prepare_pack(repo, built["ref"], [selection([forward["claims"][-1]["id"]],
                                                           diagnostics(full_audit(context)))],
                            context=context)
    write_pack(repo, "adaptive-selections.json", adaptive)
    payload, db, ref = index(repo, tmp_path, "detailed")
    roadmap_view = render_forward_view(payload, "development-roadmap")
    assert "Horizon 2 - empirical adequacy and user validation" in roadmap_view
    assert "Condition that forces pivoting to the foundational refactor" in roadmap_view
    brief = render_owner_brief(payload)
    opening, _ = brief.split("## 1. Upstream", 1)
    assert "Build the next selector increment" in opening
    assert "A second adapter is needed" in opening
    assert "Outcome observations recorded:** 0" in opening
    assert "Immediate alternatives compared" in opening
    assert "Pause coding and run an empirical maintainer outcome trial." in opening
    assert "Stop adding adapters" in opening
    assert "authority.md" in opening
    assert "If a live target needs a different stage." in opening
    assert "Other dispositions considered" not in brief
    fork = brief.split("### Adaptive stage selection", 1)[1].split("## 3.", 1)[0]
    assert "Pause coding and run an empirical maintainer outcome trial." in fork
    assert "Stop adding adapters" in fork
    assert "stop and ask the owner" not in fork
    legacy = copy.deepcopy(payload)
    for claim in legacy["claims"]:
        claim["attributes"][PROFILE].pop("diagnostics", None)
    old = render_owner_brief(legacy)
    assert "If a live target needs a different stage." in old.split("## 1. Upstream", 1)[0]
    assert "No comparison of competing moves is recorded" in old
    assert "Pause coding and run an empirical maintainer outcome trial." not in old
    for text in ("Completion horizon - a genuinely complete, usable product",
                 "**Selected: seam-first**", "## 5. Adaptive Assessment & Stage-Routing Brief",
                 "zero real user or outcome observations", "**#1 selected: execute -> construction**",
                 "Stop when: A second adapter is needed", "(revisit trigger)"):
        assert text in brief, text
    view = render_adaptive_view(query_knowledge(db, repository=REPOSITORY, target_ref=ref,
                                                operation="adaptive-context", limit=250, complete=True))
    assert "#### Adaptive Assessment & Stage-Routing Brief" in view
    assert "**1. Reality and hard-gains health check**" in view


def test_legacy_records_render_with_forcing_gaps(repo, tmp_path):  # noqa: F811
    payload = build_forward_chain(repo, tmp_path)["payload"]
    assert "predates the multi-horizon completion contract" in render_forward_view(payload, "development-roadmap")
    assert "predates the multi-horizon completion contract" in render_owner_brief(payload)


def test_rewriting_existing_reasoning_is_substantive(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    forward = packs(repo)["forward-stages.json"]
    definition = claim_by_id(repo, built["definition"])
    forward = prepare_pack(repo, built["ref"], [successor(definition, repo, rationale=rationale("First"))],
                           previous=forward)
    enriched = forward["claims"][-1]
    forward = prepare_pack(repo, built["ref"], [successor(enriched, repo, rationale=rationale("Reversed"))],
                           previous=forward)
    write_pack(repo, "forward-stages.json", forward)
    payload, _, _ = index(repo, tmp_path, "rewritten")
    with pytest.raises(ValueError, match="must consume the active product-definition"):
        render_forward_view(payload, "product-design")
