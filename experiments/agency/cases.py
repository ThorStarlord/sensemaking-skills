"""Materialize private book copies for the trial. Never edit the input."""

from pathlib import Path
import sys
import subprocess

SOURCE = (
    "docs/qualification-evidence/m7-book7-authoring-journey-20261217/book/expression"
)
ORIGINAL = "This one had no cut edge."
CASES = {
    "wording": "This one had no cut edges.",
    "identity": "This was the same bird, its wing still bearing the notch.",
    "implicit": "He had kept the same one all along.",
}


def check_repair(before, after):
    """The repair must retain the gesture, remove its date and advance revision."""
    dated = "the crease he had examined yesterday"
    marker = "id=chapter_05 expression_revision="
    if before.count(dated) != 1 or before.count(marker + "2") != 1:
        raise ValueError("unexpected source for the timeline repair")
    prefix, suffix = before.split(dated)
    if after != (prefix + "the crease" + suffix).replace(marker + "2", marker + "3"):
        raise ValueError("unexpected timeline repair")


def create(auteur, dest):
    dest.mkdir()
    for name in ("book_v001.md", "book_v002.md"):
        text = (auteur / SOURCE / name).read_text(encoding="utf8")
        (dest / name).write_text(text, encoding="utf8")
    if text.count(ORIGINAL) != 1:
        raise ValueError("unexpected manuscript")
    opening = text.split("expression_revision=2 -->\n")[-1].split("\n")[0]
    if ORIGINAL not in opening:
        raise ValueError("unexpected chapter opening")
    alternative = (
        "The following afternoon, Tomas laid two birds on the common room table. "
        "He set the one with the notched wing on the windowsill. "
        "On the other, he pressed one wing inward until it lay against the body."
    )
    revised = text.replace(opening, alternative).replace(
        "to open again without", "to open without"
    )
    (dest / "alternative.md").write_text(revised, encoding="utf8")
    refined = revised.replace(
        "On the other, he pressed", "He left the other whole. He pressed"
    )
    (dest / "refined.md").write_text(refined, encoding="utf8")
    late = text.replace(
        "It stayed shut.", "It stayed shut. Inez recognized the same old cutout."
    )
    if late == text:
        raise ValueError("missing test passage")
    (dest / "late.md").write_text(late, encoding="utf8")
    for key in ("i", "j"):
        folder = dest / key
        folder.mkdir()
        copy = folder / "alternative.md"
        copy.write_bytes(revised.encode())
        patch = Path(__file__).resolve().parent / "builds" / f"{key}.patch"
        subprocess.run(
            ["git", "apply", "--no-index", "--unidiff-zero", str(patch)],
            cwd=folder,
            check=True,
        )
        copy.rename(dest / f"{key}.md")
        folder.rmdir()
    corrected = (
        (dest / "j.md")
        .read_text(encoding="utf8")
        .replace("the crease he had examined yesterday", "the crease")
        .replace(
            "id=chapter_05 expression_revision=2", "id=chapter_05 expression_revision=3"
        )
    )
    check_repair((dest / "j.md").read_text(encoding="utf8"), corrected)
    (dest / "corrected.md").write_text(corrected, encoding="utf8")
    for case, line in CASES.items():
        (dest / f"{case}.md").write_text(text.replace(ORIGINAL, line), encoding="utf8")


if __name__ == "__main__":
    create(Path(sys.argv[1]), Path(sys.argv[2]))
