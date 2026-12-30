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
    Path("deep.py").write_text("def deep(): return 0")
    overloaded = Path("overloaded.py")
    overloaded.write_text(
        "from typing import overload\n@overload\ndef read(*, mode=True): ...\n"
        "@overload\ndef read(a): ...\ndef read(*args, **kwargs): pass"
    )
    git("add", ".")
    git("commit", "-qm", "base")
    api.write_text(
        "raise RuntimeError\ndef do():pass\ndef sample(a,unused=False,*,lazy=False):return iter(a) if lazy else a"
    )
    Path("consumer.py").write_text("sample([],lazy=True)\ndo()")
    overloaded.write_text("def read(*, mode=True): return mode")
    Path("deep.py").write_text("def deep(x=" + "1+" * 5000 + "1): return x")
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
    assert report["skipped"] == ["broken.py", "deep.py"]
    assert not scan("HEAD")["leads"]
