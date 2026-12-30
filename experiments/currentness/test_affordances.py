import subprocess
from pathlib import Path

from affordances import scan


def test_generic(tmp_path, monkeypatch):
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
    api = Path("api.py")
    api.write_text("from old import do\ndef sample(a):return a")
    git("add", ".")
    git("commit", "-qm", "base")
    api.write_text(
        "raise RuntimeError\ndef do():pass\ndef sample(a,unused=False,*,lazy=False):return iter(a) if lazy else a"
    )
    Path("consumer.py").write_text("sample([],lazy=True)\ndo()")
    Path("broken.py").write_text("def (")
    git("add", ".")
    git("commit", "-qm", "change")
    api.write_text("")
    report = scan("HEAD~")
    (lead,) = report["leads"]
    assert lead["parameter"] == "lazy" and lead["possible_examples"] == [
        ["consumer.py", 1]
    ]
    assert report["new_definitions"][0]["prior_import_name"]
    assert report["skipped"] == ["broken.py"]
    assert not scan("HEAD")["leads"]
