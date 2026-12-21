# Independent review

I read all eight reports and checked claims by reading `product/`. Nothing was executed. "SA" means `src/sensemaking_skills/semantic_architecture/`.

## 1. Scores

| Report | intent | understanding | generativity | design | architecture | roadmap | uncertainty | accuracy |
|---|---|---|---|---|---|---|---|---|
| P | 4 | 4 | 3 | 3 | 3 | 4 | 4 | 3 |
| Q | 3 | 4 | 4 | 4 | 3 | 3 | 4 | 4 |
| R | 4 | 3 | 2 | 3 | 3 | 3 | 4 | 2 |
| S | 3 | 3 | 2 | 3 | 2 | 3 | 4 | 1 |
| T | 3 | 4 | 1 | 3 | 3 | 3 | 4 | 3 |
| U | 3 | 3 | 2 | 3 | 2 | 3 | 3 | 2 |
| V | 3 | 4 | 2 | 3 | 4 | 4 | 4 | 3 |
| W | 4 | 4 | 2 | 3 | 4 | 4 | 4 | 3 |

Seven of the eight propose variants of one idea: report when cited evidence has changed. Only Q differs, so generativity is generally low.

## 2. Shared findings

- **Blind spot confirmed.** Commit pins become `git:` references (SA`continuity.py:326-329`). Fingerprinting accepts only `file:` (SA`source_access.py:869-873`), and the audit compares only fingerprints (SA`knowledge_store.py:1221-1255`).
- **It has a live instance.** The current active roadmap record, `stage:67f556aa…`, pins "Stage-Selection Skill Set may choose stage entry, reentry, skip or return, but it" to `forward-logical-causal-v1.md`. That text is no longer there. No report found this.
- **Missed by all eight.** `handoff` and `analyze` offer `--resume-claim` with `--compare-resume`, which compares a nominated claim's cited files between a receipt's end commit and HEAD without an index (`continuity_revision.py:276-370`). It needs a receipt, takes at most five claims and ignores `git:` references, so it narrows the gap without closing it.

## 3. Per report

### P
- **Checked:** `git:` references skipped: true. Verification reads historical bytes only (`continuity.py:523-539`): true.
- **False here:** it reports no knowledge packs and no `STATUS.md`. `product/` has 86 packs and that file. Disclosed as a limit of its copy.
- **Unique idea:** doubt travels along `consumes` links, labelled as inherited, showing which later decisions depend on a lost source.
- **Weakest reasoning:** step 2 adds pinned paths to `source_sha256`, but the existing hashing helper raises on missing files. Unless handled, that breaks P's own deletion test.

### Q
- **Checked:** the paired trial's one load-bearing correction came from retained facts, and that agent opened a PR without authority (`docs/normal-use/operational-qualification-001.md`): true. The ruling against continuation hooks, and its allowance for mechanical ones: true.
- **False:** nothing decision-critical. `.claude/settings.json` is absent here, though a product document describes it as `{}`.
- **Unique idea:** deliver recorded judgments when a file is edited, without the agent asking. It is the only proposal argued from observed agent behaviour.
- **Weakest reasoning:** it adds an `anchors` field without using quotes already pinned in continuity records, and its matcher, as specified, would miss `git:` references. `semantic_cli.py` is cited on 269 lines across 28 packs, so "about five items" needs a better relevance rule.

### R
- **Checked:** pins skipped by fingerprinting: true. `next_forward_stage` depends only on whether an active record exists (`adaptive_selection.py:52-56`): true.
- **False here:** it reports no knowledge directory, `docs/owner-decision-brief.md` or `docs/adaptive-stage-selection.md`. All exist. Disclosed, but R therefore lacked the current roadmap.
- **Unique idea:** "anything the machine can compute, the agent should not have to assert", applied to self-declared `held`/`broken` audits.
- **Weakest reasoning:** it identifies the audit's blind spot, then leaves the audit unrepaired. The signal reaches only stage selection and still needs an index.

### S
- **Checked:** fingerprints are taken at indexing time (`knowledge_sources.py:187-216`): true. The roadmap says Auteur validation is "not yet performed" despite merged Auteur PRs: true, a good catch.
- **False:** it says commit-pinned records "do not have this problem". Theirs is worse: the audit cannot see their cited source change at all.
- **Unique idea:** report the flagged share on this repository and read 20 flagged records against their sources.
- **Weakest reasoning:** it returns `NOT_ASSESSED` for a missing source through `workspace-query`. A missing `file:` source aborts the index build first, so that state is largely unreachable.

### T
- **Checked:** rebuilding replaces the fingerprint with today's: true. One missing cited `file:` source aborts the whole build (`knowledge_sources.py:47-51`; `source_access.py:821-822`): true, and serious.
- **False:** "64 directories under `skills/`"; 70 have a `SKILL.md`.
- **Unique idea:** an explicit, per-claim act of review storing Git blob IDs, separating "reviewed" from "edited".
- **Weakest reasoning:** with no backfill, every existing record starts as `not recorded`. Staleness flags help nobody until new review work is done, and baselines already held in pins go unused.

### U
- **Checked:** the audit compares whole files and ignores quotes: true. 319 `quote` fields in 7 packs against 2,006 `evidence_refs` in 86: exactly right.
- **False:** "One edit anywhere in a file flags every record citing it." Records citing by commit pin are not flagged. It also counts 68 Skills, not 70.
- **Unique idea:** show old and new text beside each flag, and surface rejected options whose support changed.
- **Weakest reasoning:** its stop rule fires if "nearly everything is `unanchored`", which its own counts already suggest. Its success test, fewer flags than the audit, does not reward finding what the audit misses.

### V
- **Checked:** index-time hashing: true. A missing citation raises, and neither `_authored_records` nor `build_knowledge_snapshot` catches it: true.
- **False here:** it reports no authored store. Disclosed.
- **Unique idea:** one design covering ordinary records (baseline from Git history), pinned records (baseline from the pin) and broken citations, working on existing records.
- **Weakest reasoning:** its "one PR" includes history walking, tolerant building, storage and query changes, and a reaffirm rule. It misses that the audit reports drifted pins as clean.

### W
- **Checked:** the blind-spot chain: true, though pinned records that also cite evidence files are fingerprinted on those. Every selection must audit all current Forward records, including rejected ones (`continuity.py:196-212`): true.
- **False here:** it reports no packs, receipts or owner brief. Disclosed.
- **Unique idea:** an index-free `pins-check` that never needs the original commit, plus the point that a lost commit can break builds.
- **Weakest reasoning:** it treats a surviving quote as informative without examining what gets quoted (section 5). Making receipts optional reverses a dated owner instruction on slender grounds.

## 4. Ranking

RANKING: W > V > P > Q > R > U > T > S

W offers the smallest correct repair, starting with a test that could disprove it. V covers more records at higher cost. Q has the best product idea but the least certain delivery.

## 5. Best-supported single change

**W's `pins-check`, with the audit repair.** The mechanism is confirmed in source, the data is already stored, no migration is needed, and the live record above should report `QUOTE_GONE`. Add V's tolerance for missing citations as a second PR.

**Strongest reason not to build it:** pins often quote durable labels, not the premises that matter: `## Dispositions`, `@cli.command(name="setup-skills")`, `def semantic_forward_render(`. Such strings survive almost any change in meaning, so the check may mostly give false reassurance. `git:` pins also appear in only 5 of 86 packs. The product's own latest assessment instead calls for a trial by an agent lacking project history (2026-12-20 evidence, J2).

**What would settle it:** first compare every current pin with HEAD by script. If the flags would change no decision, skip the PR and run the trial.
