# Living Developmental Knowledge

*What we have learned through developing `sensemaking-skills` that a subsequent agent needs to understand in order to develop it intelligently.*

This is a **low-churn causal-lesson log**, not a status tracker or changelog:
- **Living Development Brief** (`docs/development-brief.md`) answers *where are we now?*
- **Responsibility Register** (`docs/developmental-responsibilities.md`) answers *what have we committed to accomplishing?*
- **Living Developmental Knowledge** (this file) answers *what causal understanding have we earned, and what does it newly enable?*
- **Subsystem Living Artifacts & Index** ([`docs/subsystems/README.md`](subsystems/README.md)) answers *what do we know about each major subsystem, and which ones are untouched?*

Update this file **only** when actual construction, review, or external use produces a durable causal lesson that changes how future work should be designed.

---

## Lesson 1 — Independent adoption requires continuity throughout use, not just cold-start initialization

- **Status:** `active`
- **Prior understanding:** Cold-start schema friction (hand-authoring a 15-field JSON Responsibility Register and `docs/development-brief.md`) was treated as the primary immediate obstacle to uncoached adoption (`GDA-014`, `TR-025`).
- **Observed surprise:** In the self-targeted 2-cycle trace (`exp/self-nested-feedback-trace`, PR #1465), `semantic continuity-init` succeeded in under 1 second, yet the uncoached agent immediately stalled on its first post-init update with `transition missing required fields`, forcing source inspection and hand-edited JSON (`TR-026`).
- **Causal explanation:** Exposing an accessible creation command while leaving ordinary maintenance dependent on internal schema knowledge creates an adoption cliff *one step later*—causing agents to abandon persistent artifacts for plain Markdown notes.
- **Product consequence & newly enabled possibility:** Shipped schema-validated, fail-closed `semantic responsibility-add` and `semantic responsibility-transition` (PR #1466). Now a fresh agent can complete init → add → transition → impact without reading internal schemas, enabling a true uncoached multi-cycle adoption test.
- **Transferable insight:** Any persistent developmental artifact creates an adoption burden if its *maintenance* operations are substantially less accessible than its *creation* operation.
- **Open question:** Can an uncoached fresh agent on an unfamiliar repository now discover and use `continuity-init` + `responsibility-transition` across multiple cycles without coaching?
- **Related records:** `GDA-014`, `TR-025`, `TR-026`, `docs/normal-use/2026-12-23-self-nested-feedback-deep-trace.md`.

---

## Lesson 2 — Ordinary practice is a strong, leaner rival; Sensemaking continuity must stay lightweight and opt-in

- **Status:** `active`
- **Prior understanding:** Structured continuity and backward feedback tracing were expected to outperform ordinary Markdown notes across most multi-cycle engineering tasks.
- **Observed surprise:** Across three paired external trials (`ThorStarlord/ohmygame` × 2, `ThorStarlord/deepseek-harness` × 1; PRs #1460, #1461, #1463), Ordinary Practice tied Sensemaking functionally on both OhMyGame trials—even avoiding the sunk-cost trap in the contradiction-and-pivot trial while retiring obsolete Cycle 1 code more aggressively and wiring live UI with a ~4x smaller diff. Sensemaking's clearest advantages were lower tool-call counts on DeepSeek Harness (~34 vs ~46) and OhMyGame Pivot (~40 vs ~47), explicit falsification/rival continuity, and concrete cross-project pattern transfer (OhMyGame compatibility-safe checkpoint + offline recovery → DeepSeek Harness `continuity.py`, PR #99).
- **Causal explanation:** On well-structured repositories with clear `AGENTS.md` rules, a capable coding agent already handles local coding and direct contradiction-pivoting well. Extra continuity structure only earns its upkeep when it preserves *cross-cycle falsification conditions*, *displaced rivals*, or *cross-project causal mechanisms* that would otherwise be lost across broken contexts.
- **Product consequence & newly enabled possibility:** Keeps Sensemaking continuity strictly **opt-in and lightweight**, and shifts our primary differentiator from *adaptive error correction* to **generative developmental continuity** (combining accumulated accomplishments and lessons to originate capabilities that weren't visible at the start).
- **Transferable insight:** Do not build mandatory continuity ceremony for settled, local work; reserve structured developmental memory for multi-cycle uncertainty, cross-project transfer, and generative synthesis.
- **Open question:** Under equivalent information, do preserved causal lessons (like this file) enable a fresh agent to originate a materially better next capability than concise ordinary notes?
- **Related records:** `GDA-004`, `GDA-005`, `GDA-011`, `GDA-013`, `docs/normal-use/2026-12-23-rc5-qualification-dossier.md`.

---

## Lesson 3 — Strategic selections expire by successful completion, not only by falsification

- **Status:** `revised`
- **Prior understanding:** Hash-based freshness checks (`development_brief.py`) and contradiction-driven backward tracing were treated as sufficient to keep outer-loop representations aligned with current development.
- **Observed surprise:** By commit `3b0cae0`, `development_brief.py` exited `0` (all file hashes matched), yet the active Stage 5 Forward Roadmap (`stage:088e38578f18be253b5d4500`) and Adaptive Stage Selection (`adaptive:22c82942abbcdcc2b8faabb3`) still instructed agents to build Increments 3 and 4 (`P1 #11–#15`), which had already been built, tested, and superseded by external trials and RC5 pre-freeze qualification.
- **Causal explanation:** Representational synchronization (matching hashes) is not substantive developmental convergence. Because we updated the lighter `development-brief.md` and Responsibility Register after successful PRs without triggering Steward supersession on the Forward/Adaptive records, *success* silently obsoleted the active strategy.
- **Product consequence & newly enabled possibility:** Added explicit **expiration by successful completion** to the Inner-to-outer return bridge review (`focused-review-methods.md`) and aligned `developmental-feedback.md` across all five inner-to-outer return paths (Clean Completion, Generative Discovery, Realization Friction, Contradiction, External Blockage).
- **Transferable insight:** After a consequential inner-loop *success*, always check whether the governing roadmap horizon or active selection has been fulfilled and needs superseding—not just when something fails.
- **Open question:** Addressed by adaptive-supersede-draft (Lesson 5) and dogfooded on main; monitor whether agents consistently supersede Stage 5 / Adaptive Selection without reminders.
- **Related records:** `stage:088e38578f18be253b5d4500`, `adaptive:22c82942abbcdcc2b8faabb3`, `skills/development-strategy-review/references/focused-review-methods.md`.
- **Revision note:** Refined after 3b0cae0 retrospective baseline, Wave 3 GDA-008 exercise, and Whole-Loop Integration Test: distinguished Responsibility vs. Developmental Move, added non-blocking active_target_already_exercised advisories in continuity-reconcile-check, and added active-surface back-references in responsibility-impact.
- **Revision note:** Dogfooded adaptive-supersede-draft on main to supersede adaptive:28de8d527068cf4d65281f8e in a single CLI pass.

---

## Lesson 4 — Living Developmental Knowledge avoids inertia and complements code-first synthesis

- **Status:** `active`
- **Prior understanding:** Rich preserved causal lessons risked creating documentation inertia (making fresh agents defer passively to inherited conclusions).
- **Observed surprise:** In the paired Wave 3 experiment (GDA-008), Arm A (with docs/developmental-knowledge.md) actively challenged Lesson 2 and originated semantic continuity-closeout, while Arm B (code-first) originated semantic continuity-status and caught a hardcoded RESP_ID_RE portability bug.
- **Causal explanation:** Explicit open questions and causal mechanisms invite critique rather than deference, while code-first inspection surfaces implementation-level portability and CLI-bloat issues that high-level lessons omit.
- **Product consequence & newly enabled possibility:** Pair developmental-knowledge reading with direct code inspection; candidate next capabilities are a unified read-only continuity-status / continuity-closeout entry command and external-repo uncoached Cycle 3 adoption (GDA-014).
- **Transferable insight:** Keep causal lessons paired with explicit open questions to prevent documentation inertia, and always ground strategic origination in direct source inspection.
- **Open question:** Does an uncoached fresh agent on an unfamiliar external repository choose and benefit from these lightweight tools over ordinary notes (GDA-014)?
- **Related records:** GDA-008, GDA-014, TR-027, docs/normal-use/2026-12-24-generative-continuity-inertia-experiment.md

---

## Lesson 5 — Steward supersession fails silently when drafting requires hand-building nested schemas

- **Status:** `superseded`
- **Prior understanding:** continuity-prepare validation errors were treated as sufficient guidance for superseding Adaptive Selection.
- **Observed surprise:** Across PR #1468 and PR #1474, hand-building nested diagnostics keys (verdict, move, intent_fit, guardrail) caused repeated retries and left stale P1 #11-#15 text inside an embedded brief.
- **Causal explanation:** When superseding an active record is materially harder than updating a Markdown brief, agents skip supersession or clone stale inner fields.
- **Product consequence & newly enabled possibility:** Shipped read-only semantic adaptive-supersede-draft to clone the active record schema and inject updated fields cleanly before continuity-prepare.
- **Transferable insight:** Pair every strict validator with a read-only draft generator that clones the current valid state.
- **Open question:** Does adaptive-supersede-draft eliminate supersession retries in the next multi-cycle run?
- **Related records:** GDA-002, GDA-003, adaptive:28de8d527068cf4d65281f8e
- **Revision note:** Resolved by adaptive-supersede-draft (dogfooded in Lesson 3 and PR #1500); general principle preserved in Lesson 1 (GDA-007 compression cycle).

---

## Lesson 6 — Flat CLI command sprawl hides the core continuity loop without breaking anything

- **Status:** `superseded`
- **Prior understanding:** Keeping all semantic subcommands in one flat Click group was treated as harmless because no new runtime was added.
- **Observed surprise:** Wave 3 Arm B flagged that semantic_cli.py reached ~2,955 lines and ~55 flat commands mixing core continuity primitives with niche/domain commands.
- **Causal explanation:** Discoverability degrades as flat command count grows, even when every individual command is clean and backward-compatible.
- **Product consequence & newly enabled possibility:** Shipped read-only semantic cli-map and skills/using-sensemaking/references/core-loop-map.md to surface the 12 core continuity commands and 8-step integrated loop in one call without breaking backward compatibility.
- **Transferable insight:** Expose a tiered discovery map over flat CLIs and large Skill catalogs before breaking existing command paths.
- **Open question:** Superseded by Lesson 9 (self-describing cli-map) and Lesson 13 (uncoached GDA-014 trial showing cli-operations-v1.md must surface workspace-orient and cli-map).
- **Related records:** GDA-011, GDA-014
- **Revision note:** Compressed per Lesson 7 when active lessons reached 11 (PR #1485): Lesson 6 is superseded by Lessons 9 and 13, returning active count to 10 while preserving causal history.

---

## Lesson 7 — Living Developmental Knowledge needs status auditing and delayed-observation tracking as lessons accumulate

- **Status:** `revised`
- **Prior understanding:** A small 3-lesson Markdown file required no auditing or compression threshold.
- **Observed surprise:** As real self-application grew docs/developmental-knowledge.md to 7 lessons, tracking which lessons are active, revised, or awaiting delayed observation became a real maintenance need.
- **Causal explanation:** Without a lightweight audit surface, delayed predictions are forgotten and lesson logs risk growing into unreviewed prose.
- **Product consequence & newly enabled possibility:** Shipped semantic knowledge-lesson-audit (reporting counts by status, delayed_observations, and compression_advised >= 10) to exercise GDA-007 and GDA-010.
- **Transferable insight:** Audit living knowledge logs explicitly for delayed observations and compression thresholds once they cross ~5-10 entries.
- **Open question:** When active lessons exceed 10 (or two lessons overlap), does merging/superseding older lessons into a compact principle preserve causal sharpness better than trimming individual fields?
- **Related records:** GDA-007, GDA-010, TR-028, TR-029
- **Revision note:** Delayed observation triggered at 10 lessons (PR #1478): knowledge-lesson-audit flipped compression_advised=True cleanly. At 10 concise lessons (~150 lines total), the file remains crisp without destructive pruning; compression should archive/supersede only when active lessons exceed 10 or overlap.

---

## Lesson 8 — Install profiles (setup-skills --profile entrypoint) can silently drift behind the evolving core developmental loop

- **Status:** `superseded`
- **Prior understanding:** Assumed --profile entrypoint only installed using-sensemaking or stayed aligned with the core developmental loop.
- **Observed surprise:** Investigative audit of setup-skills (install-profiles.yaml) revealed that --profile entrypoint installs 31 repository-understanding Skills and omits all 5 Forward specialist Skills plus development-strategy-review, even though using-sensemaking/references/core-loop-map.md (installed by entrypoint) directs agents to use them.
- **Causal explanation:** When new specialist Skills are added outside the original M3 distribution profile contract, entrypoint users receive a core-loop guide pointing to Skills that are not installed unless the profile boundary is explicitly documented or updated.
- **Product consequence & newly enabled possibility:** Documented the full-profile requirement in core-loop-map.md without violating the owner-ratified M3 distribution-profile-contract, giving M4 rollout a clear architectural input.
- **Transferable insight:** Whenever a tool supports curated install profiles alongside an evolving core workflow, profile-drift audits should verify that every Skill referenced by the core loop is either installed or explicitly marked as requiring the full profile.
- **Open question:** For M4 (when entrypoint is reconsidered as the default install profile), should entrypoint expand to include the 5 Forward specialists and development-strategy-review?
- **Related records:** GDA-014, GDA-007
- **Revision note:** Resolved by PR #1502 (842ff23) expanding --profile entrypoint from 31 to 37 Skills (+5 Forward specialists + development-strategy-review); seam-drift law preserved in Lesson 11 (GDA-007 compression cycle).

---

## Lesson 9 — Steward knowledge-audit surfaces multi-PR source drift honestly, while cli-map needs live help summaries to make 56 commands self-describing

- **Status:** `superseded`
- **Prior understanding:** Assumed cli-map tier grouping alone was sufficient for navigating Steward and specialized commands like knowledge-audit.
- **Observed surprise:** Running semantic knowledge-audit across a live 10-commit span (320d83b -> f6f73e1) cleanly returned SEMANTIC_KNOWLEDGE_SOURCE_AUDIT with 100 affected records (truncated: true) and 6 explicit limits without overclaiming semantic truth, while cli-map previously listed all 56 commands as bare names.
- **Causal explanation:** Grouping 56 commands into 3 tiers reduces surface sprawl, but bare command names still force fresh agents to probe --help on unfamiliar commands (like knowledge-audit's --indexed-ref/--current-ref contract).
- **Product consequence & newly enabled possibility:** Extended cli-map to emit live Click short help strings in a descriptions map for all 56 commands with zero manual maintenance drift.
- **Transferable insight:** CLI discovery maps should pull live short help text directly from the command registry so tiers and descriptions stay automatically synchronized.
- **Open question:** When docs/developmental-knowledge.md reaches 10 lessons (one lesson away), does compression preserve causal sharpness across Lessons 1-10 (Lesson 7 delayed observation)?
- **Related records:** GDA-007, GDA-010, GDA-014
- **Revision note:** Subsystem-local finding preserved in docs/subsystems/knowledge-audit.md, synthesized in Lesson 11, and superseded by PR #1497 Core-10 CLI guide (GDA-007 compression cycle).

---

## Lesson 10 — patch-rehearsal works safely on real Python signature diffs despite 30+ specialized flags

- **Status:** `superseded`
- **Prior understanding:** Unclear whether semantic patch-rehearsal (which carries 30+ flags spanning Python call contracts, Godot scenes, and knowledge co-design) was usable on an ordinary Python PR diff without heavy setup.
- **Observed surprise:** Running semantic patch-rehearsal on PR #1477's diff (f6f73e1 -> dcbd5ce) with --source-path, --source-symbol build_cli_surface_map, and --include-call-contract succeeded on the first try, returning SEMANTIC_PATCH_REHEARSAL with active_checkout_patch_applied=false, target_code_executed=false, and explicit_limits.
- **Causal explanation:** Because patch-rehearsal isolates disposable patch application and defaults all optional analyses off unless explicitly requested, its large flag surface does not break simple focused rehearsals.
- **Product consequence & newly enabled possibility:** Validated patch-rehearsal as a safe, zero-mutation pre-merge check for Python signature changes, and reached the 10-lesson threshold in docs/developmental-knowledge.md to exercise Lesson 7's delayed observation.
- **Transferable insight:** Complex multi-domain CLI tools remain ergonomic for common cases when advanced domain flags (like Godot scene rehearsal) are strictly opt-in and the default invocation is safe and read-only.
- **Open question:** Should patch-rehearsal's --help group its 30+ flags into Python, Knowledge Co-Design, and Godot Scene sections for faster scanning?
- **Related records:** GDA-007, GDA-010
- **Revision note:** Subsystem-local finding preserved in docs/subsystems/patch-rehearsal.md and synthesized in Lesson 11 (GDA-007 compression cycle).

---

## Lesson 11 — 5-subsystem self-application synthesis: core engines are sound; the bottleneck is cold-start discoverability and profile alignment

- **Status:** `active`
- **Prior understanding:** Uncertain whether older untouched subsystems (setup-skills, knowledge-audit, patch-rehearsal, decision-replay, workspace-orient) had silently broken or drifted behind recent continuity work.
- **Observed surprise:** Live probes across all 5 subsystems on main showed every engine (knowledge-audit, patch-rehearsal, decision-replay --handoff-only, workspace-orient, workspace-review-context) ran cleanly on the first try with strict epistemic limits; the only real defects found were surface/packaging drift (--profile entrypoint omitting 6 Forward/Strategy Review Skills, and bare command names in cli-map).
- **Causal explanation:** Strong contract tests keep the underlying semantic engines reliable, while rapid evolution of the outer loop creates discoverability and profile-boundary drift at the seams between subsystems.
- **Product consequence & newly enabled possibility:** Zero-flag workspace-orient + self-describing cli-map + core-loop-map.md form a generative combination for effortless cold-start orientation on any repository (GDA-014).
- **Transferable insight:** Periodically probing untouched older subsystems—and synthesizing across them in the outer loop—prevents both recency bias and unnecessary rewrites of already-sound engines.
- **Open question:** When an uncoached fresh agent on an external repo starts with workspace-orient + cli-map + core-loop-map.md, does it adopt the integrated loop without coaching (GDA-014)?
- **Related records:** GDA-007, GDA-010, GDA-014

---

## Lesson 12 — Cross-cutting layers (Ontology and Continuous Construction) need seam-level coherence without schema bloat

- **Status:** `superseded`
- **Prior understanding:** Unclear whether developmental-ontology-v1.md needed richer CLI schemas or whether docs/agents/build-loop.md had drifted behind PRs #1475-#1479.
- **Observed surprise:** Seam audit of Ontology and Continuous Construction at 18bd723 showed developmental-ontology-v1.md (80 lines) stayed healthy and lightweight with all 4 knowledge standings wired, while docs/agents/build-loop.md omitted core-loop-map.md, cli-map, knowledge-lesson-audit, adaptive-supersede-draft, and Door 1/2 checks (synced in PR #1481).
- **Causal explanation:** Cross-cutting layers drift at their seams when new outer-loop tools ship without updating the local build-loop guide, whereas forcing every epistemic concept into rigid CLI fields adds ceremony without improving judgment.
- **Product consequence & newly enabled possibility:** Synchronized docs/agents/build-loop.md with the current 8-step core loop while preserving developmental-ontology-v1.md's lightweight boundary and historical ORD provenance.
- **Transferable insight:** Audit cross-cutting layers by checking seam alignment between living guides and live CLI contracts; keep conceptual ontologies light and update operational guides when outer-loop tools evolve.
- **Open question:** With 10 active lessons (12 total), when the next active lesson arrives (11 active), which overlapping lessons should be compressed or superseded first?
- **Related records:** GDA-007, GDA-010, GDA-014
- **Revision note:** Seam-coherence principle absorbed into Lesson 11 and Lesson 2; obsolete open question retired (GDA-007 compression cycle).

---

## Lesson 13 — Uncoached fresh agents miss cli-map, core-loop-map.md, and workspace-orient when SKILL.md is 30 KB and cli-operations-v1.md omits them

- **Status:** `revised`
- **Prior understanding:** Expected workspace-orient + cli-map + core-loop-map.md to be naturally discovered by an uncoached fresh agent on an external repository (GDA-014).
- **Observed surprise:** An uncoached fresh agent orienting on deepseek-harness (076de1e2) used using-sensemaking/SKILL.md + ontology-first-entry-v1.md + cli-operations-v1.md and produced a strong engineering recommendation (Priority 1 multi-repo orchestration), but never discovered core-loop-map.md, semantic cli-map, or zero-flag workspace-orient. Live verification-plan also passed on build_cli_surface_map (SEMANTIC_VERIFICATION_INSPECTION).
- **Causal explanation:** using-sensemaking/SKILL.md is 249 lines (~30 KB) with dense inline links, and cli-operations-v1.md did not highlight zero-flag workspace-orient or cli-map for cold non-Python repositories.
- **Product consequence & newly enabled possibility:** Pinpoints the exact two cold-start discoverability fixes needed for GDA-014: surface workspace-orient + cli-map in cli-operations-v1.md and note the read-only exception in SKILL.md Section 7. Also triggered our first real Living Knowledge compression (superseding Lesson 6).
- **Transferable insight:** Adding a discoverability tool (like cli-map or core-loop-map.md) does not help uncoached agents unless it is surfaced inside the exact reference files they actually open on cold start.
- **Open question:** Does the next uncoached external cold-start trial naturally discover workspace-orient and Core-10 on the first pass?
- **Related records:** GDA-014, GDA-007, GDA-010
- **Revision note:** Re-test #2 on ohmygame (ee6753bc, PR #1487): PR #1486 eliminated Section 7 receipt-vs-read-only confusion and the uncoached agent successfully ran semantic workspace-orient (via semantic --help) and produced a concrete security recommendation; remaining friction is that ontology-first-entry-v1.md itself doesn't name workspace-orient yet.
- **Revision note:** PR #1497 (Core-10 CLI Surface Guide) and PR #1501 (using-sensemaking/SKILL.md -25% Fast-Path Diet + Fast-Start callout) resolved cold-start density and discoverability gaps.

---

## Lesson 14 — Uncoached 2-cycle external construction trial (deepseek-harness) proves multi-cycle DSR v7 handoff and exposes continuity-init vs. reconcile-check noise

- **Status:** `revised`
- **Prior understanding:** Cold-start GDA-014 trials had passed on single cycles, but uncoached multi-cycle external construction (GDA-015) and DSR v7 in the wild were untested.
- **Observed surprise:** Cycle 1 (7989cd4c) fixed recover_checkpoint() (+6 tests) and used DSR v7 Generative Unlock to queue external Cycle 2 responsibility (SessionInspection.format_summary). Cycle 2 (ddf595d0) arrived cold, recovered external Cycle 2 responsibility (SessionInspection.format_summary) from the register, built SessionInspection.format_summary() + idempotency tests (8 passed), caught Cycle 1 stale brief via DSR v7 Evidence Sweep, and unlocked external Cycle 3 responsibility (offline operator CLI). Both cycles hit the same friction: continuity-reconcile-check flags missing docs/adaptive-stage-selection.md and docs/forward/development-roadmap.md as hard findings on lightweight continuity-init repos.
- **Causal explanation:** Lightweight continuity-init intentionally omits Forward/Adaptive projections, but continuity-reconcile-check treats absent projections as hard findings rather than advisories.
- **Product consequence & newly enabled possibility:** Proves uncoached multi-cycle external construction and DSR v7 Generative Unlocks work in real external code; isolates a crisp pre-1.0 GA fix (treat absent Forward/Adaptive projections as advisories on continuity-init repos) alongside DSR v7 Findings 1-2 for the next Stage 5/Adaptive supersession.
- **Transferable insight:** A 2-cycle uncoached external trial catches handoff and cold-start diagnostic noise that internal self-application never triggers.
- **Open question:** Does a Cycle 3 uncoached external trial confirm zero reconciliation noise on lightweight continuity-init repos?
- **Related records:** GDA-014, GDA-015, PR #1494, PR #1495, PR #1496, PR #1497
- **Revision note:** PR #1499 fixed continuity-reconcile-check to treat absent Forward/Adaptive surfaces as advisories on lightweight continuity-init repos, and PR #1500 completed post-trial Adaptive supersession.

---

## Lesson 15 — Verify the reviewed state again before acting

- **Status:** `revised`
- **Prior understanding:** A successful handoff was expected to help the next agent choose a continuation.
- **Observed surprise:** Every method surfaced conflicting copies. Equal events can conceal different results and a failed observer can coexist with completed work.
- **Causal explanation:** Rechecking catches earlier changes. Two actors can both pass review before either acts. A receipt key protects one local effect only while identity is stable and enforcement is atomic with that effect.
- **Product consequence & newly enabled possibility:** All five fresh agents continued only the pending job, including the unmodified SDK control. Keep ordinary inspection available. Exercise the destination boundary before prescribing richer review.
- **Transferable insight:** Bind action to the reviewed identity. OhMyGame cache invalidation preserved a replacement on stale rejection. Session recovery needs additional outcome evidence.
- **Open question:** When retries receive new receipts, can a successor identify the same logical work while preserving a second intentional action?
- **Related records:** GDA-006, GDA-008, GDA-010, GDA-013, GDA-014, GDA-015 and docs/normal-use/matched-depth.md
- **Revision note:** GDA-006 matched operator tie and successor probes in docs/normal-use/independent-operators.md. A local row constraint covered the row itself only.

## Lesson 16 — Replace the instruction that a finding has overtaken

- **Status:** `active`
- **Prior understanding:** A linked report could carry a counterexample to a returning agent.
- **Observed surprise:** Moving the finding left the old comparison attractive. Replacing the instruction helped a planner, yet both builders still relied on caller identity.
- **Causal explanation:** The maintained excerpt omitted the result. Conflicting guidance and a bounded construction task can each leave the producer unexamined. Original reading paths remain unknown.
- **Product consequence & newly enabled possibility:** Pin consequential experiments and expose partial views. Recover a stored approval before dispatching a retry.
- **Transferable insight:** Challenge a proposed mechanism with a valid repeat that looks identical to the failure.
- **Open question:** Does an ordinary caller preserve that distinction across sessions without coaching?
- **Related records:** GDA-006, GDA-015 and experiments/currentness/README.md

## Lesson 17 — Distinguish earlier discovery from exclusive capability

- **Status:** `active`
- **Prior understanding:** Requiring a concrete challenge might help a builder discover a consequential gap.
- **Observed surprise:** Guided work found an unstaged report in cycle one. Ordinary work found it in cycle two. Both lost the path after staging.
- **Causal explanation:** The index indicates drift without retaining the old path set. The order of discovery could reflect agent variation.
- **Product consequence & newly enabled possibility:** Expose candidate paths and distinguish historical advice. A receiver reused the dispatcher and tested an actual process exit.
- **Transferable insight:** Compare when an insight changes work and whether another route catches up. Separate supplied distinctions from successor inventions.
- **Open question:** Do equally informed successors choose better work with this guidance when both inherit the same implementation?
- **Related records:** GDA-015 and experiments/frontier/README.md

## Lesson 18 — Test the proposed correction as well as the verdict

- **Status:** `active`
- **Prior understanding:** An inherited question, literal evidence and a complete prose diff might be sufficient for a returning editor.
- **Observed surprise:** All three editors rejected the edit. Only the editor with intervening chapter openings and adjacent evidence preserved the valid detail while correcting the date.
- **Causal explanation:** The unchanged middle chapter advanced time. The next paragraph after a search match supported the disputed gesture. Changing context and changing agents together prevents a causal estimate.
- **Product consequence & newly enabled possibility:** Compare the proposed repair against primary text. Offer selective expansion around hits and across gaps. Keep ordinary diff for locating edits.
- **Transferable insight:** Consensus can conceal incompatible repairs. Measure what survives the next change, including losses caused by the reviewer.
- **Open question:** Does a fresh beneficiary make better edits under a matched reading budget on unfamiliar material?
- **Related records:** GDA-015 and experiments/agency/README.md

## Lesson 19 — A safe choice can leave the decisive question unresolved

- **Status:** `active`
- **Prior understanding:** A correct repair might indicate recognition of missing evidence.
- **Observed surprise:** An editor avoided a false attribution without citing the earlier decision. Two matching previews required different responses once a local report's run ID was checked.
- **Causal explanation:** A conservative edit can work under either account. A matching preview covers the rendered text while leaving the report's relevance undecided.
- **Product consequence & newly enabled possibility:** Surface local paths in previews. Ask what fact could reverse the action and check it if consequential.
- **Transferable insight:** Preserve a useful lesson from a neighboring case without transferring its verdict. A cued check and independent discovery warrant different credit.
- **Open question:** Does the short challenge improve decisions on ordinary, less conspicuous handoffs at equal cost?
- **Related records:** GDA-015 and experiments/understanding/README.md

## Lesson 20 — Investigative prompting in bounded weaker-model trials

- **Status:** `revised`
- **Prior understanding:** Adding explicit reasoning steps to Skills might produce wordier compliance theater without improving actual execution.
- **Observed surprise:** On frozen `68844a9:docs/development-brief.md` + `experiments/terra-replication/`, `flash_lite` with no checklist scored **0/5** (passive summary), whereas the 5-verb Good Forcing checklist (`PR #1514`/`#1515`) lifted the same model to **4/5** (executed `retry.py` live, checked `responsibility_register.py`, named real stop line). On `deepseek-harness` `SessionCheckpoint.action_id`, the 5-verb `developing-frontier` candidate (`PR #1520`) hit **5/5** on both `flash_lite` and `inherit`—both caught that `action_id` is an unpopulated pass-through field and reframed the problem from checkpoint schema to the runtime/dispatch write path.
- **Causal explanation:** Short investigative instructions may have elicited checks the model skipped. These runs isolate neither a working-memory mechanism nor the contribution of framing to the 4/5 versus 5/5 difference.
- **Product consequence & newly enabled possibility:** Promoted the 5-verb Good Forcing line into `skills/development-strategy-review/SKILL.md` (`8,156` bytes, under the `8 KB` cap) and added `docs/candidate/developing-frontier/SKILL.md` (`3,286` bytes) targeting Frontiers 3–4 without duplicating `independent-execution.md`.
- **Transferable insight:** Separate *bad forcing* (bureaucratic prose templates) from *good forcing* (tiny, verifiable micro-actions). Passive schema fields (`action_id`) do not provide runtime idempotency until wired into the write/dispatch path.
- **Open question:** Do these 5-verb scaffolds generalize across diverse multi-cycle external repositories and justify promoting `developing-frontier` to a public Skill?
- **Related records:** GDA-006, GDA-015, PR #1514, PR #1515, PR #1519, PR #1520, docs/candidate/good-forcing-checklist.md, docs/candidate/developing-frontier/SKILL.md

## Lesson 21 — An observed result can belong to different work

- **Status:** `active`
- **Prior understanding:** A stable action ID and a visible transition might suffice to resume an interrupted decision.
- **Observed surprise:** An unexecuted action inherited another action's apparent success. A campaign reused a prepared ID for a different outcome. A draft could change before its first deposit.
- **Causal explanation:** Each observation describes only one part of the path from instruction to effect. A matching identifier alone leaves the authorized content unresolved.
- **Product consequence & newly enabled possibility:** Keep ordinary inspection as the default. Compare the original instruction, any superseding decision and independent effect evidence before repeating work. A successor can preserve a valid result while challenging the next action.
- **Transferable insight:** Give explicit credit for identifying an ambiguity separately from resolving it. Three reviewers independently challenged the same candidate using different cases.
- **Open question:** Does optional assistance improve a real campaign handoff without holding valid work or increasing reading burden?
- **Related records:** GDA-015 and [the comparison](../experiments/roadmap-p0/README.md)
