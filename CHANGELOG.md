# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-26

### Added
- **Development Strategy Review v7** — refactored `skills/development-strategy-review/SKILL.md` into a lean Fast-Path Core (-58% size, extracting deep guidance to `references/deep-review-guidance.md`), added optional read-only Pre-Review Evidence Sweep, Dialectical & Generative Mode, Memory-Aware Review, and Clean Role Separation uncoupling Forward Stage 5 authoring into `skills/using-sensemaking/references/forward-stage5-roadmap-authoring.md` (PRs #1494–#1496).
- **Pre-1.0 Surface Diet & Core-10 Ergonomics** — added the non-breaking Core-10 vs. Advanced-46 CLI Surface Guide in `cli-operations-v1.md`, trimmed `skills/using-sensemaking/SKILL.md` by 25% with a top Fast-Start callout and `references/reference-index-v1.md`, and expanded `--profile entrypoint` from 31 to 37 Skills (+5 Forward specialists + `development-strategy-review`, keeping `full` as default; PRs #1497, #1501, #1502).
- **Uncoached 2-Cycle External Construction Trial & Living Knowledge Compression (`GDA-007`, `GDA-014`, `GDA-015`)** — recorded Lesson 14 proving cold-start Cycle 1 → Cycle 2 handoff and DSR v7 Generative Unlocks on `deepseek-harness`, and executed the `GDA-007` Living Knowledge compression cycle (13 → 8 active/revised lessons; PRs #1498, #1503).

### Fixed
- **`continuity-reconcile-check` on Lightweight `continuity-init` Repos** — absent Forward/Adaptive projections now report as `optional_surface_absent` advisories (`clean: true`) when no `.sensemaking/knowledge/*.json` packs exist (PR #1499).
- **Living Knowledge `compression_advised` Signal** — excludes `superseded` lessons so compression cycles properly clear `compression_advised` to `false` (PR #1503).
- **Release Contract Validator** — `scripts/validate-release-contract.py` now supports both `1.0.0` GA and `1.0.0rc<N>` targets ahead of owner-authorized `1.0.0` GA release.

## [1.0.0-rc.5] - 2026-12-25

### Added
- **Living Developmental Responsibility Register (`GDA-001`, `GDA-002`)** — adds `.sensemaking/register/developmental-responsibilities.json` as a first-class durable store for developmental responsibilities and transition lineage, paired with `semantic responsibility-render`, `semantic responsibility-query`, `semantic continuity-init`, `semantic responsibility-add`, `semantic responsibility-transition`, and Build Loop / Development Strategy Review integration (PRs #1450, #1451, #1455, #1456, #1466).
- **Backward Nested Feedback Loop (`GDA-003`, `GDA-009`)** — adds `semantic responsibility-impact` to trace realized construction and verification outcomes back to upstream Forward stages and open responsibilities without automatic semantic mutation, verified via a 3-case fresh-agent behavioral test (3/3 PASS, 0 false reopenings; PRs #1457, #1458).
- **Living Developmental Knowledge, Substantive Reconciliation & Unified Status (`GDA-007`, `GDA-008`, `GDA-010`)** — adds `docs/developmental-knowledge.md` (with live compression exercised across 13 lessons), `semantic knowledge-lesson-add` / `revise` / `audit`, `semantic continuity-reconcile-check`, `semantic adaptive-supersede-draft`, self-describing `semantic cli-map`, unified read-only `semantic continuity-status`, on-demand Subsystem Living Artifacts (`docs/subsystems/`), and Partial/Full Forward divergence modes (PRs #1467–#1491).
- **Two-Repository External Trial, Uncoached Adoption & RC5 Qualification (`GDA-014`, `HIST-002`)** — records paired Sensemaking-vs-Ordinary two-cycle trials and two uncoached fresh-agent trials across `ThorStarlord/ohmygame` and `ThorStarlord/deepseek-harness`, synthesized in `docs/normal-use/2026-12-23-rc5-qualification-dossier.md` and `docs/normal-use/2026-12-25-gda014-uncoached-adoption-trial.md` (PRs #1460–#1464, #1485–#1487).

### Changed
- **Unified 3-Surface Continuity & Drift Check** — `development_brief.py` now checks drift across `.sensemaking/knowledge/`, `.sensemaking/register/`, `docs/development-brief.md`, and all four `docs/forward/*.md` stage views (`product-definition.md`, `product-design.md`, `product-architecture.md`, `roadmap.md`) from a single entry check (PRs #1453, #1454, #1459).
- **Developmental Feedback Methodological Guidance** — `skills/using-sensemaking/references/developmental-feedback.md` documents the empirical lesson that evaluating nested developmental feedback requires open Cycle 1 beneficiary outcomes and contradictory Cycle 2 reality signals rather than additive pre-scoped feature requests, and reinforces that Sensemaking continuity should remain lightweight and opt-in (PR #1462).

## [1.0.0-rc.4] - UNRELEASED

### Added
- **`semantic knowledge-query --operation continuity-context --digest`** — returns every current continuity record with its claim limit, reopening condition and any input a later record replaced, without history, reasoning or sources. `--complete` output grows with every revision and can exceed what an agent can read.

### Changed
- **Projection label and format changes (upgrade diff churn)** — generated continuity views changed labels across recent releases. `Pinned original sources` became `Pinned sources` when immutable evidence-file pins joined commit pins (PR #1420). Pins now render as `revision <sha>` or `immutable file at target revision`. Regenerating an older view rewrites these lines without any change in the records. A new projection, `docs/owner-decision-brief.md` (`semantic owner-brief-render`), adds a human-facing view and does not replace the stage views.
- **Compact continuity edges** — `continuity-prepare` now writes each edge with its subject claim's authority reference instead of a copy of the claim's full evidence list. The claim keeps the full pinned sources, so `verify_pins` is unchanged. `semantic continuity-compact --pack <file>` migrates an existing pack without renaming any claim or edge. Above 448 KiB `continuity-prepare` and `continuity-compact` warn you to roll over to a new pack file. Existing uncompacted packs still load.
- **Forward handoff ignores downstream build/verify state** — `forward-render` no longer requires a later Forward stage to consume `build` or `verification` developmental records that cite an earlier stage. Review findings must still be consumed.
- **Adaptive selection identity may change** — a superseding `adaptive_selection` may use a new `object_id` when the selected responsibility changes. `previous_state` and the `supersedes` edge keep the lineage.
- **`skill-compat`** — `sensemaking-skills skill-compat` compares installed Skill trees with the running CLI's own Skill source. It exits 1 with the reinstall and upgrade commands when they differ. Running `semantic adaptive-context` or `semantic continuity-context` as a command now prints the matching `knowledge-query --operation ... --complete` invocation.
- **Installed Skill links** — Skill links into repository-only material now use absolute GitHub URLs, and links between Skills are sibling-relative. Links resolve inside an external `setup-skills` install for the `entrypoint` and `full` profiles (`tests/test_installed_skill_links.py`).
- **Workspace query reads committed sources without a worktree** — a dirty-HEAD or off-revision `semantic workspace-query` build now reads the exact committed objects instead of creating a temporary `git worktree`. Its `workspace_index.build_source` is `committed_object_view` (previously `temporary_worktree`, which is now reserved for checkout-backed builds). Results and stored digests are unchanged.
- **Divergent Skill report names the differing files** — `setup-skills` refusals for an installed copy that has no install record now list which files are `modified`, `missing` or `extra` against the packaged tree, so an operator can inspect them before using `--force`. The read-only listing also appears under `--dry-run`; overwrite and `--update` behavior is unchanged.
- **Subtractive architecture pass** — reopens Version 1.0 development after the RC3 line so compatibility sediment can be removed without mutating a frozen candidate identity. Legacy workflow execution is explicit-only, workflow selection defaults to compatibility-only except the evidenced `docs-contract-reconciliation` subgraph, Campaign inspection remains available when strict recovery/target checks block continuation, and routine Campaign decision identifiers can be derived mechanically.

## [1.0.0-rc.3] - UNRELEASED

### Changed
- **Strategic Sensemaking normal-use observation guide** — turns the current normal-use validation posture into a lightweight, reusable observation discipline for breadth before convergence, frontier-candidate compression, proportional depth, semantic resume, BUILD-versus-unnecessary-inquiry, and Goal Fitness / qualification-frontier integrity; extends the existing normal-use evidence lane and explicitly adds no score, benchmark, experiment program, schema, tracker, runtime, or automatic strategy reopening.
- **Autonomous Terminal Mission Continuation v1 (Issue #473)** — extends `strategic-sensemaking-loop` with an explicit FULL AUTONOMY / FULL DELEGATION terminal-mission profile that continues across bounded responsibilities until the authoritative outcome is satisfied or a genuine stop boundary is reached; keeps Strategic Exploration Funnel breadth conditional on open/reopened Level 3, avoids forced three-path search and blind backlog execution, completes only decision-relevant vertical layers, supports mission-scoped construction-before-field-validation with synthetic-persona claim discipline, gates canonical/status promotion on verification + reconciliation, and preserves separately governed merge/release/deploy/Level-4/owner-preference authority. Adds no new top-level Skill, planner, permission engine, numeric optimizer, Campaign schema, or automatic protected-transition authority.
- **Strategic Exploration Funnel v1 (Issue #468)** — makes Level-3 repository exploration explicitly breadth→depth: map major product/control systems, scan within/across systems for deficiencies and opportunities, synthesize grounded frontier candidates, depth-drill only material finalists, and synthesize construction paths only after frontier depth; `strategic-sensemaking-loop` exposes a compact Strategic Exploration Summary when `ANALYZE/REOPEN_ANALYSIS` actually runs while explicitly skipping repository-wide breadth reanalysis during settled responsibility/execution/verification/reconciliation. No new artifact schema, numeric scoring, deterministic search tree/router, exhaustive file inventory, or mandatory opportunity-per-system behavior is added.
- **Value-Producing Action & High-Delegation v1 (Issue #465)** — strengthens the existing reversible-build/commission-omission guidance into a qualitative preference for the highest-value warranted and authorized action, adds a repository-scoped high-delegation envelope with protected-transition boundaries, allows independently warranted work to continue around a blocked gate without bypassing it, and makes consequential Level-3 alternatives/value visible through a compact Decision Trace; no numeric expected-value score, automatic action router, mandatory reversible build/experiment, permission engine, or merge/release authority expansion is added.
- **Strategic Sensemaking Loop Organization reconciliation (Issue #462)** — reconciles integrated Capability & Organization Tracer v0 evidence as `REAFFIRM`, adds optional read-only `organization inspect|role|skill-profile` guidance inside the existing `EXECUTE` boundary, and preserves `Organization Pattern != execution authority`, `role binding != actor allocation`, no mandatory Organization stage, no automatic Skill routing, and no worker/runtime expansion.
- **Capability & Organization Tracer v0 (Issue #459)** — adds a shipped read-only `organization` CLI surface, a non-authoritative Skill-capability facet overlay, and the first explicit Repository Change Cell role topology (Controller/optional Analyst/Builder/Verifier/Reconciler); it validates declared capability coverage and evidence-flow references while reusing the existing external execution boundary and adding no scheduler, worker pool, automatic role assignment, Skill router, Campaign schema change, or execution authority.
- **Strategic Sensemaking Loop v1 (Issue #452)** — adds the internal `strategic-sensemaking-loop` one-prompt front door for starting or resuming strategic repository episodes from durable artifacts; it conditionally composes strategic analysis, responsibility selection, real execution surfaces, returned-evidence reconciliation, and reserved-decision packets, skips already-completed stages, and adds no master artifact, deterministic planner/router, Campaign schema change, mandatory handoff choreography, or authority expansion.
- **Goal Fitness & Frontier Integrity v1 (Issue #449)** — prevents milestone/proxy inversion in `strategic-repository-analysis` by classifying objective role, testing goal fit against grounded governing intent, checking decision-relevant completion layers before downstream qualification/release frontier selection, and challenging path sets that share one downstream frame; adds a narrow inherited-responsibility prerequisite backstop in `using-sensemaking` and makes `owner-decision-capsule` fail closed on materially incomplete option sets without schema v3, numeric scoring, mandatory third paths, or a new runtime.
- **Strategic Hypothesis Admission v1 (Issue #446)** — corrects future-state evidence asymmetry in `strategic-repository-analysis`: present-state facts still require evidence, while coherent unbuilt futures may enter as grounded strategic hypotheses; opportunity-driven frontier admission, commission/omission symmetry, and reversible build-as-learning become explicit without schema v3, a new disposition, automatic path selection, or weakened implementation authority.
- **Experiment Responsibility Boundary v1 (Issue #441)** — diagnostic/domain Skills no longer manufacture experimentation responsibility from empirical uncertainty; Experiment Economy retains warrant selection; experiment-design now consumes warrant and emits backward-compatible canonical `experiment_plan` v2 with decision discrimination, qualitative total cost, proportional controls, and claim ceiling; analysis continuation recommendations require fresh warrant.
- **Experiment Economy & Proportional Rigor v1 (Issue #438)** — separates inquiry from experimentation, requires Experiment Warrant before experimental work, treats cheap reversible construction as a possible evidence source, counts total experiment overhead, applies minimum sufficient rigor and Confounder Warrant, and distinguishes normal-use product evidence from causal/research-grade evidence without adding experiment automation or scoring.
- **Strategic Repository Analysis Semantic Grounding v1 (Issue #435)** — adds the Strategicity Gate before Level-3 frontier/path formation, backward-compatible `schema_version: 2` grounding for frontier/path evidence and capability references, required path plausibility, and strategy-before-intervention ordering while preserving versionless v1 artifacts, semantic-agent ownership, and non-authoritative mechanical validation.
- **Decision Journey Productization v1 (Issue #432)** — adds read-only `journey inspect`, caller-selected strategic/responsibility/execution/reassessment context packs, authored `strategic_decision_delta` reference checking, change-impact-to-observed-closure comparison, static beginner guidance, and canonical end-to-end playbooks. Preserves `reconstruction != causal truth`, `context pack != router`, `decision delta != mechanical verdict`, `impact difference != failure`, and `guide suggestion != automatic selection`.
- **Strategic Continuity Refinement v1 (Issue #430)** — deepens the completed Strategic Continuity baseline with typed mechanical currentness observations (`SOURCE_IDENTITY_CHANGED`, `EVIDENCE_REF_MISSING`, `EVIDENCE_REF_CHANGED`, `GOVERNING_AUTHORITY_REF_CHANGED`), deterministic `strategy history` / `strategy graph` projections over explicitly supplied analyses/reconciliations, and optional lightweight path-transition identity/reconciliation effects; preserves `observation != semantic consequence`, `graph edge != causal truth`, `path transition != roadmap item`, and adds no planner, scheduler, numeric score, automatic strategic reopening, Campaign schema change, or authority transfer.
- **Policy Hierarchy Interface Clarification v1 (Issue #426)** — adds the non-authoritative Adaptive Semantic Control Architecture crosswalk, canonical policy-responsibility matrix, adjacent-policy ownership distinctions, and explicit Strategic Continuity -> Learning/Reconciliation -> strategic-reassessment bridge; preserves Policy Hierarchy v0 and Issue #416 as completed baselines and adds no policy layer, runtime, schema, score, automatic strategic reopening, or authority transfer.
- **Issue #416 terminal closeout** — records the qualified/integrated Strategic Continuity, Reconciliation/Reserved-Decision, Multi-Repository Strategic Sensemaking, and Change-Impact packages; returns Level 3 to `NO_CHANGE / NORMAL_USE_HANDOFF` with no active construction program.
- **Change-Impact Sensemaking v1 (Issue #416 Package D)** — adds `change-impact-analysis` / `change_impact_analysis` for evidence-grounded affected-surface, verification/reconciliation, authority, closure, and bounded follow-up analysis around contemplated/completed changes; reference occurrence does not become impact truth, follow-up does not become backlog/authorization, and cross-repository impact does not expand scope automatically.
- **Multi-Repository Strategic Sensemaking v1 (Issue #416 Package C)** — adds `multi-repository-strategic-analysis` / `multi_repository_strategic_analysis` for explicitly selected repository sets, capability ownership/overlap maps, boundary tensions, coherent allocation/construction paths, and qualitative comparison while forbidding automatic repository discovery, target-scope expansion, numeric ranking, and cross-repository transaction/orchestration authority.
- **Strategic Reconciliation & Reserved-Decision Surfaces (Issue #416 Package B)** — adds `strategic-repository-reconciliation`, `owner-decision-capsule`, `thesis-review-packet`, and `external-evidence-packet` Skills/artifacts with mechanical boundary validation; returned evidence does not mutate strategy automatically, owner packets do not make owner decisions, thesis packets do not ratify Level-4 changes, and external evidence does not become repository truth.
- **Strategic Continuity & Currentness v1 (Issue #416 Package A)** — extends `strategic_repository_analysis` with optional explicit analysis lineage, decision assumptions, path assumptions, and reassessment triggers; adds deterministic root `strategy inspect|paths|uncertainty|assumptions|compare|drift` projections that never rank, select, authorize, invalidate, or automatically reopen strategy.
- **Strategic Repository Sensemaking v1** — adds the supported `strategic-repository-analysis` Skill and `strategic_repository_analysis` artifact for current-system modeling, capability/limitation mapping, 0–5 materially real construction paths, qualitative comparison, decision-changing uncertainty, and strategic synthesis without deterministic path ranking or execution authority.
- **Repository evolution routing** — keeps `repo-sensemaker` diagnostic while routing high-level “what could this repository become / how could it be constructed?” questions to strategic repository analysis; construction paths are capability-level trajectories rather than backlogs.
- **Policy Hierarchy Completion v0 begins** — explicit owner direction closes synthetic StrategicPlanner testing as the active mode and starts construction of the missing middle semantic-control layers without adding a generic runtime.
- **Inquiry Policy v0** — adds a canonical agent-facing contract for deciding what to learn next, including `NO_INQUIRY_NEEDED`, smallest-sufficient-evidence selection, owner-intent/external-evidence boundaries, and explicit inquiry stopping rules.
- **Metareasoning Policy v0** — adds the qualitative control-move layer (`ACT / INQUIRE / CHALLENGE / EXPLORE / VERIFY / ESCALATE / STOP`) without a runtime controller, score, or automatic routing.
- **Exploration Policy v0** — adds qualitative iterative-search allocation (`EXPLOIT / EXPLORE / CHALLENGE / DIAGNOSE / RECOMBINE / RESTART / VERIFY / EXIT_SEARCH`) over existing evidence/provenance without a SearchState schema, search-tree service, branch score, or automatic routing.
- **Warrant / Choice Policy v0** — adds target-specific, defeasible adjudication for claims, responsibilities, actions, continuation, closure, protected transitions, and strategic directions; preserves `warrant != authority`, supports `NO_SELECTION`, and introduces no WarrantEngine, scalar score, or automatic chooser.
- **Learning / Reconciliation Policy v0** — adds explicit evidence-return reconciliation across claims, uncertainty, responsibility, continuation/closure, and strategic/thesis state with `NO_MODEL_CHANGE`; reuses existing durable surfaces and adds no belief database, LearningEngine, or automatic semantic state mutation.
- **Stable Strategic Alternatives consolidation** — reuses Strategic Repository Sensemaking v1 rather than adding a planner; `construction_paths` now supports 0–5 materially real alternatives, with zero valid for non-`BUILD` dispositions and `BUILD` still requiring a selected real path.
- **Adaptive Policy Coordinator v0** — completes Policy Hierarchy v0 with progressive policy composition: expose only decision-relevant policy questions, permit zero explicit policy layers for obvious bounded work, and collapse ceremony when decision value disappears; no router, score, state machine, automatic Skill/workflow selection, or coordinator state store is added.
- **Post-RC2 development reopened** — current source advances to `1.0.0rc3.dev0` while preserving the exact qualified RC2 source/tree/artifacts as immutable historical provenance.
- **Next development program** — owner direction authorizes bounded product construction around execution handoff/result evidence, release-authority auditing, external-executor interoperability, provenance publication, and deterministic execution projections without creating a semantic planner or scheduler.
- **Release Authority Auditor** — adds local source/target/Git/document/workflow reconciliation without manufacturing CI, publication, semantic-truth, or owner-authorization claims.
- **Execution Interface v1** — adds append-only execution handoff and worker-result companions plus `campaign working-context`; worker return remains evidence for parent reassessment rather than global closure.
- **External executor interchange** — adds integrity-bound generic handoff/result envelopes and an AI Software Factory GitHub-Issue/command projection with caller-selected workflow.
- **Explicit GitHub provenance publication** — adds preview-by-default Issue/PR comment publication with explicit `--publish`, environment-token isolation, deterministic markers, and duplicate suppression.
- **Cross-repository execution projection** — adds read-only prerequisite edges/layers from explicit `depends_on` / `release_after` relations without selecting an execution plan or authorizing parallel work.
- **Execution Interface & Agent-Factorization v1 closeout** — all planned capability packages integrated and feature-integrated `main` passed Product, Lab, and Release Candidate Distribution validation; the program returns to normal-use validation after closeout qualification.

### Fixed
- **Level-1 preflight timeout bound** — the runtime's Level-1 structural preflight (`validate-repo.py` over the whole repository) now allows up to 300 seconds instead of the shared 120-second subprocess default, so a slow-but-correct preflight on a loaded or slow machine does not fail closed. This is a liveness guard, not a correctness bound; the value is a fixed constant (no environment override). No control boundary, contract, or authority changes.

### Release status
- RC3 is development only; no RC3 candidate has been frozen or qualified.

## [1.0.0-rc.2] - 2026-09-18

### Changed
- **Release identity repair** — current repository development moves to `1.0.0rc2.dev0` while the next frozen candidate target is `1.0.0rc2`.
- **Relational release validation** — validators and distribution CI derive source/target identity from `pyproject.toml` and `release-v1.0.yaml` instead of hardcoding historical RC1.
- **Candidate immutability rule** — a qualified candidate version applies only to its exact source and artifact evidence; continued development must leave the frozen identity.

### Release status
- RC2 source identity is frozen as `1.0.0rc2`; qualification is exact-source evidence-bound and publication remains a separate owner-controlled transition.

## [1.0.0-rc.1] - 2026-09-13

### Added
- Reduced-scope `1.0.0-rc.1` release candidate with Campaign schema v2,
  deterministic migration, provenance, bundles, and package-boundary checks.
- Explicit generic Skill-format support with native harness and portability
  claims excluded pending real external evidence.

### Release status
- Exact source `70542d47412d98ee6dfae5de6df29bf271304568` was mechanically qualified as RC1.
- RC1 was not published to PyPI and was never final `1.0.0`.
- Continued development superseded RC1 as the identity of `main`; the historical qualification remains valid provenance for that exact source.
- Native-harness compatibility, portability, and semantic usefulness remained excluded/deferred under the reduced-scope support promise.

## [0.3.0] - 2026-09-09

### Added
- **Sensemaking Campaign control layer** — durable typed Campaign state, append-only transitions/trace, validated artifact admission, explicit agent-authored decisions, capability inspection, handoff/resume, evidence lineage, reconciliation reconstruction, and harness setup adapters.
- **Self-contained installed validation runtime** — wheel/sdist builds derive the canonical validator runtime from repository `scripts/`, `skills/`, and `docs/canonical-vocabulary.yaml`, so normal `campaign ingest` no longer requires a second Sensemaking source checkout.
- **Campaign schema v2 compatibility** — current artifacts emit schema v2; historical v1 Campaign artifacts can be deterministically migrated in memory and qualified through append-only migration receipts without rewriting historical bytes.
- **Durable target snapshot binding** — target-bound Campaigns persist sanitized repository identity, Git HEAD/tree, deterministic tracked/untracked worktree state, and transition source/destination snapshot digests; status/validation, lineage, and fresh-context handoff/resume fail closed on unrecorded target drift without turning provenance into semantic routing.
- **Real-harness qualification verifier** — `sensemaking_skills.external_qualification` verifies frozen real-harness evidence packages with exact candidate/target/runtime identity, SHA-256 binding, lifecycle checkpoints, fresh-context handoff/resume integrity, and explicit PASS/FAIL/INVALID dispositions.
- **Release-candidate distribution gate** — exact-head CI builds wheel and sdist, runs `twine check`, verifies exact artifact identities, clean-installs both distributions, checks schema-v2/core-lab boundaries, and uploads SHA-256-bound candidate artifacts.

### Changed
- **Product/lab split** — the shipped wheel contains only the Campaign product/runtime surface; retained research/experiment packages and their dependencies remain source-only lab infrastructure.
- **Release-version authority** — `[project].version` in `pyproject.toml` is the single literal release authority; runtime `sensemaking_skills.__version__` derives from installed distribution metadata.
- **CI authority** — Product Validation owns shipped-package, installed-wheel, repository-contract, and filesystem-security claims; Lab Validation owns retained source-only research claims.
- **Publishing workflow** — tagged builds use current GitHub Actions and run `twine check` before PyPI upload.
- **Version** — release authority advances from `0.2.2` to `0.3.0`.

### Claim ceiling
- `validator passed != semantic truth`
- `admitted evidence != warranted responsibility`
- `available capability != selected or authorized capability`
- `reconciliation evidence != semantic disposition`
- `lineage != semantic warrant`
- `handoff != semantic recommendation`
- `target snapshot bound != repository correct`
- `repository changed != repair succeeded`
- `target drift != automatic transition`
- `Skill copied to discovery root != harness observed/invoked Skill`
- `external qualification verifier PASS != semantic truth`

The repository contains the deterministic real-harness evidence verifier and its contract tests. A real-harness PASS result remains empirical evidence from a frozen external attempt; synthetic fixtures prove the verifier contract, not that such an empirical run has occurred.

## [0.2.2] - 2026-08-07

### Added
- **Skill trees shipped in the wheel** — the built wheel contains canonical `SKILL.md` trees under `sensemaking_skills/skill_trees/`, derived at build time from the authoritative repository-root `skills/` directory.
- **Drift detection in `setup-skills`** — installed skills are classified as `current`, `missing`, or `different`; divergent installed bytes are not overwritten without explicit `--force`.
- **Packaged-resource resolution** — `setup-skills` resolves source trees from installed package resources with a repository-root fallback for editable/source installs.
- **Installed-wheel distribution regression test** — fresh-wheel tests verify setup surface, packaged Skill bytes, and fail-closed drift behavior.

### Changed
- **Version bumped** from 0.2.1 to 0.2.2.

## [0.2.1] - 2026-05-25

### Added
- **CLI interface** with Click
  - `sensemaking-skills analyze`
  - `sensemaking-skills validate`
  - `sensemaking-skills test`
- **Source layout** under `src/sensemaking_skills/`.
- **CLI tests and documentation**.

### Changed
- Documentation was corrected to emphasize agent-native architecture and honest CLI boundaries.
- Packaging was reorganized for PyPI publication readiness.
- Version advanced from 0.2.0 to 0.2.1.

## [0.2.0] - 2026-05-25

### Added
- Honest documentation and packaging files.
- `setup.py`, `pyproject.toml`, `INSTALLATION.md`, and `GETTING_STARTED.md`.

### Changed
- Documentation was aligned with the actually implemented agent-native system.

## [0.1.0] - 2026-05-20

### Initial Release
- Agent-native diagnostic framework.
- Scenario 5 budget-exhaustion testing.
- Week 1 shadow-mode execution across 10 repositories.
- Repository sensemaking brief and workflow orchestration artifacts.
- Validation, bounded retry, and escalation behavior.

---

## Release posture

- **0.3.0** — first Campaign-based release baseline: shipped Campaign control layer, schema-v2 compatibility, durable target snapshot provenance, product/lab packaging separation, deterministic harness setup, installed validator runtime, and exact-head release qualification.
- **0.2.2** — wheel Skill-tree distribution repair.
- **0.2.1** — CLI/src-layout packaging.
- **0.2.0** — packaging/documentation foundation.
- **0.1.0** — initial agent-native framework.
- **Future 1.0.0** — stable release after broader runtime dogfood and compatibility evidence warrant stronger stability claims.