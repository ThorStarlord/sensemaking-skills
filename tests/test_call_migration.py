"""A clean final tree alone cannot decide which release goes first."""
import json
import subprocess
import sys

import pytest
from click.testing import CliRunner

from sensemaking_skills.cli import cli


def git(repo, *args, data=None):
    return subprocess.run(["git", *args], cwd=repo, input=data, stdout=subprocess.PIPE, check=True).stdout


def trial(tmp_path, old, new, first, last, other="", extra=()):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q")
    api, client = root / "api.py", root / "client.py"
    api.write_text(old + "\n")
    client.write_text("from api import price\nassert " + first + " == 5\n")
    if other:
        (root / "late.py").write_text("from api import price\n" + other + "\n")
    git(root, "add", ".")
    git(root, "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", "base")
    api.write_text(new + "\n")
    client.write_text("from api import price\nassert " + last + " == 5\n")
    patch = tmp_path / "both.patch"
    patch.write_bytes(git(root, "diff", "--no-color"))
    git(root, "restore", ".")
    result = CliRunner().invoke(cli, [
        "semantic", "patch-rehearsal", "--repo", str(root), "--patch-file", str(patch),
        "--call-contract-focus", "api.py#price", "--plan-call-migration", "--json", *extra,
    ])
    assert result.exit_code == 0, result.output
    assert not git(root, "status", "--porcelain")
    assert git(root, "worktree", "list", "--porcelain").count(b"worktree ") == 1
    return root, json.loads(result.output)["call_migration"]


OPTIONAL = "def price(value=5): return value"
REQUIRED = "def price(value): return value"


@pytest.mark.parametrize("reverse", [False, True])
def test_extract_and_run_every_prefix(tmp_path, reverse):
    values = (REQUIRED, OPTIONAL, "price(5)", "price()") if reverse else (OPTIONAL, REQUIRED, "price()", "price(5)")
    root, plan = trial(tmp_path, *values)
    assert plan["status"] == "ORDER_FOUND", plan
    expected = ["client.py", "api.py"]
    assert [s["path"] for s in plan["steps"]] == (expected[::-1] if reverse else expected)
    for step in plan["steps"]:
        git(root, "apply", "-", data=step["patch"].encode())
        subprocess.run([sys.executable, "-B", "client.py"], cwd=root, check=True)
    assert not plan["runtime_binding_established"] and not plan["action_authorized"]


def test_keyword_rename_needs_bridge_or_atomic_release(tmp_path):
    _, plan = trial(tmp_path, REQUIRED, "def price(amount): return amount", "price(value=5)", "price(amount=5)")
    assert plan["status"] == "NO_SINGLE_FILE_ORDER" and not plan["steps"]
    assert {r["next_path"] for r in plan["blockers"]} == {"api.py", "client.py"}


def test_new_caller_prevents_completion(tmp_path):
    _, plan = trial(tmp_path, OPTIONAL, REQUIRED, "price()", "price(5)", "price()")
    assert plan["status"] == "FINAL_MISMATCH" and not plan["steps"]
    assert plan["blockers"][0]["witness"]["caller_path"] == "late.py"


def test_unpacked_call_cannot_justify_a_release(tmp_path):
    _, plan = trial(tmp_path, OPTIONAL, REQUIRED, "price()", "price(5)", "price(*args)")
    assert plan["status"] == "INSUFFICIENT_EVIDENCE" and not plan["steps"]


def test_expand_then_contract_under_a_support_obligation(tmp_path):
    bridge = """def price(*, value=None, amount=None):
    if (value is None) == (amount is None):
        raise ValueError('supply one spelling')
    return value if amount is None else amount"""
    root, plan = trial(tmp_path, REQUIRED, bridge, "price(value=5)", "price(amount=5)",
                       "assert price(value=5) == 5")
    assert plan["status"] == "ORDER_FOUND", plan
    assert [s["path"] for s in plan["steps"]] == ["api.py", "client.py"]
    for step in plan["steps"]:
        git(root, "apply", "-", data=step["patch"].encode())
        for caller in ("client.py", "late.py"):
            subprocess.run([sys.executable, "-B", caller], cwd=root, check=True)
    # The final client changed, yet a supported old consumer still needs the bridge.
    (root / "api.py").write_text("def price(amount): return amount\n")
    assert subprocess.run([sys.executable, "-B", "late.py"], cwd=root, capture_output=True).returncode != 0


def test_compatible_shapes_can_still_change_results(tmp_path):
    root, plan = trial(tmp_path, OPTIONAL, "def price(value=5): return value + 1", "price()", "price(5)")
    assert plan["status"] == "ORDER_FOUND"
    for step in plan["steps"]:
        git(root, "apply", "-", data=step["patch"].encode())
    assert subprocess.run([sys.executable, "-B", "client.py"], cwd=root, capture_output=True).returncode != 0


def test_partial_inventory_does_not_issue_steps(tmp_path):
    _, plan = trial(tmp_path, OPTIONAL, REQUIRED, "price()", "price(5)", "price(5)\nprice(5)",
                    extra=("--limit", "1"))
    assert plan["status"] == "INSUFFICIENT_EVIDENCE" and not plan["steps"]


@pytest.mark.parametrize("outside", [None, "tests/test_extra.py", "helper.py"])
def test_two_contracts_require_opposite_orders(tmp_path, outside):
    root = tmp_path / "repo"
    root.mkdir()
    git(root, "init", "-q")
    client = "from a import price\nfrom c import fee\n"
    initial = {"a.py": OPTIONAL, "c.py": "def fee(): return 5",
               "b.py": client + "assert price() + fee() == 10"}
    changed = {"a.py": REQUIRED, "c.py": "def fee(value=5): return value",
               "b.py": client + "assert price(5) + fee(value=5) == 10"}
    if outside:
        (root / outside).parent.mkdir(exist_ok=True)
        initial[outside] = "# unrelated"
        changed[outside] = "from a import price\nprice()" if outside.startswith("tests/") else "flag = True"
    for path, text in initial.items():
        (root / path).write_text(text + "\n")
    git(root, "add", ".")
    git(root, "-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", "base")
    for path, text in changed.items():
        (root / path).write_text(text + "\n")
    patch = tmp_path / "input.patch"
    patch.write_bytes(git(root, "diff", "--no-color"))
    git(root, "restore", ".")
    result = CliRunner().invoke(cli, [
        "semantic", "patch-rehearsal", "--repo", str(root), "--patch-file", str(patch),
        "--call-contract-focus", "a.py#price", "--call-contract-focus", "c.py#fee",
        "--plan-call-migration", "--json",
    ])
    assert result.exit_code == 0, result.output
    plan = json.loads(result.output)["call_migration"]
    if outside:
        assert plan["status"] == "INSUFFICIENT_EVIDENCE" and not plan["steps"]
        assert outside in str(plan["reasons"])
        return
    assert [s["path"] for s in plan["steps"]] == ["c.py", "b.py", "a.py"], plan
    for step in plan["steps"]:
        git(root, "apply", "-", data=step["patch"].encode())
        subprocess.run([sys.executable, "-B", "b.py"], cwd=root, check=True)
    for path, text in changed.items():
        assert (root / path).read_text() == text + "\n"


def test_partial_inventory_keeps_known_blocker(tmp_path):
    _, plan = trial(tmp_path, OPTIONAL, REQUIRED, "price()", "price(extra=1)", "price()\nprice()",
                    extra=("--limit", "1"))
    assert plan["status"] == "FINAL_MISMATCH" and plan["reasons"]
    assert plan["blockers"][0]["witness"]["caller_path"] == "client.py"
