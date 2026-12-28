# Story revision review

Compare two local story snapshots before and after an edit. The JSON shows every changed Markdown/YAML file with before and after lines and source hashes, even when the search term disappeared. It then presents the complete text of later numbered scene expression and realization files as a review queue, including files without a keyword hit. Finally it lists literal matches in the after snapshot. Review the change, then ask whether each later scene still makes sense; a queued scene is a prompt for judgment, not a detected contradiction.

```sh
python main.py /path/to/before /path/to/after --term ledger
python -m unittest check -v
```

Python 3.9+; standard library only. Inputs are directories, read-only. Obtain two snapshots before running. Output goes to stdout and contains story text: redirect only to a safe location. Paths are relative; lines are one-based. Hashes identify the exact source bytes used. Exit 0 means files encountered were read, 1 means partial results with warnings, and 2 means invalid arguments. No matches or no changes do not establish absence of consequences.

Scope: recursively read UTF-8 `.md`, `.yaml`, `.yml`, excluding hidden paths, symlink files, and `reasoning`, `reconciliation`, `proposals`. The review queue starts after the earliest changed `chapter_NUMBER/scene_NUMBER/expression.md` or `realization.yaml`, using numeric chapter/scene order. If no changed file has that structure, no later-scene queue can be inferred; inspect changes and other relevant files manually. Earlier scenes, same-scene companion files, cross-story references, renamed scenes, semantic relationships, and authority/canon are not inferred. Changes elsewhere are still shown. This is a review aid, not a dependency graph or completeness guarantee.
