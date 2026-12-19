"""The committed Forward chain and its generated views must stay aligned."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from sensemaking_skills.semantic_architecture.continuity import verify_pins
from sensemaking_skills.semantic_architecture.continuity_projection import render_owner_intent
from sensemaking_skills.semantic_architecture.adaptive_selection import render_adaptive_view
from sensemaking_skills.semantic_architecture.forward_projection import render_forward_view
from sensemaking_skills.semantic_architecture.owner_brief import render_owner_brief
from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = "ThorStarlord/sensemaking-skills"
STAGES = ("product-definition", "product-design", "product-architecture", "development-roadmap")


def test_committed_forward_chain_and_projections(tmp_path):
    ref = subprocess.check_output(
        ["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True,
    ).strip()
    for path in sorted((ROOT / ".sensemaking/knowledge").glob("*.json")):
        pack = json.loads(path.read_text(encoding="utf-8"))
        for claim in pack["claims"]:
            profile = claim.get("attributes", {}).get("continuity_v1")
            if profile:
                verify_pins(ROOT, profile, ref)

    db = tmp_path / "forward-chain.sqlite"
    snapshot = build_knowledge_snapshot(ROOT, repository=REPOSITORY, target_ref=ref)
    store_snapshot(db, snapshot, source_root=ROOT)
    payload = query_knowledge(
        db, repository=REPOSITORY, target_ref=ref,
        operation="continuity-context", limit=250, complete=True,
    )
    assert payload["truncated"] is False

    for stage in STAGES:
        expected = (ROOT / "docs/forward" / f"{stage}.md").read_text(encoding="utf-8")
        assert render_forward_view(payload, stage) == expected
    assert render_owner_intent(payload) == (ROOT / "docs/living-owner-intent.md").read_text(encoding="utf-8")
    assert render_owner_brief(payload) == (ROOT / "docs/owner-decision-brief.md").read_text(encoding="utf-8")

    adaptive = query_knowledge(
        db, repository=REPOSITORY, target_ref=ref,
        operation="adaptive-context", limit=250, complete=True,
    )
    assert adaptive["truncated"] is False
    assert render_adaptive_view(adaptive) == (
        ROOT / "docs/adaptive-stage-selection.md"
    ).read_text(encoding="utf-8")
    adaptive_current = set(adaptive["continuity"]["current_ids"])
    selections = [
        claim for claim in adaptive["claims"]
        if claim["id"] in adaptive_current
        and claim["attributes"].get("continuity_v1", {}).get("record_type") == "adaptive_selection"
    ]
    assert any(
        claim["attributes"]["continuity_v1"]["object_id"] == "next-warranted-responsibility"
        and claim["attributes"]["continuity_v1"]["disposition"] == "execute"
        and claim["attributes"]["continuity_v1"]["target"] == "verification"
        for claim in selections
    )

    current = set(payload["continuity"]["current_ids"])
    reviews = [
        claim for claim in payload["claims"]
        if claim["id"] in current
        and claim["attributes"].get("continuity_v1", {}).get("object_id")
        == "forward-fresh-context-substantive-review"
    ]
    assert reviews
    assert any(
        "adversarial-review" in claim["attributes"]["continuity_v1"]["producer"]
        and "architectural-review" in claim["attributes"]["continuity_v1"]["producer"]
        for claim in reviews
    )

    # The specialist must distinguish a returned edge from an inspectable parent.
    from click.testing import CliRunner
    from sensemaking_skills.cli import cli

    def recover(subject, limit):
        result = CliRunner().invoke(cli, [
            "semantic", "knowledge-query", "--db", str(db), "--repository", REPOSITORY,
            "--target-ref", ref, "--operation", "development-context",
            "--subject", subject, "--limit", str(limit), "--json",
        ])
        assert result.exit_code == 0, result.output
        return json.loads(result.output)

    recipient = "recipient:product-design-adequacy-assessment"
    partial = recover(recipient, 2)
    assert partial["truncated"] and len(partial["relations"]) == 2
    proposal = partial["claims"][0]["id"]
    missing = partial["development"]["missing_inputs"][proposal]
    assert missing == ["poss:focused-possibility-evolution"]
    assert recover(missing[0], 1)["claims"][0]["id"] == missing[0]
    full = recover(recipient, 3)
    assert not full["truncated"] and not full["action_authorized"]
    assert full["development"]["missing_inputs"][proposal] == []
    successor = recover("recipient:product-architecture-alignment-review", 2)
    assert proposal in {c["id"] for c in successor["claims"]}
    assert successor["claims"][0]["attributes"]["continuity_v1"]["development"]["origins"] == [proposal]
    assert recover("recipient:no-such-recipient", 2)["claims"] == []
