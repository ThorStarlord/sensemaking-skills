# Evidence continuity for reused indexes and the coverage contract (2026-12-04)

Branch `claude/evidence-continuity-20261204`, from `origin/main` `d89d9aaf`. Commits: `dad3118b` (the change) and the review-fix commit that follows it. Unit tests were not added. The five owner-authorized regression cases in `tests/test_revisit_coverage_integrity.py` were run before and after the review fixes; all pass.

## Problem

A reused workspace index reported `build_source: null` and nothing about how its snapshot was acquired, so a later reader could not tell a stored snapshot from a current acquisition. Separately, the sweep, focused and committed-review coverage labels mixed structured-reference scope with whole-condition disclosure.

## Change

- **Provenance.** `build_source_at_store` records the acquisition at first store, outside the content digest, so cache identity does not depend on acquisition path. Output carries `stored_build_source`, `build_provenance` (`CURRENT_ACQUISITION` for a build, `STORED_STATEMENT` for a reuse, `NOT_RECORDED` for a legacy or unrecognised value) and `build_provenance_note`. A reuse never reports a new acquisition. `--refresh` records a statement for a legacy cache.
- **Coverage contract.** `coverage_status` is structured-reference scope; `condition_coverage` discloses the whole condition; `semantic_satisfaction` is always `NOT_ASSESSED`. Details are in the [sweep coverage note](2026-12-04-sweep-coverage-integrity.md#coverage-contract-evidence-continuity-change).
- **Parser.** A reference beyond the eight-reference cap is an unparsed token, not truncation of a valid token. A non-object knowledge claim record raises `ValueError`.
- **Method context** validates the question and the source paths before any index is built.
- **Patch rehearsal.** `review_index_reused` tracks the index state it reports. It was hard-coded `true`.

## Real-path evidence

Runs used the committed revisions and scratch index directories. The worktree was dirty, so `HEAD` reads took the committed object view.

| Case | Result |
|---|---|
| Fresh build at `d89d9aaf` | `CURRENT_ACQUISITION`; `build_source` and `stored_build_source` both `committed_object_view`; note present |
| Reuse of that cache | `STORED_STATEMENT`; `build_source` null; `index_state` reused |
| Pre-change cache (no column) reused | `NOT_RECORDED`; no error |
| `--refresh` on a copy of the pre-change cache | `CURRENT_ACQUISITION`; label written; the next reuse reports `STORED_STATEMENT` |
| Content digest, pre-change vs new code, same commit | equal |
| Stored label set to `bogus` | reuse reports `NOT_RECORDED` |
| Claim text tampered | refused with an integrity error; `--refresh` rebuilt it and the tampered text was gone |
| Digest set to zeros | refused with a conflicting-content error; not served |
| Build at past commit `c804d06c` | `CURRENT_ACQUISITION`; `committed_object_view` |
| Method context, empty question | refused by validation; no index directory created |
| Method context, absolute path | refused with the path message; no index directory created |
| Method context, valid path | builds the index |
| Patch rehearsal, `origin/main` vs this change | same values; the review index is not persisted (`index_path` null) on either, so it is built each run |

## Review

A fresh, read-only adversarial reviewer examined the change. Dispositions:

| Finding | Disposition |
|---|---|
| Sweep entries with complete structured references and prose now read `COMPLETE_FOR_STRUCTURED_REFS`, where the first correction read `PARTIAL` | Intended by the coverage correction. Disclosed here and in the sweep note. Not reverted. |
| Provenance absent from the in-payload limits | Fixed: `build_provenance_note` on every payload that carries provenance |
| `review_index_reused` hard-coded `true` | Fixed. In the runs here the value is unchanged, because the possibility index was reused each time |
| Source-path refusal came after the index was built, so the comment was wrong | Fixed: the reader's syntax check moved before index work; the reader's refusal still applies |
| Concurrent first store: a second operation reports `CURRENT_ACQUISITION` with its own `build_source` | Not changed. The existence check runs outside the write transaction on `origin/main` too. Recorded as a limit |
| Pre-change binary cannot store into an upgraded cache | Not changed. The insert fails loudly. No schema-version bump, to avoid forcing a rebuild of every cache |
| Knowledge record rewritten in the same commit | Kept. It is the attribution correction; it needs review at PR time |

## Attribution correction

The 107 KB and "4 of 12" figures recorded for `conseq:goal-family-construction-bridge-value` measure the possibility-ecology projection (`semantic workspace-query --operation possibility-ecology` at `c804d06c`): 107,566 bytes, 12 relationships, 4 omitted, `coverage_complete` false, `truncated` true. The Campaign capability-outcome bridge was not run. The knowledge record now says so.

## Campaign capability-outcome bridge

Not exercised. Ordinary working context covers most of the commitments the bridge would check. The bridge adds mechanical checks: required routes with reviewed components, capability-set alignment, source-reference presence and staleness caveats. Running it on a real Campaign changes that Campaign's state, so that needs owner authorisation. No Campaign was created.

## Method episode

Disposition `adapt` against `lesson:conditional-method-2026-12-04-evidence-identity-adaptation`. The lesson's split holds here: the digest identifies the bytes and excludes the acquisition mechanism, and the mechanism's record sits beside the snapshot. The proposal is `UNREVIEWED_DRAFT`, and `method_learning_demonstrated` is false.

## Limits

- Regression cases: five run under the owner's narrow exception, all passing after the review fixes. No other test was added or run.
- The clean active-checkout acquisition path was not exercised, because the worktree was dirty.
- Reuse under concurrency and the rollback read path were not executed.
- Patch rehearsal reacquires its review view on every run, because that index is not persisted. That is `origin/main` behaviour and is not changed here.
