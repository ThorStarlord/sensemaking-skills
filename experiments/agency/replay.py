"""Exercise real frozen builds on author-supplied copies. No manuscript output is persisted."""

from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from cases import create
from restore import restore
from review import review


def replay(auteur, root):
    inputs = root / "book"
    create(auteur, inputs)
    prior = inputs / "book_v001.md"
    current = inputs / "book_v002.md"
    for key in "abcdefgh":
        folder = root / key
        script = restore(key, folder)

        def run(*args):
            return subprocess.check_output(
                [sys.executable, script, *args], cwd=folder, text=True, timeout=15
            )

        if key == "a":
            run("init", prior)
            run("add-version", current)
            result = run("diff", "chapter_05")
        elif key == "c":
            run(prior, "add", "Which bird?", "notch", "uncut")
            result = run(current)
        else:
            result = run("compare", prior, current)
            extra = {
                "g": ["--also", "chapter_05"],
                "h": ["--also", "chapter_05"],
                "f": ["--watch", "notch", "--watch", "uncut"],
            }.get(key, [])
            run("note", prior, "chapter_01", "Which bird?", *extra)
            board = run("board", current, *(["--evidence"] if key == "f" else []))
            print(key, board.splitlines()[0][:120])
            if key in ("g", "h"):
                if "linked chapter_05: text changed since note" not in board:
                    raise AssertionError(board)
            if key == "f":
                run("note", current, "chapter_01", "Which bird?", *extra)
                late = run("board", inputs / "late.md", "--evidence")
                if (
                    "Book matches for notch | uncut: unchanged" not in late
                    or "same old cutout" in late
                ):
                    raise AssertionError(late)
                print("F missed the late edit as predicted")
        if "notched wing" not in result:
            raise AssertionError(key)
    for context in ("minimal", "openings", "full"):
        packet = "\n".join(
            review(
                inputs / "alternative.md",
                inputs / "j.md",
                "Which bird?",
                ["notch", "uncut"],
                context,
            )
        )
        if ("looked at the crease" in packet) != (context == "full"):
            raise AssertionError("wrong context")
        if ("chapter_04 The next afternoon" in packet) != (context != "minimal"):
            raise AssertionError("missing timeline")
    for case in [
        "wording",
        "identity",
        "implicit",
        "alternative",
        "late",
        "refined",
        "corrected",
    ]:
        draft = inputs / f"{case}.md"
        output = "\n".join(review(current, draft, "Which bird?", ["notch", "uncut"]))
        if "chapter_03:" not in output or "current/chapter_05" not in output:
            raise AssertionError(case)
        if case == "late" and "same old cutout" not in output:
            raise AssertionError("hidden contradiction omitted")
        print(case, len(output.splitlines()), "lines")


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        replay(Path(sys.argv[1]).resolve(), Path(folder))
