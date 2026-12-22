"""The human-facing Owner Decision & Roadmap Brief projection."""
from __future__ import annotations

import copy
import re

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.owner_brief import render_owner_brief

from test_forward_stage_projection import REPOSITORY, build_forward_chain, repo  # noqa: F401


def test_owner_brief_sections_options_and_cli(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    text = render_owner_brief(built["payload"])
    assert text.index("latest living") < text.index("## 1. Upstream stage choices")
    for heading in ("## 1. Upstream stage choices (Stages 1 -> 4)",
                    "## 2. All explored options (divergent exploration review)",
                    "## 3. Final development roadmap (Stage 5)",
                    "## 4. Independent critic objections and owner choice points"):
        assert heading in text
    # Every alternative appears with its meaning and revisit condition, in plain words.
    assert "Use a manual workflow only." in text
    assert "If guided workflow blocks expert control." in text
    assert "Select automatically without explicit review." in text
    assert "If author control is explicitly withdrawn." in text
    assert "Defer adaptive selection until later." in text
    assert 'Swap Option to "Product design manual"' in text
    assert "Adjust Priority" in text
    options = text.split("## 2. All explored", 1)[1].split("### Adaptive stage", 1)[0]
    for claim in built["payload"]["claims"]:
        profile = claim["attributes"]["continuity_v1"]
        if profile["record_type"] == "forward_stage" and claim["id"] in built["payload"]["continuity"]["current_ids"]:
            block = options.split(claim["statement"], 1)[1].split("<sub>", 1)[1].split("</sub>", 1)[0]
            assert claim["id"] in block
    # No bare counts of persisted alternatives.
    assert not re.search(r"\d+ alternatives? (recorded|persisted)", text)
    # Record identities only appear as explained trace lines.
    for line in text.splitlines():
        if "stage:" in line:
            assert line.startswith("<sub>Traceable record:")
    assert render_owner_brief(built["payload"]) == text

    output = tmp_path / "owner-decision-brief.md"
    runner = CliRunner()
    args = ["semantic", "owner-brief-render", "--db", str(built["db"]),
            "--repository", REPOSITORY, "--target-ref", built["ref"], "--output", str(output)]
    assert runner.invoke(cli, args + ["--check"]).exit_code != 0
    result = runner.invoke(cli, args)
    assert result.exit_code == 0, result.output
    assert output.read_text(encoding="utf-8") == text
    assert runner.invoke(cli, args + ["--check"]).exit_code == 0


def test_owner_brief_requires_complete_context(repo, tmp_path):  # noqa: F811
    payload = copy.deepcopy(build_forward_chain(repo, tmp_path)["payload"])
    payload["truncated"] = True
    with pytest.raises(ValueError, match="complete continuity-context"):
        render_owner_brief(payload)


def _definition_alternative(object_id, active_id, statement, rationale):
    from test_forward_stage_projection import forward

    return forward(object_id, "product-definition", "deferred", "domain-understanding-development",
                   statement, "Product definition: serve maintainers with a local semantic store.",
                   [active_id], effect="A distinct candidate definition.",
                   claim_ceiling="Deferred alternative; not the active definition.",
                   alternative_to=active_id, reconsider_when=f"Reopen {object_id} if readers change.",
                   rationale=rationale)


def _rationale(tag):
    return {"intent_fit": f"{tag} intent fit.", "definition_fit": f"{tag} differs in beneficiary.",
            "prerequisites": f"{tag} needs authority.md only.", "comparison": f"{tag} lost on reuse."}


def test_old_format_records_render_with_reasoning_gaps(repo, tmp_path):  # noqa: F811
    text = render_owner_brief(build_forward_chain(repo, tmp_path)["payload"])
    assert "Divergent exploration gap" in text
    assert "No reasoned recommendation is recorded" in text


def test_stage2_divergence_and_reasoned_recommendation_render(repo, tmp_path):  # noqa: F811
    import json

    from test_forward_stage_projection import commit, write_pack
    from sensemaking_skills.semantic_architecture.continuity import prepare_pack
    from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
    from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot

    built = build_forward_chain(repo, tmp_path)
    path = repo / ".sensemaking/knowledge/forward-stages.json"
    pack = json.loads(path.read_text(encoding="utf-8"))
    pack = prepare_pack(repo, built["ref"], [
        _definition_alternative("definition-readers", built["definition"],
                                "Serve one-off readers with no store.", _rationale("Readers")),
        _definition_alternative("definition-teams", built["definition"],
                                "Serve whole teams through a hosted service.", _rationale("Teams")),
    ], previous=pack)
    write_pack(repo, "forward-stages.json", pack)
    selection = {
        "object_id": "next-responsibility", "record_type": "adaptive_selection", "standing": "selected",
        "disposition": "execute", "target": "construction", "alternative_ref": None,
        "statement": "Build the adaptive stage selector now.", "producer": "using-sensemaking",
        "consumes": [built["roadmap"]],
        "sources": [{"path": "authority.md", "quote": "Roadmap: build the adaptive stage selector next."}],
        "effect": "Selects construction.", "claim_ceiling": "Selection only.", "previous_state": None,
        "reconsider_when": "If a live target needs a different stage.", "rationale": _rationale("Selector"),
    }
    write_pack(repo, "adaptive-selections.json",
               prepare_pack(repo, built["ref"], [selection], require_forcing=False))
    ref = commit(repo)
    db = tmp_path / "reasoned.sqlite"
    store_snapshot(db, build_knowledge_snapshot(repo, repository=REPOSITORY, target_ref=ref), source_root=repo)
    text = render_owner_brief(query_knowledge(db, repository=REPOSITORY, target_ref=ref,
                                              operation="continuity-context", limit=250, complete=True))
    assert "the chosen definition was compared with distinct candidate definitions" in text
    assert "How this definition differs (identity, beneficiary or boundary):** Teams differs" in text
    assert "Why it lost:** Readers lost on reuse." in text
    assert "### The #1 recommendation right now" in text
    assert "Why it beats the other paths:** Selector lost on reuse." in text
    assert "Divergent exploration gap" not in text
    payload = query_knowledge(db, repository=REPOSITORY, target_ref=ref,
                              operation="continuity-context", limit=250, complete=True)
    old = next(c for c in payload["claims"] if c["id"] == built["roadmap"])
    new = copy.deepcopy(old)
    new["id"] = "stage:replacement"
    new["statement"] = "Resume the changed investment first."
    new["attributes"]["continuity_v1"]["previous_state"] = old["id"]
    payload["claims"].append(new)
    ids = payload["continuity"]["current_ids"]
    ids.remove(old["id"])
    ids.append(new["id"])
    changed = render_owner_brief(payload)
    assert "Changed premise" in changed
    assert "Resume the changed investment first." in changed
    assert "right now" not in changed and "Approve it" not in changed
    payload["claims"].remove(old)
    assert "Missing input" in render_owner_brief(payload)


def test_rationale_validation_and_stage2_requirement(repo):  # noqa: F811
    from test_forward_stage_projection import git
    from sensemaking_skills.semantic_architecture.continuity import prepare_pack

    ref = git(repo, "rev-parse", "HEAD")
    with pytest.raises(ValueError, match="needs a rationale"):
        bare = _definition_alternative("d", "stage:x", "Other.", None)
        prepare_pack(repo, ref, [bare])
    broken = _rationale("Bad")
    del broken["comparison"]
    with pytest.raises(ValueError, match="invalid continuity rationale"):
        prepare_pack(repo, ref, [_definition_alternative("d", "stage:x", "Other.", broken)])


def test_brief_renders_repository_packs_from_before_rationale(tmp_path):
    """Packs at ad5a9370 (no rationale) and f126a72a (before Stage 5 horizons and
    Adaptive diagnostics) still index and render, with the gaps surfaced.
    Run sequentially: concurrent worktree adds on one repository race."""
    for old in ("ad5a93701cb3da3af221153f67e586275006d396", "f126a72a"):
        _render_old_packs(tmp_path / old[:8], old)


def _render_old_packs(tmp_path, old):
    import subprocess
    from pathlib import Path

    from sensemaking_skills.semantic_architecture.adaptive_selection import render_adaptive_view
    from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
    from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot

    root = Path(__file__).resolve().parents[1]
    found = subprocess.run(["git", "-C", str(root), "rev-parse", "--verify", "-q", old + "^{commit}"],
                           capture_output=True, text=True)
    if found.returncode:
        pytest.skip("history not available in this clone")
    tmp_path.mkdir(parents=True)
    old = found.stdout.strip()
    db = tmp_path / "old.sqlite"
    repository = "ThorStarlord/sensemaking-skills"
    checkout = tmp_path / "old-checkout"
    subprocess.run(["git", "-C", str(root), "worktree", "add", "-q", "--detach", str(checkout), old], check=True)
    try:
        store_snapshot(db, build_knowledge_snapshot(checkout, repository=repository, target_ref=old),
                       source_root=checkout)
    finally:
        subprocess.run(["git", "-C", str(root), "worktree", "remove", "--force", str(checkout)], check=False)
    text = render_owner_brief(query_knowledge(db, repository=repository, target_ref=old,
                                              operation="continuity-context", limit=250, complete=True))
    assert "## 2. All explored options" in text
    assert "predates the multi-horizon completion contract" in text
    assert "predates the diagnostic contract" in text
    view = render_adaptive_view(query_knowledge(db, repository=repository, target_ref=old,
                                                operation="adaptive-context", limit=250, complete=True))
    assert "predates the diagnostic contract" in view


def test_verification_does_not_imply_benefit(repo, tmp_path):  # noqa: F811
    payload = build_forward_chain(repo, tmp_path)["payload"]
    active = payload["continuity"]["current_ids"]
    roadmap = next(c["id"] for c in payload["claims"] if c["id"] in active
                   and c["attributes"]["continuity_v1"].get("stage") == "development-roadmap"
                   and c["attributes"]["continuity_v1"]["standing"] == "active")

    def add(key, statement, limit, linked):
        payload["claims"].append({
            "id": key, "statement": statement,
            "attributes": {"continuity_v1": {
                "object_id": key, "record_type": "developmental_state",
                "stage": "verification", "standing": "observed",
                "consumes": [roadmap] if linked else [], "claim_ceiling": limit,
            }},
        })
        active.append(key)

    empty = render_owner_brief(payload)
    assert "Real-world evidence of success" not in empty
    assert "No current Adaptive selection" in empty
    add("devstate:checks", "All checks passed.", "Index only.", True)
    checks = render_owner_brief(payload)
    assert "Passing checks alone cannot establish user benefit." in checks
    assert "All checks passed. _Limit:_ Index only." in checks
    add("devstate:adverse", "The editor chose the wrong draft.", "One session.", False)
    add("devstate:benefit", "The editor recovered the draft.", "One recovery.", True)
    mixed = render_owner_brief(payload)
    assert "The editor recovered the draft. _Limit:_ One recovery." in mixed
    assert "The editor chose the wrong draft. _Limit:_ One session." in mixed
    assert "All checks passed." in mixed
    assert "Real-world evidence of success" not in mixed
    assert render_owner_brief(payload) == mixed
