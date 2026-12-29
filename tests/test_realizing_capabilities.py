from pathlib import Path
import json
import subprocess
import sys

RELAY = Path(__file__).resolve().parents[1] / "experiments/realization/relay.py"


def test_successive_realization(tmp_path):
    def call(*args, ok=True):
        proc = subprocess.run(
            [sys.executable, RELAY, *args],
            cwd=tmp_path,
            capture_output=True,
            text=True,
            timeout=15,
        )
        assert (proc.returncode == 0) == ok, proc.stdout + proc.stderr
        return proc.stdout + proc.stderr

    goal = tmp_path / "goal.json"
    state = tmp_path / "progress.json"
    plan = dict(goal="Publish an editor", actions={"read.py": "read text"})
    goal.write_text(json.dumps(plan))
    first = tmp_path / "read.py"
    first.write_text("from editor import read\nassert read()=='text'")
    editor = tmp_path / "editor.py"
    editor.write_text("def read(): return 'text'")
    call("select")
    call("advance", "read.py")
    saved = state.read_bytes()
    second = tmp_path / "write.py"
    second.write_text(
        "from pathlib import Path\nPath('ran').touch()\nfrom editor import write\nassert write('a')=='A'"
    )
    plan["actions"]["write.py"] = "write uppercase"
    goal.write_text(json.dumps(dict(plan, goal="other")))
    call("extend", "write.py", ok=False)
    assert state.read_bytes() == saved
    goal.write_text(json.dumps(plan))
    call("extend", "write.py")
    saved = state.read_bytes()
    (tmp_path / "unrelated.py").write_text("pass")
    call("advance", "unrelated.py", ok=False)
    assert "MISSING" in call("probe", "write.py", ok=False)
    (tmp_path / "ran").unlink()
    editor.write_text("def read(): return 'oops'")
    assert "STALE" in call("advance", "write.py", ok=False)
    assert not (tmp_path / "ran").exists()
    editor.write_text("def read(): return 'text'\ndef write(text): return text.upper()")
    call("probe", "write.py")
    assert state.read_bytes() == saved
    call("advance", "write.py")
    assert call("resume").count("Verified") == 2
    first.write_text("pass")
    assert "check changed" in call("resume", ok=False)


def test_reordered_plan_during_check_cannot_advance(tmp_path):
    goal = tmp_path / "goal.json"
    goal.write_text(
        json.dumps(
            {"goal": "retain order", "actions": {"a.py": "first", "b.py": "second"}}
        )
    )
    (tmp_path / "a.py").write_text(
        "import json, pathlib\np=pathlib.Path('goal.json')\nplan=json.loads(p.read_text())\n"
        "plan['actions']=dict(reversed(list(plan['actions'].items())))\np.write_text(json.dumps(plan))"
    )
    (tmp_path / "b.py").write_text("pass")
    subprocess.run([sys.executable, RELAY, "select"], cwd=tmp_path, check=True)
    result = subprocess.run([sys.executable, RELAY, "advance", "a.py"], cwd=tmp_path)
    assert result.returncode != 0
    assert json.loads((tmp_path / "progress.json").read_text())["done"] == []


def test_optimized_environment_cannot_skip_acceptance(tmp_path, monkeypatch):
    monkeypatch.setenv("PYTHONOPTIMIZE", "1")
    (tmp_path / "goal.json").write_text(
        json.dumps({"goal": "retain checks", "actions": {"a.py": "must fail"}})
    )
    (tmp_path / "a.py").write_text("assert False")
    subprocess.run([sys.executable, RELAY, "select"], cwd=tmp_path, check=True)
    result = subprocess.run([sys.executable, RELAY, "advance", "a.py"], cwd=tmp_path)
    assert result.returncode != 0
    assert json.loads((tmp_path / "progress.json").read_text())["done"] == []
