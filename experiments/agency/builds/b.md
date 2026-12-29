# Revision companion

Run `python3 tool.py compare book_v001.md book_v002.md --summary` for the whole book; omit `--summary` for changed chapter diffs, or add `--chapter chapter_05` to focus. Record an intention with `python3 tool.py note book_v001.md chapter_05 "Check the two birds remain distinct"`; revisit via `python3 tool.py board book_v002.md`, then `python3 tool.py resolve 1`. Notes persist in `revision_notes.json`; use `--state PATH` to keep separate projects. `exercise_notes.json` contains a real example.

Evidence: chapters 01–04 are unchanged and chapter 05 changed. Its diff exposes the new distinction between the earlier notched bird and the uncut one. A note captured on v001 correctly reports changed chapter text on v002. As a rival, raw file diff catches metadata too: a metadata-only revision triggers raw diff but this tool reports unchanged prose, which is better for reviewing prose.

Strongest counterexample: chapter reordering is not reported, nor are separators or text outside chapter markers. Chapter-level staleness also cannot say whether a note's specific concern was addressed. Next uncertainty: whether authors need anchored passages or a book-level continuity ledger more than simple chapter notes.
