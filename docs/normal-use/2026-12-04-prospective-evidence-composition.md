# Prospective evidence composition: paired BASE acquisition (2026-12-04)

**Status:** construction note for one bounded investigation. Nothing here establishes semantic truth, owner intent, general cognitive benefit or independent learning. Code and checks are as stated; the test suite was not run under the construction-phase rule.

**Base:** `origin/main` at `8b222203` (merge of PR #1245). Branch `claude/prospective-evidence-composition-20261204`.

## 1. Recovered state

- PRs #1244 and #1245 are merged; `main` is `8b222203`.
- The evidence-continuity method proposal (`.sensemaking/knowledge/method-episode-evidence-continuity-provenance-20261204.json`) was admitted as a pending proposal on `main`. Its episode artifact (`artifacts/history/2026-12-04-evidence-continuity-method-episode.json`) is historical and unchanged here.

## 2. Admission resolution

An independent fresh reviewer examined the mechanism against the code and returned **revise and retain in narrower form**. The mechanism is source-grounded: the content digest excludes `build_source_at_store`, and the label is written only at first store. The proposal as written was not admissible because it omitted counterexamples, cited a test that does not cover provenance, and carried a relation predicate that the episode did not support.

Changes made to the proposal pack (the episode artifact was not touched):

- The lesson statement is narrowed to the reviewer's revised form: an unauthenticated statement recorded at first write, readers report `CURRENT_ACQUISITION`, `STORED_STATEMENT` or `NOT_RECORDED`, and a stored statement never satisfies a rule that requires a reported build source.
- Conditions are narrowed to cases where the acquisition field is null on reuse and outside the identity function's inputs.
- Counterevidence is extended: a forged label inside the allowed set is indistinguishable from a true one; the knowledge-index CLI wrote without any label; reuse calls `os.utime`; a concurrent first store can record another operation's statement; a stored statement must not be cited as verification; and checkout conversion can change the content digest (section 5).
- `tests/test_revisit_coverage_integrity.py` is removed from the references (it covers revisit coverage, not provenance). The `semantic_cli.py` writer is added as a reference.
- The `revises-candidate` relation is renamed to `adapts-prior` and keeps the `references` predicate, because the episode records only disposition `adapt`.
- `knowledge-proposal-check` returns `valid: true` against the working file (`SEMANTIC_KNOWLEDGE_PROPOSAL_VALID`, 2 claims, 3 relations). The committed-SHA rule check is recorded in the PR.

## 3. Correction realized: knowledge-build labels its writes

`knowledge-build` (`src/sensemaking_skills/semantic_cli.py`) called `store_snapshot` without `build_source`, so any cache it wrote later reported `NOT_RECORDED` on reuse. It now passes the same path label it already reports as `source_checkout`: `temporary_worktree` for `--temporary-checkout`, `active_checkout` otherwise. The active path also re-checks HEAD and cleanliness after the build, as the workspace query path does (`workspace_knowledge.py:136-138`), so a checkout that moved mid-build is refused.

Real-path checks (CLI, not unit tests):

| Run | Result |
| --- | --- |
| `--temporary-checkout` against the dirty worktree at `8b222203` | exit 0; stored `build_source_at_store = temporary_worktree` |
| Active build against the dirty worktree | refused (`dirty or untracked worktree`), exit 1; nothing written |
| Active build against a clean clone at `8b222203` | exit 0; stored `build_source_at_store = active_checkout` |

Unit tests and synthetic evidence tests: **NOT_RUN** (construction-phase rule).

## 4. Paired BASE acquisition: necessary, incidental or already avoided?

**Setup.** `rehearse_intervention_contrast` (`src/sensemaking_skills/prospective_contrast.py`) calls `rehearse_patch` once per side against the same BASE SHA. Two real prospective docstring/comment patches were used against `8b222203`; both apply with `git apply --check`. Timings are single runs on this machine; cProfile inflates them, and the two sides differ noticeably, so they are indicative only.

**Measured**

| Quantity | Side A | Side B | Paired run |
| --- | --- | --- | --- |
| Instrumented wall time (one rehearsal) | 23.3 s | 39.2 s | not run instrumented |
| BASE temporary checkout setup (instrumented) | 3.9 s | 18.4 s | cProfile create+remove: 14.1 s across two checkouts |
| BASE review index: open committed view + build + store (cProfile, per side) | about 0.6 + 0.7 + 0.5 s | same order | about 3.7 s across two sides |
| Possibility query on the same side | index `reused` | index `reused` | |

Two facts follow from the instrumentation. Each rehearsal creates exactly one BASE checkout (cProfile reports two entries per context manager, one enter and one exit). The review index is built from the committed object view, not from that checkout, so the index does not depend on the checkout.

**Attribution.**

- **Necessary:** a BASE checkout per side. The candidate patch is applied to a disposable checkout, and `git apply` mutates it. Sharing one checkout across the two sides would break candidate isolation without a new mechanism.
- **Incidental:** the BASE review index is rebuilt per side. It is a derived, immutable representation of the same committed bytes, so its build repeats work but does not change the evidence.
- **Already avoided:** within a side, the possibility query and the review query share one index (`index_state reused`), so each side builds that index once.

## 5. Generative inquiry on the paired question

**Ordinary answer.** Repeated BASE acquisition is wasted work; cache it once and share it. This is a strong direct alternative, and it is what section 6 tests.

**Distinctions that matter.**

- *Object:* the committed BASE tree at one SHA.
- *Identity:* the SHA plus the repository label. This is exact and can be shared as a value.
- *Acquisition mechanism:* committed object view, temporary worktree, or active checkout. These are not interchangeable in evidence standing.
- *Retained representation:* the cache row and its stored `build_source_at_store` statement.
- *Evidence standing:* a read of a reused cache is verified by digest, but it is not an independent acquisition. This is the distinction that sharing would collapse.
- *Consuming activity:* candidate overlays, verdicts, and the cross-side BASE equality check.

**Result.** Only the exact committed identity and the immutable bytes are legitimately shareable as values. The independent acquisition event, and therefore the cross-side BASE check, is what a shared index would turn into verified reuse. Candidate overlays are query-time arguments and never enter the BASE index. Sharing would save only side B's repeated index work, about 1.9 s once per pair (roughly 4% of the paired run), because side A must still build the index. The current arrangement keeps that cost.

**Challenge.** A shared index would be correct about the bytes if the digest verifies them. The loss is the independence of the BASE evidence on each side. This is a narrower loss than a full duplication, so the decision is a judgement about the value of that cross-check, not about correctness.

**Counter-finding: local checkout conversion changes the digest for one SHA.** A first comparison mixed two local configurations and was confounded; the corrected comparison is within each configuration:

- In a worktree with `core.autocrlf=false`, the committed view (`open_committed_source`) and the temporary checkout both give digest `cd53e010...`.
- In a scratch clone with `core.autocrlf=true` (from the system config), the temporary checkout and the active checkout both wrote CRLF bytes and give digest `fe7697aa...`. The committed view refuses the CR-bearing blobs (`CommittedSourceUnsupported`), so it falls back to the checkout path.

Committed `docs/adr/0001-*.md` has 0 CR; the clone file has 189. An adversarial reviewer re-checked all 5,865 tracked regular files in the clone: each working file equals either its raw blob or its LF-to-CRLF conversion. `verified_tracked_sources` (`source_access.py:214-231`) checks only status, so it accepts a converted checkout as clean, and neither the temporary nor the active path refuses converted bytes. The paired contrast is unaffected on this machine, because its BASE takes the committed view and then the temporary checkout, which agree within the configuration. The gap is recorded as an opportunity (section 8).

## 6. Alternative arrangements

| Option | Source integrity | Candidate isolation | Cache lifetime and concurrency | Exact revision and repository identity | Candidate working evidence | Knowledge preflight | Acquisition cost | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A. Independent acquisition per side (current) | Full: each side acquires and verifies its own BASE | Full | Per-rehearsal index, deleted with its checkout | Exact (SHA plus repository) | Unchanged | Unchanged | Side B's repeated index work is about 1.9 s once per pair | **Chosen** |
| B. Share one admitted BASE index across both sides | Digest-verified reuse; side B is not independently acquired and reports STORED_STATEMENT. The equality checks between the sides become self-comparisons, and the "independently rehearse" limit becomes false | Preserved if only BASE rows are stored; refresh or a clean checkout reaching the shared directory would need guarding | Needs a shared temp parent that outlives both sides and cleans up on error | Preserved by the SHA key | Unchanged (query-time overlay) | Unchanged | Saves about 1.9 s, about 4% | Not realized: small saving for a weaker cross-check |
| C. Bounded shared acquisition artifact with independent read admission | Same as B, plus an artifact to verify | Preserved | A new artifact with its own lifetime | Needs a new identity key | Unchanged | Unchanged | Object view is already cheap (about 0.6 s), so little gain | Not realized: a new subsystem for no measurable gain |
| D. Selective acquisition of common evidence | Partial: shares some rows and re-verifies the rest | Preserved | Same as B | Preserved | Unchanged | Unchanged | Less than B | Not realized: a half-measure of B |
| E. Share the expensive part, the BASE checkout | Stronger if each side verifies its copy; not yet measured | Preserved only with a fresh copy per side | Checkout lifetime | Preserved | Unchanged | Unchanged | Checkout create+remove is the dominant cost (14.1 s in profile) but its variance (3.9 s vs 18.4 s) is unexplained | **Recorded as the next measured opportunity**, not realized here |

## 7. Adversarial review

A fresh adversarial reviewer (read-only, no tests) examined the design, the savings and the label. Its findings, and what was done with each:

- **Savings unit.** Correct: only side B's repeat is avoided, about 1.8 s once per pair, not per side. Recorded in section 6.
- **Option B effects.** Confirmed: side B becomes a verified reuse, and the cross-side equality checks and the limit text lose their meaning. Recorded in section 6.
- **Candidate isolation.** No candidate-to-BASE leak was found: BASE builders read SHA objects, and a patched checkout fails the clean-status branch. Isolation rests on that one status predicate, and a failed worktree removal is swallowed (`source_access.py:290-294`), which can leave administrative residue in the shared `.git/worktrees`. Both are limits, not changed here.
- **Label truth.** The reviewer found the active branch read working-tree bytes after one check. A post-build re-check was added (section 3). Two gaps remain, both in the shared active-checkout boundary: assume-unchanged or skip-worktree entries can hide edits from status, and checkout conversion can make a status-clean tree differ from the committed bytes (section 5). Neither is guarded by this change.
- **Verdict.** Keep option A. The checkout (about 28% of the paired run) is the real lever, which is option E; it needs a measured spike before any change.

## 8. Newly warranted opportunities

1. **Fail closed on checkout conversion.** The committed view already refuses CR-bearing blobs under conversion, but the temporary and active paths accept converted bytes, so one SHA can carry two digests. A shared EOL predicate (for example one `git ls-files --eol` pass) should refuse non-text tracked paths whose working form differs from the committed blob, in both `verified_tracked_sources` and the `_snapshot_for` fast path. Its docstring already promises exact clean committed bytes. The change affects a shared boundary (knowledge-build, rehearsal, orientation), so it needs its own change and an owner-visible decision on refusal versus fallback.
2. **Measure checkout setup before changing it.** Checkout create+remove dominates the paired run, and its setup varied by a factor of about five on the same BASE. The cause is unexplained (filesystem or antivirus scanning is plausible and not tested). Measure before any mechanism change.
3. **Concurrent first store.** A second writer can record another operation's statement while reporting `CURRENT_ACQUISITION` (`knowledge_store.py:147-156`). This predates this change and is left as a documented limit.
4. **Active-checkout guard on the shared boundary.** Assume-unchanged and skip-worktree entries should be detected before an active build, and the active path should be refused or routed to the committed view when checkout conversion makes the tree differ from the committed bytes. This belongs with item 1 as one change.
5. **Worktree removal residue.** A failed worktree removal is swallowed in `temporary_commit_checkout` (`source_access.py:290-294`). A reported removal failure would make residue visible.

## 9. Fresh receiving agent

A fresh agent applied the revised lesson and the generative inquiry instrument to `gh issue 880` (unguarded Git reads in exploratory execution), on the repository state at the time of its run.

- **Retrieval.** The agent recovered the method through the source-only route. The indexed route was blocked by the fail-closed check on a stale index. Two lessons were retrieved and read. The evidence-continuity lesson was retrieved but set aside as out of scope.
- **Source check.** The agent checked the named callers. It found `guarded_git_text` in `execution_identity.py` and `target_checkout.py`, and raw `subprocess.run` calls in `production_verifier.py` and in the clone in `target_checkout.py`.
- **Application.** The method was applied, not rejected. The agent recommended no code change for the issue's named reads, since they already used the guard after `bf7a3b3d` (#1199). It treated the residual raw calls as separate responsibilities.
- **Result.** No code change. Its probe result was not verified in this session.
- **Independent verification (2026-12-04).** I confirmed the guard on the named reads by source inspection and closed #880 as resolved within its original scope, recording the residual raw calls and the hidden-index-flag gap in the closure comment. A scratch fsmonitor canary fired on a raw `git diff` control and not on the guarded call. This is a single scratch check, not a rerun of the original canary.
- **Comparative benefit.** Not established. There was no control run, so the agent's result says nothing about whether the method outperforms unassisted reasoning.

## 10. Limits

- Single runs for timings. The two sides differ noticeably and are not explained. The instrumented per-side times and the cProfile contrast total come from different runs, so they do not sum to one another.
- The paired contrast used one BASE and two patches. The result does not generalise to other BASE shapes without measurement.
- No unit or synthetic test was run for the semantic CLI change; the real-path checks above are the only evidence.
- The digest divergence is between two local configurations of one commit (`core.autocrlf` true and false). Other EOL settings, such as `core.eol` or `.gitattributes` text rules, were not checked.
- Admission is a repository-local adaptation record. It is not evidence of general methodological superiority, transfer, or independent learning.
