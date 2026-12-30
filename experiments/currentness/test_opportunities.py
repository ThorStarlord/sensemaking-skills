import subprocess
from pathlib import Path

from opportunities import scan


def test_range_only(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def git(*args):
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=trial",
                "-c",
                "user.email=trial@example.invalid",
                *args,
            ],
            check=True,
        )

    git("init", "-q")
    file = Path("sdk/playtest.ts")
    file.parent.mkdir()
    file.write_text("export function offerPlaytestSnapshot() {}")
    git("add", ".")
    git("commit", "-qm", "base")
    file.write_text(
        "export function offerPlaytestSnapshot() {if (closed) return; closed = true;}"
    )
    for name in ["first", "second"]:
        Path(name + ".test.ts").write_text("__OHMYGAME_PLAYTEST__")
    git("add", ".")
    git("commit", "-qm", "guard")
    (item,) = scan("HEAD^")
    assert item["tests"] == ["first.test.ts", "second.test.ts"]
    assert not list(scan("HEAD"))


def test_last_sdk_piece_can_arrive_outside_api(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    def git(*args):
        subprocess.run(
            [
                "git",
                "-c",
                "user.name=trial",
                "-c",
                "user.email=trial@example.org",
                *args,
            ],
            check=True,
        )

    git("init", "-q")
    sdk = Path("src/deepseek_harness")
    sdk.mkdir(parents=True)
    (sdk / "api.py").write_text("class Session:\n def run(self,action_id): pass")
    (sdk / "client.py").write_text(
        "class HarnessClient:\n def session_prompt(self,idempotency_key): pass"
    )
    Path("test_prompt.py").write_text("# load_checkpoint")
    git("add", ".")
    git("commit", "-qm", "base")
    (sdk / "continuity.py").write_text("class SessionCheckpoint:\n action_id: str")
    git("add", ".")
    git("commit", "-qm", "checkpoint")
    (item,) = scan("HEAD^")
    assert "SessionCheckpoint.action_id" in item["draft"]
