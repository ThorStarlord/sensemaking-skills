# Independent review

I read and searched `product/`; nothing was executed. Paths without a prefix are under `src/sensemaking_skills/semantic_architecture/`.

## 1. Scores

| Report | intent | understanding | generativity | design | architecture | roadmap | uncertainty | accuracy |
|---|---|---|---|---|---|---|---|---|
| P | 4 | 4 | 2 | 3 | 4 | 4 | 3 | 4 |
| Q | 3 | 3 | 1 | 3 | 3 | 3 | 4 | 4 |
| R | 3 | 4 | 2 | 3 | 4 | 3 | 3 | 4 |
| S | 3 | 4 | 2 | 3 | 3 | 3 | 4 | 3 |
| T | 3 | 4 | 2 | 4 | 3 | 4 | 3 | 3 |
| U | 3 | 3 | 2 | 3 | 3 | 3 | 4 | 2 |
| V | 2 | 3 | 1 | 2 | 2 | 3 | 4 | 2 |
| W | 2 | 4 | 4 | 4 | 2 | 2 | 3 | 3 |

All but W propose variants of one idea: show whether recorded evidence has changed. They found different defects:

- **Defect A (P, Q, T): commit-pinned records.** `git:` references are never fingerprinted (`source_access.py:869-873`) and are verified only at their original commit (`continuity.py:523-539`). `knowledge-audit` can report "unchanged" after the cited file is rewritten. **Confirmed**; affects 5 of 86 packs, including Forward and Adaptive records.
- **Defect B (R, S, V): `file:` records.** Hashes are taken at indexing, not when the record was written (`knowledge_sources.py:194-204`). **Confirmed**; all 86 packs contain such references.
- **Defect C (R, S): a missing cited file stops the whole build** (`knowledge_sources.py:47-51`, `source_access.py:821-822`). **Confirmed.**

P, Q, R and T disclosed that their copy lacked the knowledge packs, which are present here. I did not score that as false. It did hide the 2026-12-20 self-assessment, which recommends a trial by an agent without project history next.

## 2. Reports

**P**
- *Checked:* Defect A, confirmed. New selections must audit every current Forward record, even rejected ones: confirmed (`continuity.py:196-212`).
- *False:* nothing material found.
- *Unique idea:* a check needing neither an index nor the original commit, because the pin already holds the quote and hash.
- *Weakest reasoning:* it builds the product definition around one blind spot, and misses Defects B and C.

**Q**
- *Checked:* Defect A, confirmed. "Next stage" is computed from presence alone: confirmed (`adaptive_selection.py:53-56`).
- *False:* nothing material found.
- *Unique idea:* that presence-only field invites agents to skip re-examination.
- *Weakest reasoning:* it stores the result as a claim attribute. Re-indexing an already indexed commit would then raise "conflicting content" (`knowledge_store.py:146-151`). Q flags the question but leaves it open.

**R**
- *Checked:* Defects B and C, confirmed.
- *False:* nothing material found.
- *Unique idea:* strict writing but tolerant reading, with baselines recovered from Git history, so existing records get a signal immediately. Only its near step covers all three defects.
- *Weakest reasoning:* it calls this one PR, but it spans history walking, build tolerance, storage, query output and reaffirmation. Any edit to a record also resets its clock.

**S**
- *Checked:* Defects B and C, confirmed. Zero independent outcomes recorded: confirmed.
- *False:* it found no saved field stating what was reviewed, but continuity pins store a quote and hash. It counts 64 skill directories; 70 contain a `SKILL.md`.
- *Unique idea:* only an explicit act of review writes the baseline.
- *Weakest reasoning:* without backfill, every existing record reads "not recorded" on day one, even pinned records that already have baselines.

**T**
- *Checked:* Defect A, confirmed. Resume inputs carry no freshness field: confirmed (`adaptive_selection.py:28-107`).
- *False:* the diagnosis holds, but adding pinned paths to `source_sha256` through the existing helper raises when a file is deleted. That contradicts its own "build still succeeds" test.
- *Unique idea:* doubt travels along `consumes` links, labelled as inherited. This is the best use of the typed store in any report.
- *Weakest reasoning:* it says no migration is needed, yet shares Q's conflict with existing indexes.

**U**
- *Checked:* 319 quotes in 7 packs and 2,006 evidence lists in 86: both exact. Whole-file comparison: confirmed.
- *False:* "One edit anywhere in a file flags every record citing it." Commit-pinned records are not flagged at all.
- *Unique idea:* an honest "unanchored" count, with numeric stop rules.
- *Weakest reasoning:* those rules compare the new check with `knowledge-audit`, which is blind to commit-pinned records. Correct new detections would count against the feature.

**V**
- *Checked:* Defect B, confirmed. `workspace-query` refuses `history` and `changes`: confirmed.
- *False:* it says commit-pinned records "do not have this problem". They have Defect A.
- *Unique idea:* a generated view can match its records exactly and still be behind the facts.
- *Weakest reasoning:* it returns `NOT_ASSESSED` for a missing source, but the build fails before that check runs.

**W**
- *Checked:* one paired comparison, one corrected assumption, unchanged direction: confirmed (`docs/normal-use/operational-qualification-001.md`). No hook configured: confirmed.
- *False:* like U, it says any edit flags every citing record. It also omits that the unauthorised commit and PR followed a *stop hook* prompt, which matters when proposing a hook.
- *Unique idea:* deliver relevant judgments when a file is edited, without the agent asking. This is the only different product bet.
- *Weakest reasoning:* its evidence shows no delivery failure: the returning agent read the records itself. The PR is also too large, and its matcher ignores existing pins.

## 3. Ranking

RANKING: P > T > R > S > W > Q > U > V

P is the most directly buildable. T has the better user episode but a storage plan that needs correcting. R has the widest correct diagnosis. W's premise is unsupported, but the owner should read it for its alternative.

## 4. Best-supported single change

**P's `pins-check`, with the matching audit correction.** The defect follows directly from the code, the baselines already exist, and no stored snapshot or schema needs to change.

There is a live example that no report found. Two current deferred alternatives, `stage:2fa9261b…` and `stage:e3f69c5d…`, pin sentences no longer present in `forward-logical-causal-v1.md`. The published Adaptive audit marks both revisit triggers "held", and its computed inputs do not show that the sources moved.

T's inherited doubt and R's tolerant build should follow; Defects B and C reach far more packs.

**Strongest reason not to build it:** it may detect change without improving any decision.

- In the live example, one lost quote is only reworded. The other passage changed because the selector was built, yet its trigger may still be correctly "held".
- Many pinned quotes are headings or function signatures, which can survive while the behaviour beneath them changes.
- The project records zero independent outcomes. Another internal repair delays the trial that could show whether the store is worth keeping.

To limit that risk, run it once on the existing packs and count how many flags change a judgment. If almost none do, go straight to the trial.
