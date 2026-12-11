"""Develop a new design from separately authored provisional contributions."""
from __future__ import annotations

import hashlib
import json
import subprocess

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def test_multi_origin_synthesis(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    a = "artifacts/history/a.json"
    b = "artifacts/history/b.json"
    overlap = "artifacts/history/overlap.json"
    edge_overlap = "artifacts/history/edge-overlap.json"
    duplicate = "artifacts/history/duplicate.json"
    nonfinite = "artifacts/history/nonfinite.json"
    episode_path = "artifacts/history/episode.json"
    output = "artifacts/history/new-design.json"
    goal_path = ".sensemaking/knowledge/goal.json"

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo).decode().strip()

    def write(path, value):
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
        return target

    def claim(identifier, kind="hypothesis", status="hypothetical", authority="hypothesis"):
        return {"id": identifier, "kind": kind, "statement": identifier,
                "epistemic_status": status, "authority_kind": authority,
                "authority_ref": "purpose.md", "evidence_refs": ["file:purpose.md"]}

    def pack(version, claims, relations):
        return {"schema_version": version, "claims": claims, "relations": relations}

    def edge(identifier, subject, object_):
        return {"id": identifier, "subject": subject, "object": object_,
                "predicate": "references", "epistemic_status": "hypothetical",
                "evidence_refs": ["file:purpose.md"]}

    (repo / "purpose.md").write_text("# Purpose\nDevelop useful products.\n")
    write(goal_path, pack(2, [claim("goal:product", "goal", "declared", "document")], []))
    pa = pack(1, [claim("hyp:design")], [edge("rel:a", "hyp:design", "goal:product")])
    pb = pack(2, [claim("hyp:criterion")], [edge("rel:b", "hyp:criterion", "hyp:design")])
    raw_a, raw_b = write(a, pa).read_bytes(), write(b, pb).read_bytes()
    write(overlap, pack(2, [claim("hyp:design")], []))
    write(edge_overlap, pack(2, [claim("hyp:other")], [edge("rel:a", "hyp:other", "goal:product")]))
    (repo / duplicate).write_text('{"schema_version":2,"schema_version":1,"claims":[],"relations":[]}\n')
    (repo / nonfinite).write_text('{"schema_version":2,"claims":[1e999],"relations":[]}\n')
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    ref = git("rev-parse", "HEAD")
    episode = {
        "possibility_id": "combined-design", "actor": "test agent", "source_revision": ref,
        "origin_date": "2026-12-11", "title": "Combined design",
        "statement": "Develop a new activity from distinct contributions",
        "goal_refs": ["goal:product"], "source_condition_refs": ["hyp:design", "hyp:criterion"],
        "source_drafts": [a, b],
        "dimensions": {key: {"value": value, "basis": "Test case"} for key, value in (
            ("alignment", "ALIGNED"), ("ambition", "SUBSTANTIAL"), ("horizon", "FORESEEABLE"),
            ("realization", "HYPOTHETICAL"))},
        "synthesis_basis": "Independent origins, not necessarily prerequisites",
        "value_hypothesis": "New worthwhile activity", "revisit_when": "Later review",
        "counterevidence": "Direct editing may suffice", "claim_ceiling": "Hypothetical only",
        "evidence_refs": ["file:purpose.md"],
    }
    runner = CliRunner()

    def run(data, *, draft=True, destination=output):
        write(episode_path, data)
        git("add", episode_path)
        return runner.invoke(cli, ["semantic", "possibility", "record", "--repo", str(repo),
                                   "--episode", episode_path, "--output", destination, "--json"]
                             + (["--draft-only"] if draft else []))

    result = run(episode)
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    combined = json.loads((repo / output).read_text())
    assert combined["claims"][:2] == pa["claims"] + pb["claims"]
    assert combined["relations"][:2] == pa["relations"] + pb["relations"]
    assert [w["schema_version"] for w in payload["source_drafts"]] == [1, 2]
    for witness, path, raw in zip(payload["source_drafts"], (a, b), (raw_a, raw_b)):
        assert witness["path"] == path and witness["source_revision"] == ref
        assert witness["git_blob"] == git("rev-parse", f"{ref}:{path}")
        assert witness["sha256"] == hashlib.sha256(raw).hexdigest()
        assert (repo / path).read_bytes() == raw
    assert payload["retained_origin_records"] and not payload["action_authorized"]
    assert not payload["inside_active_knowledge"] and not payload["semantic_truth_established"]
    assert set(payload["source_condition_refs"]) == {"hyp:design", "hyp:criterion"}
    assert not payload["assumption_refs"]
    assert {r["object"] for r in combined["relations"] if r["predicate"] == "derived_from"} == {
        "hyp:design", "hyp:criterion"}
    assert {"file:" + a, "file:" + b} <= set(combined["claims"][-1]["evidence_refs"])
    check = runner.invoke(cli, ["semantic", "knowledge-proposal-check", "--repo", str(repo),
                                "--proposal", output, "--destination",
                                ".sensemaking/knowledge/new-design.json", "--json"])
    assert check.exit_code == 0, check.output
    assert not (repo / ".sensemaking/knowledge/new-design.json").exists()
    (repo / output).unlink()

    for changes, expected in (
        ({"source_draft": a}, "mutually exclusive"),
        ({"source_drafts": [a, a]}, "distinct literal"),
        ({"source_drafts": [a]}, "2..4"),
        ({"source_drafts": [a, overlap]}, "overlapping claim or relation"),
        ({"source_drafts": [a, edge_overlap]}, "overlapping claim or relation"),
        ({"source_drafts": [a, duplicate]}, "duplicate JSON key"),
        ({"source_drafts": [a, nonfinite]}, "Out of range float values"),
        ({"source_condition_refs": ["hyp:design"]}, "explicit candidate or condition nomination"),
    ):
        refused = run({**episode, **changes})
        assert refused.exit_code != 0 and expected in refused.output, refused.output
        assert not (repo / output).exists()
    refused = run(episode, draft=False, destination=".sensemaking/knowledge/new-design.json")
    assert refused.exit_code != 0 and "requires --draft-only" in refused.output
    assert not (repo / ".sensemaking/knowledge/new-design.json").exists()
    (repo / b).write_bytes(raw_b + b"\n")
    drift = run(episode)
    assert drift.exit_code != 0 and "working bytes differ" in drift.output
    assert not (repo / output).exists()
    (repo / b).write_bytes(raw_b)
    write(".sensemaking/knowledge/admitted.json", pb)
    git("add", ".sensemaking/knowledge/admitted.json")
    admitted = run(episode)
    assert admitted.exit_code != 0 and "overlaps active knowledge" in admitted.output
    assert not (repo / output).exists()
