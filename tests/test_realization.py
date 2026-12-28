import json

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli
from sensemaking_skills.semantic_architecture.realization import compare


def test_branch_rejoin_and_reconsider():
    target = {"a": 1, "b": 2}
    runs = {"left": {"a": 1, "b": 0}, "right": {"a": 2, "b": 2}}
    report = compare(target, runs, "left")
    assert report["candidate_pairs"] == [
        dict(
            arms=["left", "right"], protect_from_first=["a"], protect_from_second=["b"]
        )
    ]
    assert report["observed_contrasts"]["right"]["regressions"] == ["a"]
    runs["combined"] = target.copy()
    assert compare(target, runs, "left")["candidate_pairs"] == []
    assert compare(target, runs, "combined")["next_inquiry"].startswith("retain")
    for row in runs.values():
        row["c"] = 0
    report = compare(dict(target, c=3), runs, "combined")
    assert report["shared_failures"] == ["c"]


@pytest.mark.parametrize("row", [{}, {"a": True}, {"a": None}, {"a": 1, "extra": 2}])
def test_no_credit_for_incomparable_runs(row):
    with pytest.raises(ValueError):
        compare({"a": 1}, {"x": row}, "x")


def test_cli(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    a.write_text('{"case":1}')
    b.write_text('{"x":{"case":1}}')
    cmd = ["semantic", "compare-realizations", str(a), str(b), "--baseline", "x"]
    assert json.loads(CliRunner().invoke(cli, cmd).output)["sufficient"] == ["x"]
    b.write_text('{"x":{"case":0,"case":1}}')
    assert CliRunner().invoke(cli, cmd).exit_code == 1


def test_reissued_receipts_and_hidden_owner():
    import runpy
    from pathlib import Path

    root = Path(__file__).resolve().parents[1] / "experiments/roadmap-realization"
    trial = runpy.run_path(str(root / "probe.py"))
    expected = json.loads((root / "expectations.json").read_text())
    assert trial["fingerprints"]() == json.loads((root / "inputs.json").read_text())
    results = trial["run"]()
    assert results == json.loads((root / "observed.json").read_text())
    assert compare(expected, results, "plain")["shared_failures"] == ["delegated_retry"]
    assert trial["CASES"]["other_actor"] == trial["CASES"]["delegated_retry"]
    apply = runpy.run_path(str(root / "successor.py"))["apply"]
    assert trial["probe"](apply, trusted=True) == expected
    with pytest.raises(ValueError):
        apply(None, trial["FIRST"])


def test_identical_inputs_override_the_apparent_winner():
    target = {"a": 1, "b": 2}
    report = compare(target, {"lucky": target}, "lucky", {"a": "same", "b": "same"})
    assert report["indistinguishable_cases"] == [["a", "b"]]
    assert report["sufficient"] == []
    assert report["inputs_checked"]
    assert "distinguishing" in report["next_inquiry"]


def test_shared_failure_prevents_premature_combination():
    target = {"a": 1, "b": 1, "c": 1}
    arms = {"x": dict(a=1, b=0, c=0), "y": dict(a=0, b=1, c=0)}
    result = compare(target, arms, "x")
    assert not result["inputs_checked"]
    assert not result["candidate_pairs"]
    assert result["shared_failures"] == ["c"]


def test_explicit_null_fingerprints_fail_closed(tmp_path):
    files = [tmp_path / name for name in ("expected", "observed", "inputs")]
    for path, value in zip(files, [{"a": 1}, {"x": {"a": 1}}, None]):
        path.write_text(json.dumps(value))
    a, b, c = map(str, files)
    result = CliRunner().invoke(
        cli,
        ["semantic", "compare-realizations", a, b, "--baseline", "x", "--inputs", c],
    )
    assert result.exit_code == 1 and "fingerprint map" in result.output
