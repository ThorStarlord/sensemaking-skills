"""Focused decision-time goal recovery, through the ordinary CLI."""
import json

from click.testing import CliRunner

from sensemaking_skills.cli import cli
from test_semantic_knowledge import commit, git, repo


def test_goal_focus_preserves_purpose_references_and_standing(repo, tmp_path):
    root, _ = repo
    pack = root / ".sensemaking/knowledge/stewardship.json"
    data = json.loads(pack.read_text())
    doc = "docs/adr/0031-stewardship.md"
    focus = "goal:zzz-focus"

    def claim(identifier, kind, status="declared", authority="policy"):
        return dict(id=identifier, kind=kind, statement=f"Witness for {identifier}",
                    epistemic_status=status, authority_kind=authority,
                    authority_ref=doc, evidence_refs=[f"file:{doc}"])

    def edge(identifier, subject, predicate, object_):
        return dict(id=identifier, subject=subject, predicate=predicate,
                    object=object_, evidence_refs=[f"file:{doc}"])

    data["claims"].extend([
        claim(focus, "goal"), claim("goal:child", "goal"),
        claim("goal:milestone", "goal"),
        claim("hyp:transition", "hypothesis", "hypothetical", "hypothesis"),
        claim("observation:earlier", "observation", "observed", "document"),
        claim("opp:future", "opportunity", "hypothetical", "hypothesis"),
        claim("non-goal:unrelated", "non_goal"),
    ])
    data["relations"].extend([
        edge("edge:parent", focus, "serves_goal", "goal:continuity"),
        edge("edge:child", "goal:child", "serves_goal", focus),
        edge("edge:child-cap", "cap:replay", "serves_goal", "goal:child"),
        edge("edge:milestone", "goal:milestone", "references", focus),
        edge("edge:transition", "hyp:transition", "references", focus),
        edge("edge:standing", "observation:earlier", "references", focus),
        edge("edge:candidate", "opp:future", "candidate_opportunity_for", "goal:child"),
    ])
    pack.write_text(json.dumps(data), encoding="utf-8")
    sha = commit(root, "add scoped goal witnesses")
    runner = CliRunner()
    base = ["semantic", "workspace-query", "--repo", str(root), "--ref", sha,
            "--index-dir", str(tmp_path / "cache"), "--repository", "example/product",
            "--operation", "product-outline", "--json"]

    def read(args):
        result = runner.invoke(cli, args)
        assert result.exit_code == 0, result.output
        return json.loads(result.output)

    legacy = read(base + ["--limit", "1"])["product_outline"]
    assert "focus_goal" not in legacy and legacy["goals"][0]["claim_id"] != focus
    tiny = read(base + ["--subject", focus, "--limit", "1"])
    outline = tiny["product_outline"]
    goal = outline["goals"][0]
    assert outline["focus_goal"] == goal["claim_id"] == focus
    assert outline["total_counts"]["goals"] == 1 and outline["omitted_counts"]["goals"] == 0
    assert outline["non_goals"] == [] and outline["total_counts"]["non_goals"] == 0
    assert goal["broader_goal_links"][0]["claim_id"] == "goal:continuity"
    assert goal["assessed_standing"][0]["claim_id"] == "observation:earlier"
    assert outline["total_counts"]["explicit_references"] == 2
    assert outline["omitted_counts"]["explicit_references"] == 1
    assert outline["truncated"] and tiny["truncated"]
    assert tiny["claims"][0]["id"] == focus
    assert tiny["semantic_truth_established"] is False and tiny["action_authorized"] is False

    full = read(base + ["--subject", focus, "--limit", "50", "--include-candidates"])
    outline = full["product_outline"]
    goal = outline["goals"][0]
    assert {r["claim_id"] for r in goal["explicit_references"]} == {"goal:milestone", "hyp:transition"}
    assert all(r["predicate"] == "references" and r["object"] == focus
               and r["claim_evidence_refs"] and r["relation_evidence_refs"] for r in goal["explicit_references"])
    assert goal["indirect_implementation_routes"][0]["via_goal_claim_id"] == "goal:child"
    assert goal["indirect_candidate_opportunities"][0]["claim_id"] == "opp:future"
    assert all(v == 0 for v in outline["omitted_counts"].values())
    assert outline["coverage_complete"] is False
    assert {"edge:parent", "edge:milestone", "edge:transition", "edge:standing"} <= {r["id"] for r in full["relations"]}
    assert "non-goal:unrelated" not in {c["id"] for c in full["claims"]}

    db = tmp_path / "explicit.sqlite"
    read(["semantic", "knowledge-build", "--repo", str(root), "--target-ref", sha,
          "--repository", "example/product", "--db", str(db), "--json"])
    explicit = read(["semantic", "knowledge-query", "--db", str(db), "--target-ref", sha,
                     "--repository", "example/product", "--operation", "product-outline",
                     "--subject", focus, "--limit", "50", "--include-candidates", "--json"])
    assert explicit["product_outline"] == full["product_outline"]

    for missing in ("goal:missing", "cap:replay"):
        refused = runner.invoke(cli, base + ["--subject", missing])
        assert refused.exit_code != 0 and "NOT ASSESSED" in refused.output
    assert not git(root, "status", "--porcelain")
