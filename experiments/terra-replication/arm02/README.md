# Revision evidence finder

A read-only, offline literal search for passages worth reviewing when considering a story revision. Output is JSON, noncanonical, and includes relative paths, line numbers, exact lines, matched terms and SHA-256 source fingerprints. This is an evidence locator, not a semantic impact analysis: aliases, paraphrases, causal effects and intentional ambiguity can be missed. A match is not proof of a narrative dependency.

Requires Python 3.9+; standard library only. Run:

```sh
python main.py /path/to/story --term beacon --term 'Mara'
python -m unittest check -v
```

It recursively reads UTF-8 Markdown and YAML, skipping hidden paths, symlinks, `reasoning`, `reconciliation`, and `proposals`; it does not decide which other files are accepted canon. Review source authority manually. Files are never modified. Errors are included in the report and cause exit status 1; no matches returns 0 and does not establish absence of impact. Report fingerprints support later manual freshness checks, but this tool does not perform stale-source validation or apply revisions.

## Development iterations

1. Scoped the extension to source-linked evidence instead of claiming automated semantic consequence detection; the fixture contains scene realization YAML and expression Markdown.
2. Added deterministic path ordering, matching line numbers and per-file hashes; excluded known derived/proposal directories and symlinks to limit misleading evidence.
3. Added visible read errors and nonzero status to avoid silently presenting an incomplete scan as complete; tested empty searches and no-match language.
