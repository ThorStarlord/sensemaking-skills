import json
from pathlib import Path

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.consequence import rehearse

ROOT = Path(__file__).resolve().parents[1] / "docs/normal-use/consequence"


def load(name):
    return json.loads((ROOT / name).read_text(encoding="utf8"))


def test_reader_sees_only_works_and_can_disagree():
    data = load("work.json")
    packet = rehearse(data)
    for path in data["paths"]:
        assert path["intent"] not in json.dumps(packet)
    response = packet["return"]
    for answer in response["answers"].values():
        answer.update(choice="A", reason="Both could fit.")
    result = rehearse(data, response)
    assert {r["result"] for r in result["readings"]} == {"aligned", "different"}
    assert not result["action_authorized"]
    response["answers"]["1"]["choice"] = "?"
    assert rehearse(data, response)["readings"][0]["result"] == "uncertain"
    del response["answers"]["2"]
    with pytest.raises(ValueError, match="every"):
        rehearse(data, response)


def test_changed_premise_invalidates_return():
    reading = load("reading.json")
    assert len(rehearse(load("work.json"), reading)["readings"]) == 2
    with pytest.raises(ValueError, match="changed"):
        rehearse(load("revision.json"), reading)
    repeated = load("work.json")
    repeated["paths"][0]["later"] = repeated["paths"][1]["later"]
    with pytest.raises(ValueError, match="indistinguishable"):
        rehearse(repeated)


def test_cli():
    args = ["semantic", "consequence", "--work", str(ROOT / "work.json")]
    runner = CliRunner()
    assert "return" in json.loads(runner.invoke(cli, args).output)
    assert runner.invoke(cli, args + ["--review", str(ROOT / "reading.json")]).exit_code == 0
    bad = runner.invoke(cli, args[:-1] + ["-"], input='{"paths": [], "paths": []}')
    assert bad.exit_code and "duplicate" in bad.output


def test_receiving_agent_replay():
    result = rehearse(load("revision.json"), load("second.json"))
    assert [row["result"] for row in result["readings"]] == ["aligned", "aligned"]
    assert (ROOT / "story.md").read_text(encoding="utf8").endswith(
        (ROOT / "continuation.md").read_text(encoding="utf8")
    )
