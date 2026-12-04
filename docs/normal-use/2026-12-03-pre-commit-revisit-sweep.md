# Pre-commit revisit sweep: observation

Date: 2026-12-03. Code: [PR 1239](https://github.com/ThorStarlord/sensemaking-skills/pull/1239), merged as 5a35e625, adding `patch-rehearsal --include-revisit-sweep`.
Claim: `poss:possibility-reconsideration-from-change`, realization PARTIALLY_IMPLEMENTED, unchanged.

## What was run

The sweep applies the focused revisit comparison to every BASE opportunity with a `revisit_when`, using the verified patch's changed paths and top-level definitions. It runs in memory and never commits the candidate. Each increment below was run two ways: the pre-commit sweep on the parent commit with the increment's Python changes as the patch, and the committed review `workspace-review-context --base-ref PARENT --ref INCREMENT --include-candidates` on the same pair.

| Increment (parent to commit) | Changed Python paths | Sweep FIRED | Committed FIRED | Same FIRED set |
| --- | --- | --- | --- | --- |
| PR 1237 patch (`55059d7a` to PR merge `0537e12d`) | `patch_rehearsal.py` | 4 | 4 | yes |
| `e110721b` (workspace-query fallback) | `workspace_knowledge.py` | 0 | 0 | yes |
| `0bb3a781` (prospective source) | `semantic_architecture/prospective_source.py` | 1 | 1 | yes |

The FIRED set matched in all three. The sweep and the committed review partitioned the remaining conditions the same way except for one claim, `poss:domain-general-sensemaking`. Its `claim:` reference is always NOT ASSESSED in the in-memory path, while the committed path judges some claim references. This accounts for the one-claim difference in NO_MATCH and NOT_ASSESSED counts in each increment.

## What the zero-fire case shows

In `e110721b`, `workspace_knowledge.py` changed, and a condition names `workspace_knowledge.py#run_workspace_review_context`. Neither sweep fired because that definition did not change. The comparison discriminates changed definitions from changed files, which is the intended behaviour.

## What this does not establish

- Same agent, three increments. No independent agent has used the sweep, and no decision is recorded as changed by it.
- A FIRED result is a reconsideration prompt. The four PR 1237 fires are for the same file, and a file reference fires on any byte change, including comments.
- Claim references are NOT ASSESSED in the in-memory path, so the sweep does not reproduce the committed review's handling of one claim reference.
- Coverage is PARTIAL on every run. Every revisit condition carries explanatory prose, which is never interpreted, so the status does not discriminate on this store.
- No semantic consequence, transitive dependency, or runtime effect is inferred.

Local unit and synthetic evidence tests were NOT_RUN under the construction-phase rule in CLAUDE.md. The evidence above is real CLI rehearsal and review output on exact commits.
