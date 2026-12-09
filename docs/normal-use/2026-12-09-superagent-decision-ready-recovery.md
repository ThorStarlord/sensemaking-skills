# Integrated knowledge-based development — decision-ready Superagent recovery

**Standing:** owner-delegated ordinary Sensemaking development, 2026-12-09, exercised at BASE `214584b805c6ed893219f64c04404b5b8536c544`; integration base `ad539fb38ba46ef1aae3087325695efd580b3ab3` (intervening #1368 changes prospective Python contract comparisons, no overlap with this change). ADR 0038 / PATH-1 / [#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285) retained. [#1367](2026-12-09-integrated-knowledge-based-product-development.md) already realized a distinct prospective configuration capability; #1366 completed a scoped continuity vertical. This episode develops a concrete external-target software candidate using existing Sensemaking composition. No external repository write, release, native installation, reviewed knowledge admission or thesis revision.

## 1. Domain understanding and product design

Recover the [AI agent systems lens](../../skills/using-sensemaking/references/context-ai-agent-systems-v1.md), [knowledge-centered workpieces](2026-12-09-knowledge-centered-intellectual-development.md), [realization model](../sensemaking-product-realization-model.md), local specialist expertise/craft and Development Strategy Review v6. Exercise product design construction and product-architecture alignment. The distinction among monitoring, execution supervision, intellectual supervision and developmental supervision changes this decision: recovering dispatch status is not recovering the conditions for judging whether the result advances the objective.

Target DeepSeek Harness [PR #82](https://github.com/ThorStarlord/deepseek-harness/pull/82), candidate revision [0d8c68e](https://github.com/ThorStarlord/deepseek-harness/tree/0d8c68e65717119685854a8bda17aa21f3a043a2), open and unmerged when inspected. The [read-only recovery tool](https://github.com/ThorStarlord/deepseek-harness/blob/0d8c68e65717119685854a8bda17aa21f3a043a2/packages/interaction/command-home-activity/src/coordination-responsibilities.ts) exposes task preview, dispatch state, fact kinds and event cursors for the coordinator's own responsibilities. The [proposal and fact types](https://github.com/ThorStarlord/deepseek-harness/blob/0d8c68e65717119685854a8bda17aa21f3a043a2/packages/home/activity/src/responsibility-types.ts) already retain expected outcome, scope, prerequisites, conflicting work, report-bound verification results and owner dispositions. The [ledger](https://github.com/ThorStarlord/deepseek-harness/blob/0d8c68e65717119685854a8bda17aa21f3a043a2/packages/home/activity/src/responsibilities.ts) binds verification/acceptance to a report and records a superseding disposition. The existing test prevents Session log reads and other-coordinator disclosure. This is source evidence for a candidate experience, not an observed live customer failure.

Consider a returning coordinator with an interrupted dispatch whose admission is uncertain, and a reported task with both passed and failed verification records and an owner disposition now requiring follow-up. The first demands recovery without duplicate execution. The second needs the intended accomplishment, evidence standing and current disposition before deciding intervention. Even correct counts may omit decisive evidence content; inspect authorized original records.

| Alternative | Consequence |
| --- | --- |
| Existing compact recovery plus manual Coordinate Activity inspection | Strong direct route when exact records accessible; retain. |
| A: bounded proposal previews | Exposes accomplishment and scope, not assessment standing. |
| B: report-bound evidence and disposition | Distinguishes conflicting recorded evidence and latest disposition, not original scope. |
| Joint A+B | Complementary support for decision-ready return; select reversible candidate. |
| Automatic next-task selection, repeat dispatch or new runtime | Unwarranted inference or authority change; reject. |

## 2. Architecture and construction

Retain Cordis registration, coordinator ownership, linked workspace/session checks, append-only stores, admission states and report-body boundary. A shows bounded expected outcome, in/out scope, and when present prerequisites/conflicting work. At most two items per list, 120 Unicode code points per item, 240 for outcome; omissions and ellipses explicit, 8,000 UTF-16 code-unit body cap includes section separators. Preview is historical, not new authority. B counts recorded verification results for the displayed report, preserving conflict rather than inferring a verdict. Shows latest owner disposition only if it addresses that report, with absent/other-report cases explicit. Guidance distinguishes result evaluation from renewed execution authority. No report/verification summary bodies or other coordinators' details. Counts do not establish evidence strength or goal achievement.

Two complementary changes intentionally overlap the same implementation and test. Author the complete joint candidate and use existing `semantic intervention-compose` with explicit `--resolved-patch` and both `--resolved-path` nominations. Retain the exact [detached patch](2026-12-09-superagent-decision-ready-recovery/superagent-decision-ready-recovery.patch), not target adoption or a DSH PR. Direct manual composition remains a valid alternative; the existing operation adds source-version and union checks, not semantic compatibility.

## 3. Actual exercise

All eight hosted checks passed on Sensemaking `214584b805c6ed893219f64c04404b5b8536c544` ([validation](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48251397168), [distribution](https://github.com/ThorStarlord/sensemaking-skills/actions/runs/48251397131)). Recovered artifact 16257689325, wheel/sdist SHA-256 checks PASS. Actual Click intervention-compose used the unmodified distribution. Direct GitHub clone unavailable (DNS); reconstructed both complete nominated source blobs in disposable commit `6ceae538882108f7f509351886d23650ce07e04c`, not a full target checkout.

| Operand | Original Git blob | Joint Git blob |
| --- | --- | --- |
| [Recovery implementation](https://github.com/ThorStarlord/deepseek-harness/blob/0d8c68e65717119685854a8bda17aa21f3a043a2/packages/interaction/command-home-activity/src/coordination-responsibilities.ts) | a594100e995b8649d3741b36e6b84420440fac46 | 8962dc239153588ebf6c8399513fe4b21353caae |
| [Existing integration test](https://github.com/ThorStarlord/deepseek-harness/blob/0d8c68e65717119685854a8bda17aa21f3a043a2/packages/interaction/command-home-activity/tests/coordination-responsibilities.spec.ts) | f6616fcda9a8dbc5654408321cef18299ace3967 | 9e3050e745c43dc7654093cf88b1df6a07df65d3 |

A 5,264 bytes; B 6,276; joint 9,681 bytes, SHA-256 `87034e56aa196b3abc1b6575866a38705699814a326d90b3acaea532f9eb5258`, Git blob `4c79b6a3a76fb9c8b890a28e164215409ed7d598`. Actual composition DRAFT_WRITTEN; both resolved NEW, no exclusive paths, semantic_preservation_established false, active_checkout_changed false, action_authorized false. Git apply --check and clean scratch status PASS. Node 22.16.0 / TypeScript 5.8.3 transpilation of original and A/B/joint plus three candidate test files. Actual exported tool registration and execute against stubbed Cordis services/defineTool and synthetic ledger histories; not a target host or live agent run.

| View | Actual output on same synthetic history |
| --- | --- |
| Original | Report cursors and transport standing, no outcome preview or assessment results |
| A | Expected outcome/scope, no verification counts |
| B | Passed=1, failed=1 and current requires-follow-up, no expected outcome |
| Joint | Both contributions, report-bound counts and superseding disposition; not the earlier acceptance |

Final 18 assertions PASS: separate contributions, conflicting evidence, report attribution, latest disposition, missing evidence, uncertain admission, other coordinator/target privacy, invalid root/wrong activity, list/character and aggregate body bounds. Initial aggregate-bound fixture too short because a spread overwrote its long task; corrected fixture and passed, no change to candidate. Existing integration fixture used identical outcome/report strings; distinguish them so source privacy is testable, and extend it with service verification/acceptance facts and absent verification summary. Actual dependency-backed Vitest test NOT_RUN; full target typecheck/package integration, DSH runtime, independent receiving and release qualification remain unassessed. No manual CI.

## 4. Review and developmental return

Same-context broad Development Strategy Review v6 and capability-realization assessment. Intent: meaningful supervisory experience rather than another retrieval extension. Correctness: bind evidence to displayed report and latest disposition, preserve confidentiality and unknown admission. Alternatives: direct inspection and direct patch remain valid; no new Sensemaking mechanism required. Trajectory: useful concrete source candidate, actual complementary construction and bounded functional exercise. Authority: external target read-only, patch retained as candidate. Verification: exact composition and scoped behavior do not establish target integration readiness. Countercase: even a correct, accepted report may not advance the governing endeavor; original evidence and actual mandate still govern intervention. Retain existing composition architecture; deepen existing AI agent explanatory resource, not a new Skill/controller/schema.

R2/R3 actual design/construction use, R6 same-context reciprocal understanding, R7 bounded verification. Preserve #1366's scoped continuity result; B1/B2 partial overall, B3 same-context return established for bounded episodes but fresh context open, B4 not reached. PATH-1/#1285 retained. Missing necessary target transition is authorized target integration and dependency-backed verification, not another source-side projection. Stop at retained candidate within this mandate; continue other Sensemaking work only when a genuinely new beneficiary need warrants it.
