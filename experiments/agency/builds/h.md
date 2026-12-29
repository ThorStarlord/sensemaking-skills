# Cross-chapter revision notes

Recommendation: keep v002's explicit distinction between the notched bird made to meet the branch and the uncut bird in chapter 05. Chapter 01 establishes the former as a shadow experiment; chapter 05 shifts to a wing opening on its own. The added distinction makes that transition legible. Consider whether “again” in Tomas's stated goal implies an earlier opening the reader has actually seen.

Use `python3 tool.py note book_v001.md chapter_01 'Track the bird experiments across chapters' --also chapter_05 --state notes.json`; repeat `--also` for other chapters. `board book_v002.md --state notes.json` reports each linked chapter's freshness under one concern; `resolve` closes the whole concern. Existing notes and primary passage anchors remain compatible.

Exercise: the same linked note reports both chapters unchanged in v001, but chapter 05 changed in v002 while chapter 01 and its anchor remain unchanged. An anchor alone misses that cross-chapter change; links alone cannot identify which passage changed. Unknown chapters are rejected. Strongest counterexample: a linked chapter can change irrelevantly, so review its diff; a single anchor cannot track passages in all linked chapters.
