import sys
import subprocess
from pathlib import Path

from reconcile_queue import reconcile
from discover import discover
from producer import Store, build_starter_register, dispatch, issue


def test_discovery(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def git(*args):
        return subprocess.check_output(["git", *args])

    git("init", "-q")

    def commit():
        git("add", ".")
        git(
            "-c",
            "user.name=test",
            "-c",
            "user.email=test@example.org",
            "commit",
            "-qm",
            "fixture",
        )

    Path("old.py").write_text("def keep(queue, action): pass")
    commit()
    assert not discover("HEAD", "old.py")["leads"]
    Path("new.py").write_text(
        "raise RuntimeError\ndef verify(queue, action, ack): pass"
    )
    commit()
    Path("new.py").write_text("")
    (lead,) = discover("HEAD~", "old.py")["leads"]
    assert lead["function"] == "verify" and lead["other"] == ["ack"]


def test_restore(tmp_path):
    queue, dest = tmp_path / "queue", tmp_path / "dest"
    Store(dest).initialize(build_starter_register("probe"))
    initial = dest.read_bytes()
    for i in (1, 2, 3):
        issue(
            queue,
            f"A{i}",
            transition_id=f"TR-00{i}",
            responsibility_id="INIT-001",
            expected_state="proposed",
            resulting_state="proposed",
            reason="review",
            evidence="record",
            authority="Ana",
        )
    ack = dispatch(queue, dest, "A1", "Ana")
    records = {
        "A1": dict(transition_id="TR-001", principal="Ana", ack=ack),
        "A2": dict(transition_id="TR-002", principal="Ana"),
    }
    assert reconcile(queue, dest, records)["actions"]["A1"]["status"] == "observed"
    dest.write_bytes(initial)
    before = queue.read_bytes()
    report = reconcile(queue, dest, records)
    assert not report["action_authorized"]
    assert [row["status"] for row in report["actions"].values()] == [
        "acknowledged action missing at destination",
        "unconfirmed",
        "missing issuer record",
    ]
    assert (before, initial) == (queue.read_bytes(), dest.read_bytes())


def test_repurposed_result(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "-q"], check=True)

    def commit():
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=test",
                "-c",
                "user.email=test@example.org",
                "commit",
                "-qm",
                "fixture",
            ],
            check=True,
        )

    Path("old.py").write_text("def export(): pass\ndef run(): export()")
    commit()
    Path("new.py").write_text("def preview(blob): pass")
    Path("consumer.py").write_text(
        "from new import preview as view\ndef batch(data): return view(data)"
    )
    Path("parent.py").write_text(
        "from ..old import export\nfrom ..new import preview\ndef wrong():\n    x=export()\n    preview(x)"
    )
    Path("example.py").write_text("""from old import export as send
from new import preview as show
raise RuntimeError
def demo():
    result = send()
    show(blob=result)
    result = None
    show(result)
""")
    commit()
    report = discover("HEAD~", "old.py")
    assert not report["leads"]
    assert any(
        c["function"] == "batch" and c["uses"]["function"] == "preview"
        for c in report["callers"]
    )
    (bridge,) = report["reuse_examples"]
    assert bridge["consumer"]["function"] == "preview"
    assert bridge["discarded_at"] == [2] and bridge["use_line"] == 6


def test_record_first_dispatch(tmp_path):
    import json
    import pytest
    from capture import dispatch_and_record

    queue, dest, archive = (
        tmp_path / name for name in ("queue", "dest", "issuer.json")
    )
    Store(dest).initialize(build_starter_register("probe"))
    initial = dest.read_bytes()
    issue(
        queue,
        "A1",
        transition_id="TR-001",
        responsibility_id="INIT-001",
        expected_state="proposed",
        resulting_state="proposed",
        reason="review",
        evidence="record",
        authority="Ana",
    )
    with pytest.raises(ValueError):
        dispatch_and_record(queue, dest, "A1", "TR-002", "Ana", archive)
    with pytest.raises(ValueError):
        dispatch_and_record(queue, dest, "A1", "TR-001", "Bob", archive)
    assert dest.read_bytes() == initial and not archive.exists()
    dispatch_and_record(queue, dest, "A1", "TR-001", "Ana", archive)
    dest.write_bytes(initial)
    with pytest.raises(FileExistsError):
        dispatch_and_record(queue, dest, "A1", "TR-001", "Ana", archive)
    report = reconcile(queue, dest, json.loads(archive.read_text()))
    assert (
        report["actions"]["A1"]["status"]
        == "acknowledged action missing at destination"
    )
    assert dest.read_bytes() == initial


def test_backup_forks(tmp_path):
    import json
    from capture import dispatch_and_record

    queue, left, right, both, first, second = (
        tmp_path / name
        for name in ("queue", "left", "right", "both", "1.json", "2.json")
    )
    Store(left).initialize(build_starter_register("probe"))
    right.write_bytes(left.read_bytes())
    for i in (1, 2, 3):
        issue(
            queue,
            f"A{i}",
            transition_id=f"TR-00{i}",
            responsibility_id="INIT-001",
            expected_state="proposed",
            resulting_state="proposed",
            reason="review",
            evidence="record",
            authority="Ana",
        )
    dispatch_and_record(queue, left, "A1", "TR-001", "Ana", first)
    dispatch_and_record(queue, right, "A2", "TR-002", "Ana", second)
    both.write_bytes(left.read_bytes())
    dispatch(queue, both, "A2", "Ana")
    before = {p: p.read_bytes() for p in tmp_path.iterdir()}

    def run(*args):
        return subprocess.run(
            [
                sys.executable,
                Path(__file__).with_name("compare_backups.py"),
                queue,
                *args,
            ],
            capture_output=True,
            text=True,
        )

    forks = json.loads(run(left, right, "--archives", first, second).stdout)
    assert not forks["all_archived_actions_observed_in"]
    assert [c["observed"] for c in forks["copies"]] == [["A1"], ["A2"]]
    assert forks["approvals_without_archive"] == ["A3"]
    report = json.loads(run(left, both, "--archives", first, second).stdout)
    assert report["all_archived_actions_observed_in"] == [str(both)]
    assert not report["action_authorized"]
    assert "duplicate action" in run(left, "--archives", first, first).stderr
    assert before == {p: p.read_bytes() for p in tmp_path.iterdir()}


def test_changed_request_before_dispatch(tmp_path, monkeypatch):
    import capture
    import pytest
    import sqlite3

    queue, dest, archive = (
        tmp_path / name for name in ("queue", "dest", "issuer.json")
    )
    Store(dest).initialize(build_starter_register("probe"))
    initial = dest.read_bytes()
    issue(
        queue,
        "A1",
        transition_id="TR-001",
        responsibility_id="INIT-001",
        expected_state="proposed",
        resulting_state="proposed",
        reason="review",
        evidence="record",
        authority="Ana",
    )

    def replace_request(*args, **kwargs):
        with sqlite3.connect(queue) as db:
            db.execute(
                "UPDATE approvals SET request=replace(request,'review','changed')"
            )
        return dispatch(*args, **kwargs)

    monkeypatch.setattr(capture, "dispatch", replace_request)
    with pytest.raises(ValueError, match="changed"):
        capture.dispatch_and_record(queue, dest, "A1", "TR-001", "Ana", archive)
    assert dest.read_bytes() == initial
