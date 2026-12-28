# Offline scene evidence inventory

A read-only source inventory for Auteur-style `chapter_*/scene_*/realization.yaml` layouts. Outputs JSON with each scene's declared YAML mapping, relative path and SHA-256, plus expression path, hash and size when present. Hashes permit later version comparison; the tool does not persist a baseline or decide freshness. It makes no creative judgments or completeness claims. Other layouts and accepted-state semantics are not inferred. Malformed YAML or a symlink resolving outside the story is skipped with a warning. It writes only to standard output and standard error.

Requires Python 3.9+ and PyYAML:

```sh
python main.py /path/to/story > inventory.json
python -m unittest check -v
```

Redirect output outside the story directory to preserve the source. Exit 2 indicates an invalid root; scene-level warnings appear in JSON and do not cause a nonzero exit.

## Development iterations

1. The example's first scene declares `events`, while chapter 2 declares `participants` and `outcome`. Preserve the mapping as supplied instead of assuming one schema.
2. Added content hashes for comparison after edits, and kept expression content out of output while retaining its source and hash.
3. Added malformed-input and external-symlink handling and tests so a partial inventory is visibly qualified and cannot read a linked file outside the project.

This standalone probe is not integrated with Auteur's acceptance, revision, freshness or authoring interfaces. A richer revision assistant would need source-bound interpretations and author decisions; this inventory cannot infer consequence or creative significance.
