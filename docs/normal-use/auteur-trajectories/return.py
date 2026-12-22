"""Run with Auteur src on PYTHONPATH. Uses a temporary book only."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from auteur.beginner.continuation import build_contextual_chapter_plan


def revisit(root):
    for n in range(1, 13):
        chapter = root / "chapters" / f"{n:02d}"
        chapter.mkdir(parents=True)
        if n < 12:
            (chapter / "final.md").write_text(f"Accepted {n}", encoding="utf-8")
    (chapter / "outline.yaml").write_text(
        "chapter_index: 12\nchapter_summary: Return to the observatory\n", encoding="utf-8"
    )
    source = root / "bible.json"
    events = [
        {"chapter_index": 1, "summary": "Observatory", "deltas": {"access": "granted"}},
        {"chapter_index": 5, "summary": "Eviction", "deltas": {"access": "revoked"}},
        {"chapter_index": 12, "summary": "Appeal", "deltas": {"access": "granted"}},
    ]
    for expected in ("revoked", "restored"):
        if expected == "restored":
            events.insert(2, {"chapter_index": 6, "summary": "Verdict",
                              "deltas": {"access": expected}})
        source.write_text(json.dumps({"events": events}), encoding="utf-8")
        before = source.read_bytes()
        state = build_contextual_chapter_plan(root, 12).context["realized_state"]
        print(expected, state.get("access"), "source unchanged", source.read_bytes() == before)


if __name__ == "__main__":
    with TemporaryDirectory() as folder:
        revisit(Path(folder))
