# Pre-commit revisit sweep: coverage integrity and experiential boundaries (2026-12-04)

Code: the coverage correction on `claude/experience-mission-20261204`, based on `origin/main` at `c804d06c`. Predecessor: [PR 1239](https://github.com/ThorStarlord/sensemaking-skills/pull/1239) (`5a35e625`), reconciled by [PR 1240](https://github.com/ThorStarlord/sensemaking-skills/pull/1240) (`c804d06c`).

> Status: the prose rule in "What changed" and the "Real-path evidence" table describe the first correction. The evidence-continuity change superseded the prose rule; see [Coverage contract](#coverage-contract-evidence-continuity-change). The 2026-12-03 note's reason ("PARTIAL on every run because of prose") is superseded in the same way: the aggregate on the current store stays PARTIAL because seven opportunities carry no explicit reference.

## What was wrong

Two defects in the sweep introduced by PR 1239, both confirmed from source and from the real CLI on the same patch with old and new code.

1. **Aggregate could read complete beside a partial opportunity.** The aggregate was PARTIAL only for NOT_ASSESSED assessments, prose, or unconditioned opportunities. An opportunity that FIRED while carrying an unassessed or unparsed structured reference was not counted, so a store whose conditions carried no prose could report `COMPLETE_FOR_STRUCTURED_REFS` next to an unassessed reference. The current store is masked: all 34 conditions carry prose, so the defect is latent, not observed in output.
2. **Individual labels contradicted the code's own comment.** The sweep's FIRED entries reused the focus label, so a prose-bearing condition was printed `COMPLETE_FOR_STRUCTURED_REFS`. The code comment said the sweep deliberately does not do that. Observed in the pre-correction output: all five FIRED entries carried `COMPLETE_FOR_STRUCTURED_REFS` while the aggregate was PARTIAL.

## What changed

- *Superseded for prose by the evidence-continuity change.* `coverage_status` is structured-reference scope only: an opportunity is PARTIAL when it has no explicit reference, an unassessed reference or an unparsed token, and prose never sets it. The aggregate is PARTIAL when any opportunity, including one that fired, is partial, or when any condition is unconditioned.
- `structured_boundaries` lists every opportunity with no explicit reference, an unassessed reference, or an unparsed token, with its own reasons. An opportunity whose references were all assessed but whose prose remains is not listed; `with_unstructured_text` carries it.
- The counter `with_unassessed_structured_refs` is renamed `with_structured_boundary`, because it also counts opportunities with no reference at all.
- Shared parser hardening in `possibility_revisit.py`: a `#` inside a `file:` reference is now unparsed rather than a path. Previously `file:src/a.py#helper` compared a non-existent path and produced a confident NO_MATCH. No revisit condition in the store or in the git history of `.sensemaking/knowledge` contains such a reference.
- Shared claim enumeration: a knowledge pack whose root is not a JSON object, or whose `claims` value is not a list, now raises a `ValueError` instead of enumerating as zero claims or failing with an unrelated exception. The history scan found no such blob (288 unique blobs, 301 commits touching the directory).
- The focused path (`_possibility_revisit_context`) and the committed review keep the same `coverage_status` rule. For a prose-bearing condition with complete structured references the label is `COMPLETE_FOR_STRUCTURED_REFS`, and the new `condition_coverage` field reports `UNINTERPRETED_TEXT_REMAINS`.

## Real-path evidence (not a test suite)

Committed base `origin/main` in both runs. The "before" run applied the `patch_rehearsal.py` change only; the "after" run applies the final diff, which also touches `possibility_revisit.py`. The FIRED-count change from 5 to 6 is therefore attributable to the second file, not to the sweep correction.

| | before | after |
|---|---|---|
| aggregate `coverage_status` | PARTIAL | PARTIAL |
| FIRED entries' `coverage_status` | COMPLETE_FOR_STRUCTURED_REFS x5 | PARTIAL x6 |
| `structured_boundaries` | (absent) | 8 entries |

The real store currently shows the aggregate unchanged because prose masks it. The new boundary list is where the difference is visible. The 8 boundaries are:

- 7 opportunities with no explicit reference, all prose-only: `assumption-aware-opportunity-ecology`, `assumption-contrast-inquiry`, `capability-learning-analysis`, `cross-product-transfer`, `goal-family-construction-bridge`, `possibilities-projected-from-analyses`, `repository-local-prospective-decision-memory`.
- 1 claim reference that is not assessed in memory: `domain-general-sensemaking` (`goal:domain-general-cognitive-development`).

The sweep also fired `experiential-revisit-event-observation` (6 FIRED in total, up from 5). Its revisit condition names `possibility_revisit.py`, which this change edits. It fired on the file's bytes. It did not fire because any experiential event occurred, and the condition itself is not met. See the distinction below.

Committed-review regression: `workspace-review-context --base-ref 5a35e625 --ref c804d06c --include-candidates` produced output identical between the old code (origin/main) and the new code, apart from the index path and `workspace_context.untracked_count` (1 for the new run because this unstaged note existed in the worktree; 0 for the old run). Both runs built the index with `build_source: committed_object_view` at the exact revision; a fresh `--refresh` rebuild in a scratch directory confirmed the same provenance for the new code.

## Verification and review actions

- **Adversarial review (fresh subagent, skill `adversarial-review`).** It found the prose-only boundary gap, the silent truncation of unparsed references, the `file:` plus `#` misparse, and the silent empty enumeration. All four are addressed. It also noted that the `with_unassessed_structured_refs` name over-counted, and that the 9th distinct valid reference is moved into unparsed (the parser's cap is `_MAX_REFS = 8`). The cap is pre-existing and shared with the committed review, so it is recorded here and not changed.
- **Verification plan versus an unprompted fresh agent.** The repository's `semantic verification-plan` for `_revisit_sweep_context` proposed one file-level candidate, `tests/test_console_output_ascii_only.py`, from an authored ASCII guard, with no direct test function, no guard scenario, and execution NOT_RUN. A fresh agent asked the same question without the plan named the JSON-contract tests (`tests/test_cli_json_contract.py`, `tests/test_semantic_cli.py`), the hosted re-entry workflow that checks only the committed path, the `prospective_contrast.py` consumer of the focused output, and the counter name. Neither set contained the other. The plan's contribution was the ASCII obligation; the agent's was the consumers.
- **Reconciliation with the plan (fresh agent given the plan after forming its own set).** The agent adopted the plan's `direct_test_functions: 0` and `guard_scenarios: 0` findings for `_revisit_sweep_context`. It rejected the plan's only file candidate: `tests/test_console_output_ascii_only.py` AST-scans `print()` literals for non-ASCII, and this diff adds no `print()`, so that guard cannot discriminate the change. The plan's authored verification record was already covered by the agent's own set. The plan never targeted `possibility_revisit.py`, which is where the agent found the two shared-parser effects below. It also found that a non-list `claims` value would have failed with a non-`ValueError` exception; that is now raised as a `ValueError`. Net: the plan contributed the negative result that no direct test exists; the source reading contributed the consumers and the shared-parser effects. The agent ran no tests.
- **Committed-review verdict change.** A `file:...#...` condition in the committed review previously reached a path comparison and could produce NO_MATCH. It now reports NOT_ASSESSED with an UNPARSED_REFERENCE reason. No revisit condition in the current store or in the history of `.sensemaking/knowledge` contains such a reference, so no current verdict changes.
- **Repository has no direct test for the sweep.** `git grep` finds no test under `tests/` naming `include_revisit_sweep`, `candidate_revisit_sweep` or `_revisit_sweep_context`. The owner's construction rule forbids adding one locally in this phase. Recorded as an open owner-visible limitation, not fixed here.

## Distinctions this observation fixes

- **File-reference concentration is not measured relevance.** `src/sensemaking_skills/patch_rehearsal.py` is named by 5 of 34 conditions, and 8 of 22 named files are named by two or more opportunities. That is a count of where prompts can come from. No record shows whether any prompt changed a decision, so measured notification relevance is zero observations.
- **A structured prompt is not satisfaction of an experiential condition.** The successor opportunity fired here on a file change. Its experiential condition ("a later real revisit reads an experiential event record") was not touched by this change and is not satisfied by a FIRED entry.
- **Historical counts.** PR 1238's commit message said "15 of 41". The correct denominator is 33 opportunities with a condition at that time; the zero-reference count went 15 to 7 within those 33. The current store has 42 opportunities, 34 with a condition, 7 prose-only without a reference, and 1 claim reference.

## Coverage contract (evidence-continuity change)

- `coverage_status` is structured-reference scope. It is `COMPLETE_FOR_STRUCTURED_REFS` only when every opportunity's references are explicit, assessed and parsed. It is `PARTIAL` when an opportunity, including one that fired, has no explicit reference, an unassessed reference, an unparsed token, or a reference beyond the 8-reference limit (`_MAX_REFS`). Prose never sets it.
- `condition_coverage` discloses the whole condition: `STRUCTURED_REFERENCES_INCOMPLETE` when structured references are incomplete; otherwise `UNINTERPRETED_TEXT_REMAINS` when prose beside complete references was not interpreted; otherwise `COMPLETE`.
- `semantic_satisfaction` is always `NOT_ASSESSED`. No reference firing establishes that a condition is satisfied.
- The focused path, the sweep and the committed review use the same two functions (`structured_coverage_status`, `condition_coverage_status`). `prospective_contrast` passes `condition_coverage` through as `revisit_condition_coverage`.
- Regression cases: `tests/test_revisit_coverage_integrity.py`, five cases under the owner-authorized narrow exception. Four of the five fail on the pre-change code, and all five pass on the new code.

## Possibility-ecology projection measurement (evidence-continuity change)

The figures recorded in `observation:consequence-assessment-goal-family-bridge-20261204` (about 107 KB, 4 of 12 relationships omitted, `coverage_complete` false) come from `semantic workspace-query --operation possibility-ecology --subject poss:goal-family-construction-bridge --ref c804d06cda46cb5fd419c31b68cd9412f196a1dd` at its default limit. Re-measured on the new code: 107,566 bytes, `relationship_total` 12, `relationship_omitted` 4, `coverage_complete` false, `truncated` true. The Campaign capability-outcome bridge was not run, so these figures do not describe it.

## Limits

- Unit tests: the construction-phase rule applies, except for the five owner-authorized regression cases in `tests/test_revisit_coverage_integrity.py`, which were run (five pass on the new code; four fail on the pre-change code). No other test was added or run.
- The real-path runs are a single-agent exercise of the CLI on one committed base. They establish that output shape and labels changed as described, not that the sweep improves any decision.
- Resolved in the evidence-continuity change: the focused and committed-review labels read `COMPLETE_FOR_STRUCTURED_REFS` beside prose by definition, and `condition_coverage` discloses the prose on every path. No label contract moved.
- Local index access: the default cache entry for the current commit is a Windows link that the tool refuses. Runs used `--index-dir` (review) or a scratch `LOCALAPPDATA` (method context), both built from the exact committed revision. The default cache was not modified.
- Behaviour change for consumers of the earlier label: an entry whose structured references are complete but whose condition carries prose now reads `COMPLETE_FOR_STRUCTURED_REFS`, where the first correction read `PARTIAL`. `condition_coverage` reports `UNINTERPRETED_TEXT_REMAINS`. A malformed token at the reference cap is an unparsed token, not truncation. Consumers that gate on `coverage_status` see a less strict label.
- Rollback: a pre-change binary cannot store new rows into a cache this change has upgraded. Its six-value `INSERT` fails loudly against the seven-column table. Its reads were not executed. No schema-version bump was made, so existing caches are not forced to rebuild.
- Concurrency: the existence check before a first store runs outside the write transaction, on `origin/main` too. Under a race, a second operation reports `CURRENT_ACQUISITION` with its own `build_source` while `stored_build_source` names the first store. Not exercised under concurrency.
