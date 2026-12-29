# Passage anchors

Optionally attach an exact passage with `python3 tool.py note book_v001.md chapter_05 'Review Inez observing the bird' --anchor 'Inez watched from her place against the wall.' --state exercise_anchor.json`. The passage must occur exactly once in the selected chapter when captured. `python3 tool.py board book_v002.md --state exercise_anchor.json --all` reports whether it remains present, is missing, or occurs multiple times, alongside the existing chapter-change status. Older unanchored notes still work; resolve as before.

Evidence: `exercise_anchor.json` records two real notes. The bird-return anchor remains present in v002 even though chapter 05 changed; Inez's original sentence is missing after revision. The second note was resolved and appears with `--all`. A non-unique anchor (`bird`) was rejected. Python compilation passed.

An exact match cannot follow rewording or movement to another chapter, and absence does not prove the concern is resolved. Anchor text is stored in the state file.
