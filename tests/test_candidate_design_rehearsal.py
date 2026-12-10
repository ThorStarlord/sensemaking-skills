"""Bounded comparison of candidate-local authored design evidence."""
from __future__ import annotations

import hashlib
import json
import subprocess

from click.testing import CliRunner

from sensemaking_skills.cli import cli


def test_candidate_design_rehearsal(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    path = ".sensemaking/knowledge/design.json"
    (repo / path).parent.mkdir(parents=True)
    (repo / "purpose.md").write_text("# Goal\nDevelop a useful product.\n")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo)

    def claim(id_, kind, statement):
        return {"id": id_, "kind": kind, "statement": statement,
                "epistemic_status": "hypothetical" if kind != "goal" else "declared",
                "authority_kind": "hypothesis" if kind != "goal" else "document",
                "authority_ref": "purpose.md", "evidence_refs": ["file:purpose.md"]}

    def pack(claims, relations):
        return {"schema_version": 1, "claims": claims, "relations": relations}

    def relation(id_, subject, object_, predicate):
        return {"id": id_, "subject": subject, "object": object_, "predicate": predicate,
                "epistemic_status": "hypothetical", "evidence_refs": ["file:purpose.md"]}

    (repo / ".sensemaking/knowledge/base.json").write_text(json.dumps(pack([
        claim("goal:product", "goal", "Develop a useful product")], [])))
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    ref = git("rev-parse", "HEAD").decode().strip()

    def candidate(name, records, relations):
        raw = json.dumps(pack(records, relations), indent=2).encode() + b"\n"
        (repo / path).write_bytes(raw)
        git("add", "-N", path)
        patch = tmp_path / f"{name}.patch"
        patch.write_bytes(git("diff", "--", path))
        git("reset", "-q", "HEAD", "--", path)
        (repo / path).unlink()
        return patch, hashlib.sha256(raw).hexdigest()

    a, digest_a = candidate("a", [claim("alt:design", "alternative", "Direct construction"),
                                 claim("hyp:a", "hypothesis", "The design is already settled")], [
        relation("rel:goal", "alt:design", "goal:product", "serves_goal"),
        relation("rel:premise", "alt:design", "hyp:a", "depends_on")])
    b, digest_b = candidate("b", [claim("alt:design", "alternative", "Compare rival experiences"),
                                 claim("hyp:b", "hypothesis", "The design is unsettled")], [
        relation("rel:goal", "alt:design", "goal:product", "serves_goal"),
        relation("rel:premise", "alt:design", "hyp:b", "depends_on")])
    invalid, _ = candidate("invalid", [claim("alt:design", "alternative", "Incomplete design")], [
        relation("rel:missing", "alt:design", "hyp:missing", "depends_on")])
    runner = CliRunner()
    base = ["semantic", "patch-rehearsal-contrast", "--repo", str(repo), "--ref", ref,
            "--patch-a", str(a), "--knowledge-proposal-a", path,
            "--knowledge-proposal-b", path, "--json"]
    focus = ["--design-claim", "alt:design", "--design-claim", "goal:product",
             "--design-claim", "hyp:a", "--design-claim", "hyp:b"]
    command = base + ["--patch-b", str(b)]
    result = runner.invoke(cli, command + focus)
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["design_claim_ids"] == ["alt:design", "goal:product", "hyp:a", "hyp:b"]
    left, right = [payload[key]["candidate_design_context"] for key in ("candidate_a", "candidate_b")]
    for context, key, digest in ((left, "candidate_a", digest_a), (right, "candidate_b", digest_b)):
        assert context["base_ref"] == ref and context["proposal_sha256"] == digest
        assert context["patch_sha256"] == payload[key]["patch_sha256"]
        assert context["status"] == "OBSERVED_PROPOSED_DESIGN"
        assert context["direct_relation_total"] == 2 and context["direct_relations_omitted"] == 0
        assert context["nominations"][1]["record_status"] == "NOT_IN_SELECTED_PACK"
        assert context["nominations"][1]["direct_relation_total"] == 1
        assert not context["semantic_truth_established"] and not context["candidate_bytes_indexed"]
    assert left["nominations"][0]["record"]["statement"] == "Direct construction"
    assert right["nominations"][0]["record"]["statement"] == "Compare rival experiences"
    assert left["nominations"][3]["record_status"] == "NOT_IN_SELECTED_PACK"
    assert right["nominations"][2]["record_status"] == "NOT_IN_SELECTED_PACK"
    assert left["direct_relations"][1]["record"]["object"] == "hyp:a"
    assert right["direct_relations"][1]["record"]["object"] == "hyp:b"
    assert not payload["selection_performed"] and not payload["action_authorized"]
    partial = runner.invoke(cli, command + focus + ["--limit", "1"])
    assert partial.exit_code == 0, partial.output
    partial_view = json.loads(partial.output)["candidate_a"]["candidate_design_context"]
    assert partial_view["status"] == "PARTIAL" and partial_view["direct_relations_omitted"] == 1
    assert partial_view["direct_relation_total"] == 2 and not partial_view["complete_for_selected_pack_focus"]
    failed = runner.invoke(cli, base + ["--patch-b", str(invalid)] + focus)
    assert failed.exit_code == 0, failed.output
    failed_view = json.loads(failed.output)["candidate_b"]["candidate_design_context"]
    assert failed_view["status"] == "NOT_ASSESSED" and failed_view["direct_relation_total"] is None
    assert all(row["record_status"] == "NOT_ASSESSED" for row in failed_view["nominations"])
    old = runner.invoke(cli, command)
    assert old.exit_code == 0, old.output
    assert "design_claim_ids" not in json.loads(old.output)
    assert "candidate_design_context" not in json.loads(old.output)["candidate_a"]
    single = ["semantic", "patch-rehearsal", "--repo", str(repo), "--ref", ref,
              "--patch-file", str(a), "--knowledge-proposal", path, "--json"]
    direct = runner.invoke(cli, single + focus)
    assert direct.exit_code == 0, direct.output
    assert json.loads(direct.output)["candidate_design_context"] == left
    duplicate = runner.invoke(cli, single + focus + ["--design-claim", "alt:design"])
    assert duplicate.exit_code != 0 and "distinct exact claim IDs" in duplicate.output
    no_pack = runner.invoke(cli, ["semantic", "patch-rehearsal", "--repo", str(repo), "--ref", ref,
                                 "--patch-file", str(a), "--design-claim", "alt:design"])
    assert no_pack.exit_code != 0 and "single-pack knowledge co-design" in no_pack.output
    assert git("status", "--porcelain") == b""


def test_joint_design_receiving_preserves_pack_ownership(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    paths = [f".sensemaking/knowledge/{name}.json" for name in ("single", "a", "b")]
    (repo / paths[0]).parent.mkdir(parents=True)
    (repo / "purpose.md").write_text("Develop a common argument.\n")
    (repo / paths[0]).parent.joinpath(".keep").write_text("")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo)

    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "base")
    ref = git("rev-parse", "HEAD").decode().strip()

    def claim(identifier, statement):
        return {"id": identifier, "kind": "hypothesis", "statement": statement,
                "epistemic_status": "hypothetical", "authority_kind": "hypothesis",
                "authority_ref": "purpose.md", "evidence_refs": ["file:purpose.md"]}

    def pack(claims, relations=()):
        return (json.dumps({"schema_version": 1, "claims": claims, "relations": list(relations)}) + "\n").encode()

    a = claim("hyp:experience", "Develop the experience")
    b = claim("hyp:value", "Develop the value frame separately")
    relation = {"id": "rel:frame", "subject": b["id"], "object": a["id"], "predicate": "references",
                "epistemic_status": "hypothetical", "evidence_refs": ["file:purpose.md"]}

    def patch(name, entries):
        for path, raw in entries.items():
            (repo / path).write_bytes(raw)
        git("add", "-N", *entries)
        out = tmp_path / (name + ".patch")
        out.write_bytes(git("diff", "--", *entries))
        git("reset", "-q", "HEAD", "--", *entries)
        for path in entries:
            (repo / path).unlink()
        return out

    raw_a, raw_b = pack([a]), pack([b], [relation])
    single = patch("single", {paths[0]: pack([a, b], [relation])})
    joint = patch("joint", {paths[1]: raw_a, paths[2]: raw_b})
    invalid = patch("invalid", {paths[1]: pack([claim("hyp:other", "Other design")]), paths[2]: raw_b})
    runner = CliRunner()
    base = ["--repo", str(repo), "--ref", ref, "--json"]
    focus = ["--design-claim", a["id"], "--design-claim", b["id"], "--design-claim", "hyp:missing"]
    args = ["semantic", "patch-rehearsal", *base, "--knowledge-pack", paths[1],
            "--knowledge-pack", paths[2], *focus]
    result = runner.invoke(cli, args + ["--patch-file", str(joint)])
    assert result.exit_code == 0, result.output
    report = json.loads(result.output)
    assert report["candidate_knowledge_set"]["status"] == "MECHANICALLY_VALID"
    context = report["candidate_design_context"]
    assert context["status"] == "OBSERVED_PROPOSED_DESIGN"
    assert context["base_ref"] == ref and context["patch_sha256"] == report["patch_sha256"]
    assert context["selected_packs"] == [
        {"proposal": path, "proposal_sha256": hashlib.sha256(raw).hexdigest()}
        for path, raw in ((paths[1], raw_a), (paths[2], raw_b))]
    for row, path, raw in zip(context["nominations"], paths[1:], (raw_a, raw_b)):
        assert row["record_status"] == "PRESENT_IN_SELECTED_PACK_SET"
        assert row["source_pack"] == path and row["source_pack_sha256"] == hashlib.sha256(raw).hexdigest()
        assert row["direct_relation_total"] == 1
    assert context["nominations"][2]["record_status"] == "NOT_IN_SELECTED_PACK_SET"
    assert context["nominations"][2]["record"] is None
    assert context["direct_relation_total"] == 1 and context["complete_for_selected_pack_set_focus"]
    edge = context["direct_relations"][0]
    assert edge["source_pack"] == paths[2] and edge["source_pack_sha256"] == hashlib.sha256(raw_b).hexdigest()
    assert edge["incident_claim_ids"] == [a["id"], b["id"]]
    assert not context["semantic_truth_established"] and not context["candidate_bytes_indexed"]
    assert not context["action_authorized"]
    # Same exact nominations, independent preflight and source ownership on either side.
    pair = runner.invoke(cli, ["semantic", "patch-rehearsal-contrast", *base,
                               "--patch-a", str(single), "--knowledge-proposal-a", paths[0],
                               "--patch-b", str(joint), "--knowledge-pack-b", paths[1],
                               "--knowledge-pack-b", paths[2], *focus])
    assert pair.exit_code == 0, pair.output
    contrast = json.loads(pair.output)
    assert contrast["candidate_b"]["candidate_design_context"] == context
    assert contrast["candidate_a"]["candidate_design_context"]["nominations"][0]["record"]["statement"] == a["statement"]
    assert not contrast["selection_performed"]
    refused = runner.invoke(cli, args + ["--patch-file", str(invalid)])
    assert refused.exit_code == 0, refused.output
    view = json.loads(refused.output)["candidate_design_context"]
    assert view["status"] == "NOT_ASSESSED" and not view["direct_relations"]
    assert all(row["record_status"] == "NOT_ASSESSED" for row in view["nominations"])
    assert git("status", "--porcelain") == b""
