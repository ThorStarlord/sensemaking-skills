"""Behavioral checks for the offline author experience and archived variants."""

from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / "experiments/agency"


def chapter(key, body):
    return f"<!-- auteur:chapter id={key} expression_revision=1 -->\n{body}\n<!-- auteur:end-chapter id={key} -->\n"


def test_full_review_survives_lost_terms(tmp_path):
    old = tmp_path / "old.md"
    new = tmp_path / "new.md"
    question = tmp_path / "concern.txt"
    question.write_text("Did she return it?\nlantern\n")
    first = chapter("first", "She borrowed his lantern.")
    last = chapter("last", "She opened her hand.")
    old.write_text(first + last)
    new.write_text(first + chapter("last", "She kept it."))
    cmd = [sys.executable, str(LAB / "review.py"), str(old), str(new), str(question)]
    result = subprocess.check_output(cmd, text=True)
    assert "first:1 She borrowed" in result
    assert "+She kept it." in result
    assert "-She opened her hand." in result
    assert old.read_text() == first + last
    new.write_text(last + first)
    assert "Order or membership" in subprocess.check_output(cmd, text=True)
    new.write_text(first + first)
    assert subprocess.run(cmd, capture_output=True).returncode != 0


@pytest.mark.parametrize("key", list("abcdefgh"))
def test_archived_builds_can_be_recovered(tmp_path, key):
    folder = tmp_path / "build"
    subprocess.run(
        [sys.executable, str(LAB / "restore.py"), key, str(folder)],
        cwd=tmp_path,
        check=True,
    )
    subprocess.run(
        [sys.executable, str(folder / "tool.py"), "--help"],
        cwd=folder,
        check=True,
        capture_output=True,
        timeout=15,
    )


def test_context_recovers_two_independent_premises(tmp_path):
    prior = tmp_path / "prior.md"
    current = tmp_path / "current.md"
    question = tmp_path / "question.txt"
    question.write_text("Is the callback supported?\nboat\n")
    earlier = chapter("A", "She tied the boat.\n\nShe examined the knot.")
    middle = chapter("B", "One week later she came home.")
    prior.write_text(earlier + middle + chapter("C", "She remembered."))
    current.write_text(
        earlier + middle + chapter("C", "She remembered yesterday's knot.")
    )

    def packet(context):
        return subprocess.check_output(
            [
                sys.executable,
                str(LAB / "review.py"),
                str(prior),
                str(current),
                str(question),
                "--context",
                context,
            ],
            text=True,
        )

    short, medium, full = map(packet, ["minimal", "openings", "full"])
    assert "One week later" not in short and "examined" not in short
    assert "One week later" in medium and "examined" not in medium
    assert "One week later" in full and "examined" in full
    assert all("+She remembered yesterday" in view for view in (short, medium, full))


def test_interlude_moved_across_chapter_is_visible(tmp_path):
    a, b = chapter("A", "Early"), chapter("B", "Later")
    old, new, intent = [tmp_path / name for name in ("old", "new", "intent")]
    old.write_text(a + "Meanwhile\n" + b)
    new.write_text(a + b + "Meanwhile\n")
    intent.write_text("What moved?\nEarly\n")
    output = subprocess.check_output(
        [sys.executable, str(LAB / "review.py"), str(old), str(new), str(intent)],
        text=True,
    )
    assert "-Meanwhile" in output and "+Meanwhile" in output


def test_replay_rejects_wrong_repair(tmp_path):
    import runpy

    check = runpy.run_path(str(LAB / "cases.py"))["check_repair"]
    before = "id=chapter_05 expression_revision=2\nthe crease he had examined yesterday"
    after = "id=chapter_05 expression_revision=3\nthe crease"
    check(before, after)
    for invalid in (
        before,
        after.replace("crease", "notch"),
        after.replace("=3", "=2"),
    ):
        with pytest.raises(ValueError):
            check(before, invalid)
