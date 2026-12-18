"""Exercise deterministic owner-intent projections through the native index."""
from __future__ import annotations

import copy
import json
import subprocess

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.continuity import prepare_pack
from sensemaking_skills.semantic_architecture.continuity_projection import render_owner_intent
from sensemaking_skills.semantic_architecture.knowledge_sources import build_knowledge_snapshot
from sensemaking_skills.semantic_architecture.knowledge_store import query_knowledge, store_snapshot


def _git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


def _commit(root):
    _git(root, "add", "-A")
    _git(root, "commit", "-qm", "fixture")
    return _git(root, "rev-parse", "HEAD")


@pytest.fixture
def indexed(tmp_path):
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-q")
    _git(root, "config", "user.name", "Fixture")
    _git(root, "config", "user.email", "fixture@example.invalid")
    (root / "intent_source.md").write_text("Owner source\n", encoding="utf-8")
    base = _commit(root)
    source = [{"path": "intent_source.md", "quote": "Owner source"}]
    intent = dict(
        object_id="intended-purpose", record_type="owner_intent", statement="Proposed purpose",
        producer="owner-intent-reconstruction", standing="agent_inference",
        sources=source, consumes=[], role="purpose", owner_attribution="Inference, unapproved",
        ratification_question="Is this the purpose?", revises=None,
    )
    pack = prepare_pack(root, base, [intent])
    prior = pack["claims"][0]["id"]
    current = dict(intent, statement="Revised purpose", revises=prior,
                   ratification_question="Is this revised purpose?")
    pack = prepare_pack(root, base, [current], pack)
    current_id = pack["claims"][-1]["id"]
    state = dict(object_id="product-state", record_type="developmental_state", statement="Product state",
                 producer="builder", standing="proposed", sources=source, consumes=[current_id],
                 dimension="architecture", stage="build", effect="Possible change",
                 claim_ceiling="Not realized", previous_state=None)
    pack = prepare_pack(root, base, [state], pack)
    pack_path = root / ".sensemaking/knowledge/continuity.json"
    pack_path.parent.mkdir(parents=True)
    pack_path.write_text(json.dumps(pack), encoding="utf-8")
    ref = _commit(root)
    db = tmp_path / "index.sqlite"
    store_snapshot(db, build_knowledge_snapshot(root, repository="example/test", target_ref=ref), source_root=root)
    return db, ref, prior, current_id, pack["claims"][-1]["id"]


def test_projection_current_history_queue_and_native_check(tmp_path, indexed):
    db, ref, prior, current, state = indexed
    payload = query_knowledge(db, repository="example/test", target_ref=ref,
                              operation="continuity-context", limit=250)
    rendered = render_owner_intent(payload)
    assert current in rendered and prior in rendered and state not in rendered
    assert ref not in rendered
    assert "intent_source.md" in rendered
    assert "agent\\_inference" in rendered
    queue = rendered.split("## Pending owner ratification")[1].split("## Historical")[0]
    assert current in queue and prior not in queue and "Is this revised purpose?" in queue
    output = tmp_path / "living-owner-intent.md"
    args = ["semantic", "continuity-render", "--db", str(db), "--repository", "example/test",
            "--target-ref", ref, "--output", str(output)]
    runner = CliRunner()
    assert runner.invoke(cli, args + ["--check"]).exit_code != 0
    assert not output.exists()
    result = runner.invoke(cli, args)
    assert result.exit_code == 0, result.output
    assert output.read_bytes() == rendered.encode("utf-8")
    assert runner.invoke(cli, args + ["--check"]).exit_code == 0
    output.write_bytes(b"stale")
    assert runner.invoke(cli, args + ["--check"]).exit_code != 0
    assert output.read_bytes() == b"stale"
    assert runner.invoke(cli, args).exit_code == 0
    assert output.read_bytes() == rendered.encode("utf-8")


def test_projection_refuses_truncated_or_inconsistent_queue(indexed):
    db, ref, *_ = indexed
    payload = query_knowledge(db, repository="example/test", target_ref=ref,
                              operation="continuity-context", limit=250)
    truncated = copy.deepcopy(payload)
    truncated["truncated"] = True
    with pytest.raises(ValueError, match="complete"):
        render_owner_intent(truncated)
    invalid = copy.deepcopy(payload)
    invalid["continuity"]["owner_ratification_queue"] = []
    with pytest.raises(ValueError, match="ratification queue"):
        render_owner_intent(invalid)
    reordered = copy.deepcopy(payload)
    reordered["claims"].reverse()
    reordered["continuity"]["current_ids"].reverse()
    assert render_owner_intent(reordered) == render_owner_intent(payload)
