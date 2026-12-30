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
