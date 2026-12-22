import json
from pathlib import Path

from click.testing import CliRunner
import pytest

from sensemaking_skills.cli import cli
from sensemaking_skills.design_lab import infer_operation, intervene

ROOT = Path(__file__).resolve().parents[1] / "docs/normal-use/design-lab"


def run(model, *args):
    result = CliRunner().invoke(cli, ["semantic", "design-lab", "--model", "-", *args],
                                input=json.dumps(model))
    assert result.exit_code == 0, result.output
    return json.loads(result.output)


def test_separating_case_is_distinct_from_its_answer_key():
    model = json.loads((ROOT / "boarding.json").read_text())
    args = ["--situation", "normal", "--remove", "phone", "--remove", "network"]
    host = run(model, *args)
    assert host["removed"] == ["network"]
    assert host["outcomes"]["ticket scanning"]["status"] == "found"
    assert host["outcomes"]["online verification"]["status"] == "unreachable_in_model"
    case = run(model, *args, "--brief-only")
    assert case == host["brief"] and set(case) == {"goal", "budget", "available"}
    assert "network" not in case["available"]


def test_limit_does_not_discard_a_rival():
    m = dict(goal=["g"], situations={"s": ["x"]}, designs={"A": ["a"], "B": ["b", "c"]},
             operations={"a": dict(needs=["x"], adds=["g"]), "b": dict(adds=["g"]),
                         "c": dict(adds=["q"])})
    assert intervene(m, "s", remove=["x"], limit=2)["status"] == "limit"
    assert intervene(m, "s", remove=["x"])["status"] == "contrast"


def test_two_artifacts_are_jointly_required():
    model = json.loads((ROOT / "offline.json").read_text())
    args = ["--prepare", "maintainer", "--carry", "operating rules", "--carry", "answer-free case"]
    plan = run(model, "--situation", "disconnected successor", *args)
    assert plan["status"] == "proposed_transfer"
    assert len(plan["transfer"]) == 2
    assert all(r["status"] == "unreachable_in_model" for r in plan["without"].values())
    assert run(model, "--situation", "host available", *args)["status"] == "already_reachable"
    with pytest.raises(ValueError):
        intervene(model, "disconnected successor", prepare="maintainer", carry=model["goal"])


def test_invent_probe_and_learn_from_the_outcome():
    data = dict(effect="accepted", success=[["local copy", "online"]], failure=[[], ["expired"]])
    first = run(data, "--infer-operation")
    assert len(first["operations"]) == 2
    assert first["probe"]["change"] == "local copy"
    data["failure"].append(first["probe"]["trial"])
    assert infer_operation(data)["operations"] == [
        {"needs": ["local copy"], "excludes": [], "adds": ["accepted"]}]
    data["failure"].append(data["success"][0])
    result = infer_operation(data)
    assert result["status"] == "indistinguishable_outcomes"
    assert result["conflicts"][0]["failure"] == 3
    assert infer_operation(dict(effect="z", success=[["a"], ["b"]], failure=[[]]))[
        "status"] == "no_consistent_conjunction"


def test_negative_guard_and_minimality():
    data = dict(effect="admitted", success=[["ticket"], ["ticket", "phone"]],
                failure=[["ticket", "used"], []])
    assert infer_operation(data)["operations"] == [
        {"needs": ["ticket"], "excludes": ["used"], "adds": ["admitted"]}]
    with pytest.raises(ValueError):
        infer_operation(dict(data, effect="ticket"))
