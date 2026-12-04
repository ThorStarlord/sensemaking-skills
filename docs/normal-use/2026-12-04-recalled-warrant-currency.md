# Recalled warrant currency (2026-12-04)

Status: a bounded workpiece under Generative Intellectual Mastery (portfolio section 12 of `docs/skill-system-intellectual-development.md`). It corrects currency in the user-level memory index and in `STATUS.md`. It changes no runtime, schema or validator. Construction-phase rule: no unit or synthetic tests were added or run (NOT_RUN). The review was source and diff inspection by the same agent, not an independent review.

## Selection

**Beneficiary.** The owner, and any agent that begins a session. The memory index is loaded into context at session start, while `STATUS.md` is read only when an agent opens it. A recalled claim can therefore set the next step before the current record is consulted.

**Programs.** *Longitudinal intellectual agency* (continue purposes across contexts) and *Experience-driven cognitive development* (distinguish a recorded experience from present warrant). The question: when a recorded approval is still present in the archive, does it still license the action it names?

**Why this problem.** The memory index's first block recorded a 2026-05-25 gate as "PRODUCTION READY — APPROVED FOR DEPLOYMENT", with a three-week rollout as the next step. An agent following that index could propose a production deployment, which the repository does not authorize. The consequence is decision-changing, not cosmetic.

**Alternatives considered.**
- Windows checkout-conversion compatibility and validation of answer declarations: source acquisition and assurance, excluded by the owner's direction.
- Multi-target batch or mandate delegation: declined as not authorized in PR #1258; repeating it would duplicate that work.
- Successor capacity: completed in PR #1260.
- An experience-application test: blocked on an executor that is not available in this session.

## Evidence: recalled claims against current source

| Recalled claim (memory index, 2026-05-25 block) | Current source | Verdict |
|---|---|---|
| "PRODUCTION READY — APPROVED FOR DEPLOYMENT" | `STATUS.md` lines 3-6: version `1.0.0rc5.dev0`, release target `1.0.0rc5` in development, construction phase. Line 121: release qualification open. Line 215: RC5 freeze, tagging and publication separate | Superseded |
| "Phase 4.5 production gate PASSED" | Archived at `docs/archive/phase-reports/PHASE-4-5-PRODUCTION-GATE.md`, which reads "APPROVED FOR PRODUCTION DEPLOYMENT". The readiness ADRs it would rely on are superseded: ADR 0021 and ADR 0017 (2026-08-18), never Accepted | Source exists; the authority it names is no longer current |
| "Next: Production Deployment, 3-week rollout" | `STATUS.md` "Current next step": select a beneficiary problem. The 2026-12-04 successor-capacity receipt withholds release and deploy | Superseded |
| "Routing accuracy 50% to 100%"; "End-to-end diagnostic + planning loop" proven | `STATUS.md` line 6 and line 369: the legacy workflow planner's invalid-plan producer fails closed (PATH-1/T2, 2026-10-25). Line 560: the agent-native workflow-planner Skill is canonical | Measured on the earlier runtime; not re-measured |
| Key deliverables linked as `../PHASE-4-*.md` | The files exist under `docs/archive/phase-reports/`. The relative links point to the memory folder's parent, where they do not exist | Dead links; content archived |
| ADR 0017 "PROPOSED but operative" (ADR governance note) | `docs/adr/0017-readiness-criteria-for-new-features.md`: SUPERSEDED 2026-08-18, never Accepted | Wrong; corrected |
| ADR 0018 "PROPOSED but operative"; one fog type "proven end-to-end" | `docs/adr/0018-workflow-routing-policy.md`: SUPERSEDED 2026-08-18, never Accepted | Wrong; corrected |

ADRs 0015 and 0016 are ACCEPTED (2026-07-26), and the memory's statements about them stand.

Other memory entries, for example `phase5_phase6_completion.md` and `project_orchestration_system.md`, may carry similar readiness language. They were not opened in this workpiece.

## The distinction applied

The 2026-05 record is source-valid: its files exist and say what they say. It is not warranted for the present decision. The authority it claims, production deployment approval, is not in the current record. The superseding facts are the superseded ADRs 0017, 0018 and 0021, and `STATUS.md`'s construction-phase statement.

The failure was not a false record. It was a recorded warrant that outlived the conditions that gave it force, carried in a form with no expiry condition and no pointer to current authority. Dated entries were appended below the top block, so the top block kept its headline. The archived record also carries no supersession marker, so the source gives no sign that its approval has lapsed.

## Construction

- **Memory index (user-level, outside the repository):** the 2026-05-25 block is replaced by a pointer to `STATUS.md` and to a superseded-record note. The ADR governance line states ADRs 0017 and 0018 as superseded.
- **New memory note `phase4-readiness-record-superseded`:** keeps the record's facts and dates, the supersession evidence, and a rule for use. For release, deployment or capability questions, read `STATUS.md` and current accepted ADRs first, and re-measure any routing claim on current code.
- **`adr-governance-layer` memory note:** ADRs 0017 and 0018 corrected to superseded. The readiness-bar and routing-proof claims are no longer presented as operative.
- **`STATUS.md` (repository):** header date updated to 2026-12-04. The current orientation names this workpiece. Two dated entries record the source-integrity closure (PR #1257 and the owner decisions) and this currency correction. No next step is changed.
- **Not changed:** the archived phase-4 records. Adding a supersession marker to historical evidence is an owner decision, and a candidate follow-up.

## Generative result

One rule, applied at the existing memory surface and not as a new schema, validator or review protocol: a recalled claim that licenses action (release, deployment, "proven" capability) carries the artifact state and the authority it was recorded under, and a returning agent checks current authority before acting on it. In short, a recorded approval is warranted only while the authority it names is still current. No tool enforces this rule; its effect depends on agents reading `STATUS.md` before acting.

## Limits

- The memory edits are user-level and outside the repository. No PR reviews them. They were checked by reading the files back in the session.
- No later decision change has been observed. That the old block would have misled an agent is an inference from its text and from the index's load order.
- This is same-agent work: source inspection and authored correction. It is not independent cognitive qualification and makes no claim of cognitive benefit.
- Hosted CI was not awaited (repository merge rule). Unit and synthetic tests: NOT_RUN.
- Other memory entries with readiness language were not audited.

## Next responsibility

Two bounded candidates: (1) audit the remaining memory entries with readiness or "proven" language against `STATUS.md` and accepted ADRs, starting with entries dated before 2026-09; (2) decide whether archived phase-4 records need a supersession marker, which is an owner decision. The portfolio's next materially different consequential problem remains open and is not selected here.
