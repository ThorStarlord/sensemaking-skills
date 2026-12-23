import copy
import json
import subprocess

from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.decision_replay import carry_forward
from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
from sensemaking_skills.semantic_architecture.knowledge_store import store_snapshot
from sensemaking_skills.semantic_architecture.owner_brief import render_owner_brief
from test_forward_stage_projection import REPOSITORY, build_forward_chain, repo  # noqa: F401


def test_committed_and_replayed_outputs_are_separate(repo, tmp_path):  # noqa: F811
    built = build_forward_chain(repo, tmp_path)
    brief = repo / "docs/owner-decision-brief.md"
    brief.parent.mkdir(exist_ok=True)
    text = render_owner_brief(built["payload"])
    db = tmp_path / "replay.sqlite"
    refs = []
    for value in (text, text + "extra"):
        brief.write_text(value, encoding="utf8")
        subprocess.run(["git", "add", "docs"], cwd=repo, check=True)
        subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", "commit", "-qm", "publish brief"],
            cwd=repo,
            check=True,
        )
        refs.append(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip())
        snapshot = build_knowledge_snapshot(repo, repository=REPOSITORY, target_ref=refs[-1])
        store_snapshot(db, snapshot, source_root=repo)
    args = ["semantic", "decision-replay", "--repo", str(repo), "--repository", REPOSITORY,
            "--before-db", str(db), "--before-ref", refs[0], "--after-db", str(db), "--after-ref", refs[1]]
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert not data["historical_record_vs_replay"]["changed"]
    assert not data["changed_inputs_same_renderer"]["changed"]
    assert data["current_record_vs_replay"]["changed"]
    assert not data["current_record_vs_replay"]["opening_diff"]
    assert not data["action_authorized"]
    assert CliRunner().invoke(cli, args[:-1] + ["HEAD"]).exit_code != 0


def test_carry_forward_refuses_invented_history():
    def snapshot(name, prior):
        return {"claims": [{"id": name, "statement": name, "attributes": {"continuity_v1": {
            "record_type": "adaptive_selection", "previous_state": prior}}}],
                "continuity": {"current_ids": [name]}}
    a, b = snapshot("a", None), snapshot("b", "a")
    assert carry_forward(a, a)["status"] == "selection_already_retained"
    assert carry_forward(a, b)["status"] == "history_missing_or_inconsistent"
    assert carry_forward(b, a)["status"] == "not_direct_successors"
    b["claims"].append(copy.deepcopy(a["claims"][0]))
    b["claims"][-1]["statement"] = "other"
    assert carry_forward(a, b)["status"] == "history_missing_or_inconsistent"


def test_successor_keeps_displaced_review_as_history_only():
    from sensemaking_skills.semantic_architecture.decision_replay import handoff

    def row(key, stage, previous=None, consumes=()):
        return {"id": key, "statement": key, "evidence_refs": ["evidence"],
                "attributes": {"continuity_v1": {
                    "record_type": "forward_stage" if stage == "development-roadmap" else "developmental_state",
                    "object_id": key, "stage": stage, "standing": "active" if stage == "development-roadmap" else "observed",
                    "previous_state": previous, "consumes": consumes}}}

    start = row("a", "development-roadmap")
    middle = row("b", "development-roadmap", "a", ["finding"])
    end = row("c", "development-roadmap", "b")
    prior = {"claims": [start], "continuity": {"current_ids": ["a"]}}
    latest = {"claims": [start, middle, end, row("finding", "verification"),
                         row("earlier", "review", consumes=["finding"]),
                         row("later", "review", "earlier")],
              "continuity": {"current_ids": ["c", "finding", "later"], "owner_ratification_queue": []}}
    result = handoff(prior, latest)
    assert result["path"] == ["b", "c"]
    assert result["findings"][0]["current"]
    review, = result["findings"][0]["reviews"]
    assert review["id"] == "earlier" and not review["current"]
    latest["claims"].remove(middle)
    assert handoff(prior, latest)["status"] == "unconnected_history"


def test_replay_simulates_prior_selection_without_changing_index(monkeypatch):
    from sensemaking_skills.semantic_architecture import decision_replay as module

    def move(key, previous):
        return {"id": key, "statement": key, "attributes": {"continuity_v1": {
            "record_type": "adaptive_selection", "previous_state": previous}}}

    a, b = move("a", None), move("b", "a")
    prior = {"claims": [a], "continuity": {"current_ids": ["a"]}}
    latest = {"claims": [a, b], "continuity": {"current_ids": ["b"]}}
    saved = copy.deepcopy(latest)

    def render(data):
        assert data["continuity"]["current_ids"] == ["a"]
        return "**What to decide next**\nreconsider\n## 1. Upstream stage choices"

    monkeypatch.setattr(module, "render_owner_brief", render)
    assert carry_forward(prior, latest)["opening"] == "reconsider"
    assert saved == latest


def test_obsolete_move_reopens_but_deferred_rival_is_not_a_premise():
    from sensemaking_skills.semantic_architecture.decision_replay import handoff

    def claim(key, **overrides):
        profile = dict(record_type="forward_stage", stage="development-roadmap",
                       standing="active", object_id="plan", previous_state=None, consumes=[])
        profile.update(overrides)
        return dict(id=key, statement=key, attributes={"continuity_v1": profile}, evidence_refs=[])

    old = claim("stage:old")
    new = claim("stage:new", previous_state=old["id"])
    rival = claim("stage:rival", standing="deferred", object_id="rival")
    move = claim("move", record_type="adaptive_selection", stage=None, standing="selected",
                 consumes=[old["id"], rival["id"]], object_id="move")
    prior = dict(claims=[old], continuity=dict(current_ids=[old["id"]]))
    latest = dict(claims=[old, new, rival, move],
                  continuity=dict(current_ids=[new["id"], "move"], owner_ratification_queue=[]))
    result, = handoff(prior, latest)["moves"]
    assert result["status"] == "reassess_before_reuse"
    changed, = result["recheck_inputs"]
    assert changed["prior"] == old["id"]
    assert changed["replacements"][0]["id"] == new["id"]


def test_changed_evidence_reopens_retained_move(tmp_path, monkeypatch):
    from sensemaking_skills.semantic_architecture import decision_replay as dr

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    path = tmp_path / "docs/development-brief.md"
    path.parent.mkdir()
    refs = []
    for text in ("pending", "comparison finished"):
        path.write_text(text)
        subprocess.run(["git", "add", "docs"], cwd=tmp_path, check=True)
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                        "commit", "-qm", text], cwd=tmp_path, check=True)
        refs.append(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=tmp_path, text=True).strip())
    monkeypatch.setattr(dr, "_read", lambda *a: ({"continuity": {"current_ids": ["a"]}}, ""))
    monkeypatch.setattr(dr, "render_owner_brief", lambda p: "")
    monkeypatch.setattr(dr, "handoff", lambda *a: {"moves": [
        {"id": name, "status": "no_direct_change_detected"} for name in ("a", "b")]})
    result = dr.replay(tmp_path, "sample", None, refs[0], None, refs[1], True)["handoff"]
    assert result["evidence_changes"]["paths"] == ["docs/development-brief.md"]
    assert [m["status"] for m in result["moves"]] == ["reassess_before_reuse"] * 2
    assert "order" in result["moves"][1]["evidence_review"]
    same = dr.replay(tmp_path, "sample", None, refs[1], None, refs[1], True)["handoff"]
    assert not same["evidence_changes"]["count"]
