# P8 selection, evidence boundary and realization reconciliation - 2026-12-05

**Scope:** epic [#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285), P8 (remaining product-state transformations). Base `origin/main` `258fec52` (after the source-integrity repair, [PR #1296](https://github.com/ThorStarlord/sensemaking-skills/pull/1296)). Unit and synthetic tests: NOT_RUN per the construction policy. Verification below is source and Git-history inspection plus `git grep` on `origin/main`.

## 1. Selection

The owner asked for a materially different, independently worthwhile intellectual responsibility, not another instrument, representation or evaluation mechanism. Candidates were checked against current source and the reviewed knowledge before any was chosen.

| Candidate | Source evidence | Outcome |
| --- | --- | --- |
| Fog-taxonomy drift (`integration_fog` as a fifth canonical type; validators and SKILL recognising four) | Recalled from memory as live. On `origin/main` the registry (`docs/canonical-vocabulary.yaml`, `fog_types`) lists four ids; `scripts/validate-brief.py` reads them from the registry; `skills/workflow-planner/SKILL.md` says `integration_fog` is not canonical; `tests/test_workflow_planner_skill_fog_contract.py` (issue #229) guards it. | Code drift **resolved**. The memory note `fog-taxonomy-drift` is stale. One false authoritative claim remained: `docs/HARDENING_STATUS.md` (see Section 2). |
| Adversarial-review independence (`lesson:subagent-inherits-ambient-context`) | `skills/adversarial-review/SKILL.md` makes no subagent-independence claim. The lesson records that fresh subagents inherit CLAUDE.md, memory and Skill lists. | No overclaim in the Skill. The caveat about the earlier before/after reviews is recorded in Section 3, not repaired here: remedy is untested and calibration C2 showed safe mode alone does not confine reads. |
| Console-reachable non-ASCII output (`lesson:console-guard-literal-print-arguments-only`, unassessed `scripts/workflow-runtime.py`) | `git grep` for non-ASCII in `scripts/` and `src/`. The `OK`/`FAIL` glyphs at `scripts/workflow-runtime.py` lines 3357-3364 are appended to a Markdown report written as UTF-8 to a file, not printed. | **No console defect found** in the assessed text. Remaining literal-only guard limit recorded, not built out. |
| Decision-time method consultation (#860 functional contract) | `skills/using-sensemaking/references/` already carries decision-time lesson consultation (`developmental-trajectory-reasoning-v1.md`, `adaptive-skill-composition-v1.md`, `generative-method-design-v1.md`). Its first delivery boundary requires an independently started later agent, which this session cannot supply. | **Construction largely present; qualification blocked** in this session. See Section 4. |
| Source-bytes consumers on the active checkout (`verified_tracked_sources` defaults to `representation=False`; `workspace_orientation._checkout_orientation` reads the active checkout under a `sha` label) | Build paths refuse a witness mismatch; the audit path explains line-ending differences by design (`_line_ending_explained`); orientation reads working bytes that are clean under Git. | **Not a defect with a verified consequence**; orientation output was not shown to depend on line endings. Residual noted, not repaired. |
| Windows long-path temporary checkout (M3) | Narrowed in PR #1296; no consumer requires a successful materialized checkout. | Already decided. |

**Selected:** correct the one verified false authoritative claim found in the pass (Section 2), and stop the construction at the evidence boundary. The next genuine responsibility needs independent later-agent evidence, which is not available here.

## 2. Correction made

`docs/HARDENING_STATUS.md` described the canonical registry as defining five fog types, including `integration_fog`, and told Skill developers to use it. It also listed `secondary_fog_types` as a routing field, which the registry retired on 2026-09-01. Validators reject `integration_fog`, so following that document produced invalid briefs. Three lines were corrected to match `docs/canonical-vocabulary.yaml`. No other file changed.

Remaining known inconsistencies, deliberately not edited here:
- `docs/semantic-control-map.md` row SA10 still cites the HARDENING_STATUS contradiction as open. The map is a non-authoritative index; its row should be refreshed when the map is next reconciled.
- The local memory note `fog-taxonomy-drift` describes the code drift as live. It is stale and should be updated or removed.
- `docs/candidate/architecture-decision.md` and some research records describe the 2026-08 gap as current. They are historical records and were left as written.

## 3. Lessons: whether they informed the work

Classification follows the epic's distinction: **applied** (changed framing, selection, implementation or verification), **retrieved and checked** (read against source, no change), or **not applied**. Same-agent application is not independent evidence.

- `lesson:separate-construction-from-learning-qualification-gates` - **applied to selection.** It required checking construction and qualification separately for #860. That check showed the construction is largely present in guidance and that the first delivery boundary is blocked on independent evidence, which led to stopping rather than building another mechanism. Source-checked.
- `lesson:console-guard-literal-print-arguments-only` - **applied to verification.** It directed the non-ASCII scan at print-reachable text. The candidate glyphs were traced to a file writer and cleared.
- `lesson:subagent-inherits-ambient-context` - **retrieved and checked, not applied to a decision here.** No subagents were spawned in this step. It bears on the earlier before/after adversarial reviews: their independence was not isolated from ambient configuration. That caveat belongs with observation `observation:adversarial-equivalence-challenge-20261205`.
- `lesson:worktree-config-copied-on-add` - **applied earlier** (source-integrity repair, PR #1296). Not materially applied in this step.
- `lesson:source-anchored-context-reentry` - **not applied.**
- Recalled memory `fog-taxonomy-drift` - **corrected by source check.** The recalled claim was not current and changed the selection. This is recall that was verified and overturned, not lesson application.

No independent later-agent use of any lesson is established.

## 4. Evidence boundary and next responsibility

- #860's first delivery boundary requires one independently started later agent that orients, consults or justifiably declines prior method experience before selection, then reconciles afterward. This session cannot provide that, and this record does not claim it.
- #872 and #874 (independent re-entry and experience-informed versus fixed-method comparison) also require independent sessions.
- The next genuine responsibility is therefore a separately started session, not further construction in this episode.

## 5. Reconciliation of R1-R7 and B1-B4 after this episode

Construction completeness, practical realization and independent qualification are kept distinct.

| Criterion | Change this episode | Status |
| --- | --- | --- |
| R1 Accessible repertoire | None. Installed-copy identity on the receiving host not assessed. | Unchanged |
| R2 Understanding and prospective judgment | One real product choice exercised with alternatives rejected on source evidence (Section 1). Decision-time coverage under varied conditions still not assessed. | Partially advanced, same-agent |
| R3 Integrated intellectual accomplishment | No new integrated method or substantive product result. Fresh use open. | Unchanged |
| R4 Semantic continuity | A recalled memory was checked against source and found stale. | Same-agent, scoped |
| R5 Sustained strategic realization | Roadmap and epic already reconciled. This record marks the evidence boundary; no terminal completion claimed. | Open |
| R6 Learning continuity | Lesson applications in Section 3, same-agent only. | Not independently established |
| R7 Operational coherence | Main hosted checks passed on `258fec52` (checked on the run list). A false authoritative registry description was corrected. | Partially advanced |
| B1 Usable integrated repertoire | Source and practical receiving evidence exist (epic, PR #1287). | Open pending later use |
| B2 Realized product vertical | No consequential vertical realized in this step. | Open |
| B3 Sustained development and intellectual return | Requires an independent later-context return. | Open |
| B4 Bounded coherent realization | Not reached. | Open |

Epic #1285 stays open. P8 is not complete, and no release or independent qualification is asserted.
