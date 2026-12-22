import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.design_lab import explore

EXAMPLES = Path(__file__).resolve().parents[1] / "docs/normal-use/design-lab"


def load(name):
    return json.loads((EXAMPLES / f"{name}.json").read_text(encoding="utf8"))


def results(model, **kwargs):
    return {(r["design"], r["situation"]): r for r in explore(model, **kwargs)["journeys"]}


def test_exchange_combination_across_situations():
    model = load("challenge")
    rows = results(model)
    for design in model["designs"]:
        assert rows[design, "successor"]["status"] == "unreachable_in_model"
    common = rows[None, None]
    assert common["requires_combination"]
    assert common["steps"] == ["draft independently", "open incumbent",
                                "check draft against prior constraint", "use shared acceptance case"]
    assert all(x["status"] == "reached" for x in common["replay"].values())
    solo = rows["independent workshop", "same author"]
    assert solo["replay"]["successor"]["missing"] == ["author present"]
    assert results(model, limit=1)[None, None]["status"] == "limit"


def test_budget_and_missing_join_condition_through_cli():
    runner = CliRunner()
    args = ["semantic", "design-lab", "--model", "-"]
    result = runner.invoke(cli, args, input=json.dumps(load("boarding")))
    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert not data["action_authorized"] and not data["real_world_verified"]
    rows = {(r["design"], r["situation"]): r for r in data["journeys"]}
    offline = rows[None, "also offline"]
    assert offline["cost"] == 50 and offline["requires_combination"]
    assert offline["replay"]["scanner only offline"]["missing"] == ["name index"]
    assert rows[None, "dead battery, late"]["cost"] == 40
    assert rows[None, None]["status"] == "unreachable_in_model"
    assert rows["ticket scanning", "dead battery, late"]["status"] == "unreachable_in_model"
    assert runner.invoke(cli, args, input='{"a":1,"a":2}').exit_code != 0


def test_budget_trace_and_destructive_transition():
    model = dict(goal=["result"], situations={"free": ["start"], "rush": ["start"]},
                 budgets={"free": 5, "rush": 4},
                 operations={"use": dict(needs=["start"], removes=["start"], adds=["key"], cost=0),
                             "finish": dict(needs=["key"], excludes=["start"], adds=["result"], cost=5),
                             "loop": dict(needs=["key"], removes=["key"], adds=["start"], cost=0)},
                 designs={"a": ["use", "loop"], "b": ["finish"]})
    rows = results(model)
    assert rows[None, "free"]["replay"]["rush"]["status"] == "over_budget"
    assert rows[None, None]["status"] == "unreachable_in_model"
    model["budgets"]["rush"] = 5
    assert results(model)[None, None]["cost"] == 5


@pytest.mark.parametrize("invalid", [-1, True, 1.5, 1000001])
def test_bad_units(invalid):
    model = load("boarding")
    model["operations"]["desk reprint"]["cost"] = invalid
    with pytest.raises(ValueError):
        explore(model)


def test_cheap_long_prefix_does_not_suppress_the_shortcut():
    bits = list("abcde")
    ops = {bit: dict(needs=bits[:n], removes=bits[:n], excludes=[bit], adds=[bit], cost=0)
           for n, bit in enumerate(bits)}
    ops.update(join=dict(needs=bits, removes=bits, adds=["ready"], cost=0),
               shortcut=dict(removes=bits, adds=["ready"], cost=1),
               finish=dict(needs=["ready"], adds=["done"], cost=0),
               expensive=dict(adds=["done"], cost=99))
    model = dict(goal=["done"], situations={"start": []}, operations=ops,
                 designs={"all": list(ops), "direct": ["shortcut", "finish"]})
    assert results(model)["all", "start"]["cost"] == 1


def test_portfolio_sacrifices_local_speed_for_one_workflow():
    plan = explore(load("boarding"))["portfolio"]
    assert plan["unserved"] == ["roster stale", "scanner only offline"]
    assert not plan["needs_routing"]
    route, = plan["routes"]
    assert route["cost"] == 50 and len(route["situations"]) == 3
    assert route["requires_combination"]


def test_branches_need_a_real_routing_signal():
    m = dict(goal=["done"], situations={"left": ["l"], "right": ["r"]},
             operations={"L": dict(needs=["l"], adds=["done"]),
                         "R": dict(needs=["r"], adds=["done"]),
                         "slow": dict(adds=["done"], cost=10)},
             designs={"a": ["L", "slow"], "b": ["R"]})
    assert explore(m)["portfolio"]["routes"][0]["steps"] == ["slow"]
    m["budgets"] = {"left": 1, "right": 1}
    plan = explore(m)["portfolio"]
    assert plan["needs_routing"] and len(plan["routes"]) == 2
    assert explore(m, limit=1)["portfolio"]["status"] == "limit"


def test_revealed_tradeoff_changes_under_budget():
    model = load("tradeoff")
    options = explore(model, compare_builds=True)
    small = options["small_build"]
    assert small["operations"] == ["ask host to run", "run locally"]
    assert small["needs_routing"]
    common, = options["portfolio"]["routes"]
    assert common["steps"] == ["extract case", "redact case", "simulate by hand"]
    model["budgets"] = {"local": 3, "remote": 2}
    assert explore(model)["portfolio"]["needs_routing"]


def test_minimum_build_keeps_unsolved_cases_visible():
    plan = explore(load("boarding"), compare_builds=True)["small_build"]
    assert plan["operations"] == ["mark roster and admit", "match ID to manifest"]
    assert plan["unserved"] == ["roster stale", "scanner only offline"]
    assert plan["routes"][0]["requires_combination"]
