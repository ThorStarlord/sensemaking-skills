"""A later synthesis can use an unadmitted design without changing its standing."""
from __future__ import annotations

import hashlib
import json
import subprocess

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def test_detached_possibility_origin(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    parent_path = "artifacts/history/parent.json"
    goal_path = ".sensemaking/knowledge/goal.json"
    episode_path = "artifacts/history/episode.json"
    output_path = "artifacts/history/successor.json"

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo).decode().strip()

    def write(path, value):
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
        return target

    def pack(claims, relations):
        return {"schema_version": 2, "claims": claims, "relations": relations}

    def claim(id_, kind, statement, status="hypothetical", authority="hypothesis"):
        return {"id": id_, "kind": kind, "statement": statement,
                "epistemic_status": status, "authority_kind": authority,
                "authority_ref": "purpose.md", "evidence_refs": ["file:purpose.md"]}

    (repo / "purpose.md").write_text("# Purpose\nDevelop useful products.\n")
    goal = claim("goal:product", "goal", "Develop useful products", "declared", "document")
    origin = claim("poss:parent", "opportunity", "Develop alternatives before commitment")
    edge = {"id": "rel:parent-goal", "subject": "poss:parent", "object": "goal:product",
            "predicate": "candidate_opportunity_for", "epistemic_status": "hypothetical",
            "evidence_refs": ["file:purpose.md"]}
    parent = pack([origin], [edge])
    write(goal_path, pack([goal], []))
    original = write(parent_path, parent).read_bytes()
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    ref = git("rev-parse", "HEAD")
    episode = {
        "possibility_id": "successor", "actor": "test agent", "source_revision": ref,
        "origin_date": "2026-12-09", "title": "Successor", "statement": "Iterate a provisional design",
        "goal_refs": ["goal:product"], "source_candidate_refs": ["poss:parent"],
        "dimensions": {key: {"value": value, "basis": "Test case"} for key, value in (
            ("alignment", "ALIGNED"), ("ambition", "SUBSTANTIAL"), ("horizon", "FORESEEABLE"),
            ("realization", "HYPOTHETICAL"))},
        "synthesis_basis": "Separate origin from commitment", "value_hypothesis": "Retain independent choice",
        "revisit_when": "Later review", "counterevidence": "Direct editing may suffice",
        "claim_ceiling": "Hypothetical design only", "evidence_refs": ["file:purpose.md"],
    }
    runner = CliRunner()
    base = ["semantic", "possibility", "record", "--repo", str(repo), "--episode", episode_path, "--json"]

    def run(data, *, draft=True, output=output_path):
        write(episode_path, data)
        git("add", episode_path)
        return runner.invoke(cli, base + ["--output", output] + (["--draft-only"] if draft else []))

    # Existing route cannot select an unadmitted origin.
    missing = run(episode)
    assert missing.exit_code != 0 and "not an authored opportunity" in missing.output
    assert not (repo / output_path).exists()
    expanded = {**episode, "source_draft": parent_path}
    refused = run(expanded, draft=False, output=".sensemaking/knowledge/successor.json")
    assert refused.exit_code != 0 and "requires --draft-only" in refused.output
    assert not (repo / ".sensemaking/knowledge/successor.json").exists()
    result = run(expanded)
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    combined = json.loads((repo / output_path).read_text())
    assert combined["claims"][:1] == parent["claims"]
    assert combined["relations"][:1] == parent["relations"]
    assert payload["source_draft"]["git_blob"] == git("rev-parse", f"{ref}:{parent_path}")
    assert payload["source_draft"]["sha256"] == hashlib.sha256(original).hexdigest()
    assert payload["proposed_claim_ids"] == ["poss:parent", "poss:successor"]
    assert any(r["subject"] == "poss:successor" and r["predicate"] == "derived_from"
               and r["object"] == "poss:parent" for r in combined["relations"])
    assert "file:" + parent_path in combined["claims"][-1]["evidence_refs"]
    assert payload["retained_origin_records"] and payload["detached_draft"]
    assert not payload["inside_active_knowledge"] and not payload["action_authorized"]
    assert (repo / parent_path).read_bytes() == original
    check = runner.invoke(cli, ["semantic", "knowledge-proposal-check", "--repo", str(repo),
                                "--proposal", output_path, "--destination",
                                ".sensemaking/knowledge/successor.json", "--json"])
    assert check.exit_code == 0, check.output
    assert not (repo / ".sensemaking/knowledge/successor.json").exists()
    (repo / output_path).unlink()
    (repo / parent_path).write_bytes(original + b"\n")
    drift = run(expanded)
    assert drift.exit_code != 0 and "working bytes differ" in drift.output
    assert not (repo / output_path).exists()
    (repo / parent_path).write_bytes(original)
    write(".sensemaking/knowledge/admitted.json", parent)
    git("add", ".sensemaking/knowledge/admitted.json")
    admitted = run(expanded)
    assert admitted.exit_code != 0 and "overlaps active knowledge" in admitted.output
    assert not (repo / output_path).exists()
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "admit parent")
    legacy = run({**episode, "source_revision": git("rev-parse", "HEAD")})
    assert legacy.exit_code == 0, legacy.output
    assert "source_draft" not in json.loads(legacy.output)
    assert [c["id"] for c in json.loads((repo / output_path).read_text())["claims"]] == ["poss:successor"]
