# Revision evidence finder

A read-only offline prototype for finding literal leads in Auteur's canonical example layout. It searches `chapter_*/scene_*/expression.md` and `realization.yaml`, returns deterministic JSON with relative paths, one-based line numbers and excerpts, and flags malformed YAML or unreadable files. Search is case-insensitive literal substring matching. Matches are not proof of an impact or canon, and absence of a match is not evidence that a consequence is absent. Blueprint, identity, other layouts, semantic relationships, source fingerprints, and author acceptance are outside this prototype. Nothing is written to the story.

Requires Python 3 and PyYAML (`python -m pip install PyYAML`).

```
python main.py /path/to/story --term beacon
python -m unittest check -v
```

Exit 0 indicates the selected files were read and parsed, including when no files or matches were found; inspect `files_discovered`. Exit 1 indicates partial results with warnings, exit 2 invalid CLI/input. Treat excerpts as potentially sensitive local story text.
