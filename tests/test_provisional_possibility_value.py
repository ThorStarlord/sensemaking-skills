"""A provisional design can acquire another value frame without admission."""
from __future__ import annotations

import hashlib
import json
import subprocess

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def test_provisional_value_frame(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    parent_path = "artifacts/history/parent.json"
    episode_path = "artifacts/history/value-episode.json"
    output_path = "artifacts/history/value-draft.json"
    active_path = ".sensemaking/knowledge/active.json"

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo).decode().strip()

    def write(path, value):
        target = repo / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
        return target

    def claim(id_, kind, **attrs):
        return {"id": id_, "kind": kind, "statement": id_,
                "epistemic_status": "hypothetical", "authority_kind": "hypothesis",
                "authority_ref": "purpose.md", "evidence_refs": ["file:purpose.md"],
                "attributes": attrs}

    def relation(id_, subject, object_):
        return {"id": id_, "subject": subject, "predicate": "references", "object": object_,
                "epistemic_status": "hypothetical", "evidence_refs": ["file:purpose.md"]}

    def pack(claims, relations):
        return {"schema_version": 2, "claims": claims, "relations": relations}

    (repo / "purpose.md").write_text("# Purpose\nDevelop useful alternatives.\n")
    original = claim("poss:parent", "opportunity")
    prior = claim("conseq:prior", "hypothesis", source_possibility="poss:parent")
    other = claim("conseq:other", "hypothesis", source_possibility="poss:other-draft")
    parent = pack([original, prior, claim("poss:other-draft", "opportunity"), other], [
        relation("rel:prior-parent", "conseq:prior", "poss:parent"),
        relation("rel:other-parent", "conseq:other", "poss:other-draft"),
    ])
    active = pack([claim("poss:other", "opportunity")], [])
    parent_bytes = write(parent_path, parent).read_bytes()
    active_bytes = write(active_path, active).read_bytes()
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    ref = git("rev-parse", "HEAD")
    episode = {
        "prediction_id": "new-value", "actor": "test agent", "source_revision": ref,
        "origin_date": "2026-12-09", "source_possibility": "poss:parent",
        "prior_prediction_ref": "conseq:prior", "value_hypothesis": "A distinct criterion of value",
        "value_prediction": {key: "A bounded new frame" for key in (
            "beneficiary", "criterion", "comparison_baseline", "expected_observation",
            "would_change_decision_if", "cost_and_downside")},
        "frame_basis": "The prior criterion did not address the intended accomplishment",
        "mechanism": "Compare the two distinct value frames", "counterevidence": "Not assessed",
        "claim_ceiling": "Hypothesis only", "evidence_refs": ["file:purpose.md"],
    }
    runner = CliRunner()

    def run(data, *, draft=True, output=output_path):
        write(episode_path, data)
        git("add", episode_path)
        return runner.invoke(cli, ["semantic", "possibility", "record-value", "--repo", str(repo),
                                   "--episode", episode_path, "--output", output, "--json"]
                             + (["--draft-only"] if draft else []))

    def refused(data, message, **kwargs):
        result = run(data, **kwargs)
        assert result.exit_code != 0 and message in result.output, result.output
        assert not (repo / kwargs.get("output", output_path)).exists()

    refused(episode, "must be an authored opportunity")
    expanded = {**episode, "source_draft": parent_path}
    refused(expanded, "requires --draft-only", draft=False, output=".sensemaking/knowledge/value.json")
    refused({**expanded, "source_possibility": "poss:other"}, "nominate an opportunity in source_draft")
    refused({**expanded, "prior_prediction_ref": "conseq:other"}, "same source_possibility")
    refused({**expanded, "prediction_id": "prior"}, "identifier already exists")
    result = run(expanded)
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    combined = json.loads((repo / output_path).read_text())
    assert combined["claims"][:-1] == parent["claims"]
    assert combined["relations"][:-2] == parent["relations"]
    new = combined["claims"][-1]
    assert new["attributes"]["prior_prediction_ref"] == "conseq:prior"
    assert new["attributes"]["value_frame"] == episode["value_prediction"]
    assert new["epistemic_status"] == "hypothetical"
    assert "file:" + parent_path in new["evidence_refs"]
    assert payload["source_draft"]["git_blob"] == git("rev-parse", f"{ref}:{parent_path}")
    assert payload["source_draft"]["sha256"] == hashlib.sha256(parent_bytes).hexdigest()
    assert payload["proposed_claim_ids"] == ["poss:parent", "conseq:prior", "poss:other-draft", "conseq:other", "conseq:new-value"]
    assert payload["retained_origin_records"] and not payload["inside_active_knowledge"]
    assert not payload["semantic_truth_established"] and not payload["action_authorized"]
    assert [(r["predicate"], r["object"]) for r in combined["relations"][-2:]] == [
        ("references", "poss:parent"), ("derived_from", "conseq:prior")]
    assert (repo / parent_path).read_bytes() == parent_bytes
    assert (repo / active_path).read_bytes() == active_bytes
    check = runner.invoke(cli, ["semantic", "knowledge-proposal-check", "--repo", str(repo),
                                "--proposal", output_path, "--destination",
                                ".sensemaking/knowledge/value.json", "--json"])
    assert check.exit_code == 0, check.output
    (repo / output_path).unlink()
    no_prior = {k: v for k, v in expanded.items() if k != "prior_prediction_ref"}
    assert run(no_prior).exit_code == 0
    assert len(json.loads((repo / output_path).read_text())["relations"]) == len(parent["relations"]) + 1
    (repo / output_path).unlink()
    (repo / parent_path).write_bytes(parent_bytes + b"\n")
    refused(expanded, "working bytes differ")
    (repo / parent_path).write_bytes(parent_bytes)
    write(".sensemaking/knowledge/admitted.json", parent)
    git("add", ".sensemaking/knowledge/admitted.json")
    refused(expanded, "overlaps active knowledge")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "admit parent")
    # Preserve the normal value-authoring operation for an admitted design.
    result = run({**episode, "source_revision": git("rev-parse", "HEAD")})
    assert result.exit_code == 0, result.output
    assert "source_draft" not in json.loads(result.output)
    assert [c["id"] for c in json.loads((repo / output_path).read_text())["claims"]] == ["conseq:new-value"]
