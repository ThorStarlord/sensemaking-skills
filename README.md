# Sensemaking Skills
[Start with a moment that felt wrong](START_HERE.md#something-feels-off) or [try a decision offline](START_HERE.md#try-a-decision-offline).
[Try a blind reading and see how it changed a story](docs/normal-use/consequence/README.md)

[Current long-horizon development brief](docs/development-brief.md)



[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

**Intended product direction (owner-ratified 2026-11-27):** **Long-Horizon Adaptive Strategic Development.** Sensemaking is a domain-general cognitive-development substrate enabling agents to develop valuable products and other endeavors through persistent understanding, prospective discovery, reflective strategic judgment, adaptive metareasoning and learning from consequential experience. Software product development is the flagship practical application. Reciprocal product and cognitive development is the intended outcome, not a demonstrated comparative or longitudinal benefit. See [ADR 0038](docs/adr/0038-long-horizon-adaptive-strategic-development.md) and the [current product strategy](docs/product-strategy.md).

**Long-term developmental vision (owner-ratified 2026-12-10):** [Generative Intellectual Agency](docs/product-strategy.md#level-4-reinterpretation-2026-12-10-generative-intellectual-agency). Sensemaking aspires to enable agents to originate valuable possibilities, invent productive arrangements, realize consequential accomplishments and expand the developmental potential of both the endeavor and the intellectual subject. [Construction as Generative Inquiry](docs/value-directed-continuous-construction.md#construction-as-generative-inquiry) develops the existing Continuous Construction is the Probe principle: worthwhile construction can reveal new understanding and possibilities, not only confirm or correct designs. This is an intended vision and practice, not a claim of demonstrated mastery or a new product category.

**What this repository implements today:** an ontology-grounded repository understanding and prospective reasoning specialization for coding agents. Its single public entrypoint is [using-sensemaking](skills/using-sensemaking/SKILL.md), with reviewed semantic knowledge, source-revision queries, Skills and optional separately authorized engineering work. ADRs [0029](docs/adr/0029-current-product-boundary.md), [0031](docs/adr/0031-persistent-semantic-stewardship.md) and [0034](docs/adr/0034-ontology-first-adaptive-sensemaking.md) still govern those implemented responsibilities within their evidence and authority limits. Equal conceptual standing for non-coding agents is an intended product principle, not a claim of current equal implementation maturity.

**Source version:** 1.0.0rc5.dev0
**Release target:** 1.0.0rc5 (post-RC4 development target)
**Historical candidates:** RC1 was qualified at `70542d47412d98ee6dfae5de6df29bf271304568`; RC2 was qualified at `c9b86138d3919c4fce87040f14161364a0c1c3a0`; RC4 is the exact qualified predecessor candidate at `d26521005f7ab6696e050844510ff0e3298f002b` and supplies no qualification to post-RC4 development bytes.
**Status:** post-RC4 RC5 development on integrated RC4 `main`; RC5 identity is development-only and requires a future fresh freeze/qualification before any RC5 candidate claim. RC4 is integrated; publication remains separately protected.
**Python:** 3.11+  
**Core runtime:** local-first; no server or cloud dependency

## How to use Sensemaking

**Start with an outcome, not an installation.** Open [START_HERE.md](START_HERE.md).
If your agent can read repository files, it can begin from the intended
`skills/using-sensemaking/SKILL.md` source and relevant sibling references,
without installing Python, Skills into a harness, or a Campaign. Use the
full pinned source repository when original evidence outside `skills/`
matters. The source distribution (sdist) also includes this direct-use entry
and the canonical Skill trees; extract it rather than install it for
source-only work. This is explicit source use, not native Skill execution,
a complete offline dependency closure, or a release qualification claim.

Use native Skill discovery when convenient and install the compatible CLI
when its mechanical capabilities are actually needed. Start from the smallest
surface that can answer the current question; do not traverse the whole
documentation or capability catalog.

| Need | Start here |
| --- | --- |
| **Delegate sustained strategic product development** | [Integrated long-horizon development](GETTING_STARTED.md#long-horizon-adaptive-strategic-development), through the single `using-sensemaking` entrypoint |
| Human installation / first use | [`GETTING_STARTED.md`](GETTING_STARTED.md) |
| Prepare an installed-Skill handoff for a target repository | `sensemaking-skills handoff --repo <target>`; see [`GETTING_STARTED.md`](GETTING_STARTED.md#prepare-a-first-use-handoff) |
| **Learn from engineering episodes**: recover relevant historical lessons and revisit them as the next decision changes | [Sensemaking Continuous Learning (SCL)](docs/adr/0035-sensemaking-continuous-learning.md) and the [first-use lesson recall](GETTING_STARTED.md#learn-from-prior-engineering-episodes-scl) |
| **Choose how to reason**: check question/method fitness and allocate intellectual effort without a second controller | [Adaptive Metareasoning System (AMS)](docs/adr/0036-adaptive-metareasoning-system.md) and [first-use example](GETTING_STARTED.md#regulate-reasoning-with-ams) |
| **Any repository request**: understand it, explore what it could become, choose a direction, or (when authorized) implement | [`skills/using-sensemaking/SKILL.md`](skills/using-sensemaking/SKILL.md), the single entrypoint |
| Optional downstream implementation in any repository, including ones without Sensemaking docs | the [portable construction reference](skills/using-sensemaking/references/portable-construction-loop-v1.md), loaded by `using-sensemaking` |
| Maintainers: resume a long-horizon or full-autonomy terminal mission directly | [`skills/strategic-sensemaking-loop/SKILL.md`](skills/strategic-sensemaking-loop/SKILL.md) (normally composed by `using-sensemaking`) |
| Maintainers: run Level-3 strategic analysis directly | [`skills/strategic-repository-analysis/SKILL.md`](skills/strategic-repository-analysis/SKILL.md) (normally composed by `using-sensemaking`) |
| CLI lookup | [`docs/cli-reference.md`](docs/cli-reference.md) |
| Maintenance / qualification | [`docs/operations-runbook.md`](docs/operations-runbook.md) |
| Advanced/current/historical references | [`docs/README.md`](docs/README.md) |

```text
normal path
= one entrypoint (using-sensemaking)
+ understanding before repository-wide selection
+ direct bounded work when the task is narrow
+ only the extra surface the decision actually needs

capability exists
!= capability belongs in the default cognitive path

complete Sensemaking outcome
!= code change
```

**Portable construction (optional, downstream):** when a warranted direction
is authorized for implementation, `using-sensemaking`'s
Architect -> Builder -> Reconcile instructions can guide an agent making
real changes in an unfamiliar repository with no `CLAUDE.md`, `AGENTS.md`,
`CONTEXT.md`, `.sensemaking/` pack or Sensemaking CLI. The active coding
agent still needs repository access, the correct authority and its host's
editing/verification tools. Discovery is host-dependent; optional local
agent-file pointers improve discoverability but are not execution gates.
The separate `docs/agents/build-loop.md` is this **repository's local
construction profile** and does not export its merge/test policy to
other projects. Long-horizon, multi-session work is continued by
`strategic-sensemaking-loop`, which `using-sensemaking` composes.

For substantial compound work, see the [integrated capability experiences](skills/using-sensemaking/references/integrated-capability-experiences-v1.md) and [optional domain context guidance](skills/using-sensemaking/references/context-guidance-v1.md). These are shipped with the entrypoint, not extra controllers, installation profiles or prerequisites. The examples connect real intellectual results to the next question; direct bounded work remains valid.

Specialized Skills remain directly invokable when their bounded responsibility
is explicitly the task. The full Skill catalogue, system atlas, policy
references, journey, Organization, semantic-architecture, and historical
surfaces are **advanced/reference material**, not prerequisites for normal use.

For the retained detailed control-architecture crosswalk, see `docs/adaptive-semantic-control-architecture-v0.md`; it is an advanced reference, not a required navigation step.

### Continuous learning: retain useful experience, not every event

[Sensemaking Continuous Learning (SCL)](docs/adr/0035-sensemaking-continuous-learning.md)
is an **owner-selected intended product capability**: every observable engineering
episode is eligible for proportionate learning consideration, while only
consequential, source-grounded experience needs durable retention. Product and
methodological lessons remain distinct. A later agent may retrieve, use,
qualify or **reject** historical experience after checking the original source,
current circumstances and authority.

For example, with a compatible source-installed CLI in a target repository:

```bash
sensemaking-skills semantic workspace-query --operation search \
  --search-kind lesson --query-text "query completeness evidence" --json
```

This is optional, exact-revision lexical **discovery** over reviewed records,
not an automated lesson extractor or a reliable semantic match. Add
`--include-lesson-context` when the question is phrased in terms of a lesson's
scope, conditions, counterevidence or reconsideration conditions rather than
its statement. Inspect `match_details[].matched_fields` to distinguish these
sources; a counterevidence hit does not support applying the lesson. A returned
candidate must be source-checked; no result does **not** imply there are no
lessons. The CLI is not required for ordinary agent work. Follow the
[human first-use guide](GETTING_STARTED.md#learn-from-prior-engineering-episodes-scl)
for the full question-to-feedback example. Independent later-agent benefit,
cross-episode methodological improvement and automatic learning remain
**unqualified**.

### Adaptive metareasoning: the right intellectual move, not more ceremony

[Adaptive Metareasoning System (AMS)](docs/adr/0036-adaptive-metareasoning-system.md)
is the **owner-selected intended cognitive-regulation capability** of the
existing using-sensemaking entrypoint. Its policies help an active agent judge
whether the governing question and method still fit the purpose, distinguish
misleading progress from valid inquiry, and choose a proportional next move
including direct action, reframing or stopping. See the [AMS design](docs/superpowers/specs/2026-11-12-adaptive-metareasoning-system-design.md)
and [implementation program](docs/superpowers/plans/2026-11-12-adaptive-metareasoning-system.md).

AMS and SCL cooperate but do not merge: **AMS chooses how to reason now; SCL
selectively retains and retrieves experience that might help later.** AMS has
existing agent-facing policies and ordinary execution tools, but reliable
independent question/method adaptation and comparative benefit remain
**not qualified**. No new controller, mode-ranking engine or mandatory
reflection phase has been implemented.

### Choose the lightest useful process

Sensemaking is the control discipline; a Campaign is the central **durable** Level-2 abstraction when persistent decision context is useful. Not every Sensemaking task needs Campaign state.

```text
clear + locally evidenced + one context
-> direct bounded work + relevant tests

understand a repository, or decide what it could become
-> apply using-sensemaking: semantic foundation first when none exists,
   possibility breadth before convergence; it can finish with no code change

repository/product future itself is open
-> using-sensemaking composes strategic-repository-analysis to model coherent
   construction paths before selecting a bounded responsibility

user wants a long-horizon episode to resume from one prompt
-> using-sensemaking composes strategic-sensemaking-loop
-> it reconstructs the current durable boundary and applies only the warranted stages

user delegates FULL AUTONOMY / FULL DELEGATION toward a terminal repository outcome
-> using-sensemaking with strategic-sensemaking-loop's autonomous terminal-mission profile
-> after each responsibility: verify/reconcile -> identify remaining difference -> continue when warranted

a prior strategic analysis exists and the repository has evolved
-> author a new analysis with explicit continuity when semantically warranted
-> use `strategy compare` / `strategy drift` for mechanical projection only
-> use `strategy history` / `strategy graph` when declared lineage is hard to reconstruct
-> typed currentness observations describe mechanical change, not semantic consequence
-> if later evidence is decision-changing, apply Learning / Reconciliation
-> reopen Level 3 only when warranted; drift alone does not require reanalysis

material completed-work or repair claim
-> stronger evidence / reconciliation / finding-specific verification when warranted

repository-specific decision state must survive fresh contexts,
agents, machines, or a long-running responsibility
-> Campaign durability is likely useful
```

The active agent qualitatively considers user supervision capability, desired delegation, decision complexity, consequentiality, and continuation complexity. These affect scaffolding, investigation rigor, verification, and durability; they are **not** scores, modes, or automatic routing inputs.

```text
more scaffolding != more visible machinery
desired delegation != granted authority
large task != Campaign required
high consequentiality != Campaign required
```

See `GETTING_STARTED.md` for the human first-use sequence and `skills/using-sensemaking/references/adaptive-guidance-v0.md` for the detailed agent-facing lens.

## Control architecture

Sensemaking now distinguishes four scopes of reasoning and durable state:

```text
LEVEL 4 — PRODUCT THESIS / STRATEGY REVISION
What product should this be, for whom, and why?
                    |
                    v
LEVEL 3 — STRATEGIC REPOSITORY EVOLUTION
What should change in the product/repository next?
                    |
                    v
LEVEL 2 — RESPONSIBILITY / CAMPAIGN
What bounded responsibility resolves the selected decision?
                    |
                    v
LEVEL 1 — EXECUTION
What concrete steps correctly perform the bounded work?
```

These are **reasoning/control scopes, not four runtime engines**. The active coding agent owns semantic judgment. Deterministic machinery owns only mechanically decidable representation, validation, provenance, persistence, integrity, identity, bounded conformance, and reconstruction.

Within those scopes, Policy Hierarchy v0 makes the middle control questions explicit—what to learn next, how much reasoning to spend, where iterative search effort should go, what specific target is warranted, and what explicit claims/uncertainties/responsibility/strategy should change after evidence returns—without requiring separate runtime engines. Inquiry, Metareasoning, Exploration, Warrant / Choice, and Learning / Reconciliation Policy v0 are canonical semantic contracts; Adaptive Policy Coordinator v0 exposes only the smallest decision-relevant composition. `NO_INQUIRY_NEEDED`, `NO_SELECTION`, `NO_MODEL_CHANGE`, and zero explicit policy ceremony are valid outcomes.

The governing rule is:

> **Lower levels may execute decisions delegated from higher levels, but they may not silently redefine commitments owned by the higher level.**

The current authority surfaces are:

- `docs/product-strategy.md` — Level-4 product thesis and strategic authority;
- `STATUS.md` — Level-3 Strategic Repository Evolution state;
- `docs/strategic-outer-loop.md` — canonical four-level control model;
- `docs/policy-hierarchy-v0.md` — canonical middle semantic-policy architecture between strategy and execution;
- `docs/strategic-state-contract.md` — Level-3 durable strategic-state contract;
- `docs/product-thesis-revision.md` — Level-4 revision and owner-ratification contract;
- `docs/sensemaking-campaign.md` — canonical Level-2 durable Campaign model;
- ordinary branch/task/test state — Level-1 execution evidence.

The Strategic Frontier is decision-relevant possibility state, **not a backlog**. Selecting a strategic boundary does not automatically authorize implementation. Level 3 may escalate a thesis-level contradiction to Level 4, but it does not silently rewrite the product thesis.

**Outer Loop v0 is now the frozen operational baseline.** Future outer-loop machinery is reopened only by concrete repository/product pressure or explicit owner direction; the existence of conceptual later steps is not a standing implementation roadmap.

## What the Version 1.0 target is intended to ship

The current development package supplies the **Level-2/Level-1 durable and mechanical substrate** used by the active agent. Its central durable Level-2 abstraction is a **Sensemaking Campaign**: a bounded engineering decision process that survives agent/session boundaries when continuation complexity warrants persistent state. Campaign availability does not make Campaign the universal entry point for Sensemaking.

The installed product includes:

- typed file-backed Campaign state and append-only history;
- validated artifact admission with exact byte/provenance binding;
- explicit agent-authored `advance`, `defer`, and `close` decisions;
- deterministic, unranked capability inspection;
- integrity-bound handoff/resume;
- evidence lineage and reconciliation reconstruction;
- durable target repository snapshot binding with drift detection;
- explicit harness setup adapters for generic Agent Skills, Claude Code, Codex, and OpenCode;
- Campaign schema v2 with deterministic v1 -> v2 representation migration;
- a build-derived canonical validator runtime;
- a deterministic real-harness evidence verifier for frozen external qualification attempts;
- a bounded mechanical Semantic Architecture substrate for repository observations;
- Campaign observability projections, Resume Capsule, replay/provenance graph, and portable integrity bundles;
- B7 semantic-reference resolution/audit over existing Campaign evidence/admission identities, rendered through `campaign semantic-state` and `campaign explain`.
- an additive execution handoff / worker-result companion that binds already-selected responsibility, authority, exact targets, required evidence, and returned worker claims without turning worker success into Campaign closure;
- a compact `campaign working-context` projection for high-delegation continuation without automatic next-action selection.
- a generic external-executor interchange plus an AI Software Factory GitHub-Issue projection that transports already-selected work without selecting a workflow or submitting execution.
- explicit, preview-by-default GitHub provenance publication with deterministic markers and duplicate suppression; publication remains a caller-authorized external mutation.
- a deterministic cross-repository execution projection that derives prerequisite layers only from explicit `depends_on` / `release_after` relations and never labels the projection an execution plan;
- Strategic Continuity v1 metadata for explicit analysis lineage, decision assumptions, reassessment triggers, optional governing-authority references, and lightweight path-transition identity, plus deterministic root `strategy` projections for inspect/paths/uncertainty/assumptions/compare/drift/history/graph without semantic selection or causal inference;
- strategic companion Skills/artifacts for evidence-return reconciliation, owner-reserved decisions, Level-4 thesis-review preparation, and external-evidence provenance without automatic state mutation or authority transfer;
- multi-repository strategic analysis over explicitly selected repositories, including capability ownership/overlap, boundary tensions, coherent allocation paths, and qualitative comparison without repository discovery or transaction orchestration;
- change-impact analysis over bounded contemplated/completed changes, identifying decision-relevant affected surfaces and verification/reconciliation consequences without automatic backlog generation or change authorization.
- Decision Journey Productization v1 read-only composition: `journey inspect`, caller-selected context packs, authored strategic decision deltas, anticipated-vs-observed impact/closure comparison, static beginner guidance, and canonical end-to-end playbooks; no router, planner, causal inference, or closure inference.

The Product Management domain pack (27 Skills, ADR 0028) is supported at the repository level as a set of repository-qualified capabilities. That is not a native-harness claim. Every `setup-skills` target installs all 70 Skills unless `--profile` or `--include` is given (see "Make Skills discoverable" below).

The Level-3/Level-4 Strategic Outer Loop foundation is currently a **repository documentation/authority architecture**, not a shipped autonomous strategic runtime. Installing the package does not create a `StrategicPlanner`, automatically rank the Strategic Frontier, revise product strategy, or generate Campaigns without agent judgment.

The shipped wheel deliberately excludes retained research-lab packages (`campaign_validation`, `campaign_accounting`, `exploratory_authorization`, `exploratory_execution`). Those remain source-only repository/lab infrastructure.

## Product boundary

Release scope and support claims are defined by [`docs/release-v1.0-contract.md`](docs/release-v1.0-contract.md).

The active coding agent owns semantic control:

- What responsibility is warranted?
- Which capability, if any, should be selected?
- Is execution authorized?
- What does evidence mean?
- Is durable Campaign state useful for this work?
- Should the Campaign advance, defer, or close when a Campaign exists?
- At Level 3, which strategic boundary, if any, is worth selecting next?
- Does new evidence require Level-4 thesis review rather than ordinary repository work?

Deterministic machinery owns mechanically decidable contracts:

- persistence and reconstruction;
- artifact validation/admission;
- provenance and exact-byte identity;
- target repository snapshot identity and drift detection;
- capability metadata/availability representation;
- bounded repository observations with declared scope/completeness/currentness;
- path containment and integrity checks;
- schema representation migration;
- handoff binding;
- manifest/domain cross-reference conformance;
- Campaign provenance projections and portable-bundle integrity;
- reference-resolution integrity under existing authoritative namespaces;
- release/evidence-package verification;
- deterministic local release-authority auditing over source/target/Git/current-doc/workflow identity without inferring CI qualification or publication.

The durable invariants include:

```text
warranted responsibility != available capability != authorized capability
validator passed != semantic truth
admitted evidence != warranted conclusion
lineage != semantic warrant
handoff != semantic recommendation
Skill copied to discovery root != harness observed or invoked Skill
verifier PASS != semantic truth
semantic profile valid != reasoning semantically correct
semantic map relation != architecture judgment
manifest valid != Skill should run
bundle valid != Campaign semantically correct
repository changed != repair succeeded
reference occurrence != reference resolution
reference resolved != current
reference audit pass != semantic truth
not_addressable != invalid
Campaign available != Campaign warranted
product thesis != strategic state
Strategic Frontier != backlog
strategic boundary selected != implementation authorized
Level-3 state != Level-4 strategy authority
```


### Decision journey quick start

Use the ```journey``` family when the problem is no longer one missing layer but reconstructing how already-authored decisions compose:

```text
sensemaking-skills journey guide --intent repository-future
sensemaking-skills journey guide --intent intellectual-development
sensemaking-skills journey context --profile strategic --strategy-artifact artifacts/strategic_repository_analysis.md
sensemaking-skills journey inspect --manifest artifacts/decision_journey.md --strategy-artifact artifacts/strategic_repository_analysis.md --workspace /path/to/CMP-1
sensemaking-skills journey delta --artifact artifacts/strategic_decision_delta.md --before /path/to/sra-1.md --after /path/to/sra-2.md
sensemaking-skills journey impact-closure --impact-artifact artifacts/change_impact_analysis.md --closure-artifact artifacts/change_evidence_closure.md
```

The caller explicitly selects the intent/profile and supplies the sources. The commands do not discover repositories, choose a capability, infer a next action, decide closure, or establish causal truth.

## Installation

Install the latest public PyPI distribution without treating it as the identity of current `main`:

```bash
python -m pip install sensemaking-skills
sensemaking-skills --version
```

The latest published distribution (`0.2.1`) contains no Skills and no `setup-skills` command; to use the Skills, install from source. Current source is `1.0.0rc5.dev0`, targeting the reduced-scope `1.0.0rc5` development line. For source/candidate inspection and Skill installation:

```bash
git clone https://github.com/ThorStarlord/sensemaking-skills.git
cd sensemaking-skills
python -m venv .venv
# activate the environment
python -m pip install -e .
```

## Campaign quick start when durability is warranted

A Campaign workspace should live outside the target repository. Use a Campaign when repository-specific decision state needs to survive agent/session boundaries or otherwise remain reconstructible; do not create one merely because a task is large or consequential. Pass `--target-repo` when you want durable repository identity and working-tree provenance:

```bash
sensemaking-skills campaign init \
  --workspace /path/to/campaigns/CMP-0001 \
  --campaign-id CMP-0001 \
  --mission "understand and repair the repository boundary" \
  --target-repo /path/to/target-repository

sensemaking-skills campaign status --workspace /path/to/campaigns/CMP-0001
sensemaking-skills campaign validate --workspace /path/to/campaigns/CMP-0001
```

Target inspection is mechanical only. Initialization records repository identity, Git HEAD/tree, and a deterministic worktree digest; it does not infer uncertainty, responsibility, capability selection, or authority.

### Admit a validated artifact

```bash
sensemaking-skills campaign ingest \
  --workspace /path/to/campaigns/CMP-0001 \
  --artifact /path/to/repository_sensemaking_brief.md
```

The installed package carries the canonical validator runtime. `--framework-root` remains an explicit development/compatibility override and fails closed if invalid.

### Record an explicit agent decision

```bash
sensemaking-skills campaign advance --help
sensemaking-skills campaign defer --help
sensemaking-skills campaign close --help
```

These commands persist an agent-authored semantic decision. They do not infer the decision from validator output or repository drift.

### Inspect lineage and reconciliation

```bash
sensemaking-skills campaign lineage --workspace /path/to/campaigns/CMP-0001
sensemaking-skills campaign history --workspace /path/to/campaigns/CMP-0001
sensemaking-skills campaign reconciliation --workspace /path/to/campaigns/CMP-0001
```

Target/evidence lineage records provenance; it does not prove a repository change was correct.

## Campaign observability and fresh-context reconstruction

The additive observability surface projects existing Campaign v2 state without becoming a semantic router:

```bash
sensemaking-skills campaign inspect --workspace /path/to/campaigns/CMP-0001
sensemaking-skills campaign explain --workspace /path/to/campaigns/CMP-0001 --ref T1
sensemaking-skills campaign diff --workspace /path/to/campaigns/CMP-0001 --from-transition T1 --to-transition T2
sensemaking-skills campaign resume-context --workspace /path/to/campaigns/CMP-0001
sensemaking-skills campaign replay --workspace /path/to/campaigns/CMP-0001 --at-transition T1
sensemaking-skills campaign graph --workspace /path/to/campaigns/CMP-0001 --format mermaid
```

`resume-context` is a deterministic **Resume Capsule**. It reconstructs durable declared state and optional companion references; it does not emit a recommended next action.

Replay is intentionally bounded by Campaign schema v2: it reconstructs transition prefixes and recorded evidence, not historical full-state snapshots that were never stored.

## Optional cross-Skill semantic companion

A Campaign can carry an append-only semantic-reference companion without changing Campaign schema v2:

```bash
sensemaking-skills campaign semantic-state-append \
  --workspace /path/to/campaigns/CMP-0001 \
  --entry-id S1 \
  --source-skill repo-sensemaker \
  --artifact-ref repository_sensemaking_brief.md \
  --claim-ref C1

sensemaking-skills campaign semantic-state --workspace /path/to/campaigns/CMP-0001
```

Repository-bound Campaigns derive the companion target identity from the current TargetSnapshot digest. Targetless Campaigns require an explicit `--target-ref`.

The companion carries artifact/evidence/claim/uncertainty provenance references, not hidden chain of thought. Its hash chain can establish structural integrity, not semantic truth.

B7 adds a separate outbound reference audit. `campaign semantic-state` reports chain diagnostics plus reference-audit totals/details, while `campaign explain --ref` can render the audit result for matching semantic-companion references. Existing Campaign evidence/admission authority is reused rather than duplicated.

The audit distinguishes `resolved`, `dangling`, `ambiguous`, and `not_addressable`, and keeps addressability separate from semantic meaning. Opaque legacy/claim/profile references remain informational when no authoritative resolver exists.

```text
not_addressable != invalid
resolved != current
reference resolution != semantic support
```

B7 does not change Resume Capsule behavior or Campaign schema v2.

Phase 10 separately retained `semantic_reasoning_profile` as an **optional** companion audit/reconstruction artifact; the profile is not mandatory and is not promoted into Campaign artifact admission.

## Mechanical Semantic Architecture CLI

The installed package provides mechanically bounded repository probes:

```bash
sensemaking-skills semantic probe \
  --repo /path/to/repo \
  --target-ref sha:abc123 \
  --kind python-imports \
  --output /tmp/imports.json

sensemaking-skills semantic probe \
  --repo /path/to/repo \
  --target-ref sha:abc123 \
  --kind manifest-dependencies \
  --output /tmp/dependencies.json

sensemaking-skills semantic probe \
  --repo /path/to/repo \
  --target-ref sha:abc123 \
  --kind exact-search \
  --pattern "needle" \
  --output /tmp/search.json
```

Current v0 probe families are regular-file containment, Python import syntax, supported manifest dependency declarations, and exact UTF-8 literal search.

Probe observations preserve source/method, target ref, scope, completeness, currentness, and evidence refs. They do not turn imports into architecture violations, dependency declarations into runtime-use claims, or zero exact matches into universal absence.

### Bounded Repository Semantic Map

One or more probe outputs can be combined without inventing architecture:

```bash
sensemaking-skills semantic map-build \
  --map-id MAP-1 \
  --target-ref sha:abc123 \
  --observations /tmp/imports.json \
  --observations /tmp/dependencies.json \
  --output /tmp/semantic-map.json
```

The v0 map uses generic repository locators and `DERIVED` mechanical relations. It rejects mixed target refs and explicitly remains incomplete.

## Skill Contract Manifests and Domain Packs

Repository-owned `skill-manifests/` make a Skill's deterministic shell machine-readable: identity, domain, declared responsibilities, canonical inputs/outputs, shared semantic concepts, and repository mutation declaration.

`domain-packs/` currently provides reference manifests for a bounded Engineering slice and the completed Product Management migration.

Conformance can be checked with:

```bash
sensemaking-skills semantic conformance \
  --manifests-dir skill-manifests \
  --domain-packs-dir domain-packs \
  --repo-root .
```

Conformance rejects missing Skill files, duplicate IDs/list values, unknown canonical semantic concepts, pack/manifest mismatches, and fields that would imply semantic truth/routing authority.

A valid manifest does not mean the Skill is warranted for the current task.

## Portable Campaign bundles

Campaign workspaces can be exported as exact-byte integrity bundles:

```bash
sensemaking-skills campaign bundle-export \
  --workspace /path/to/campaigns/CMP-0001 \
  --output /path/outside/workspace/CMP-0001.zip

sensemaking-skills campaign bundle-verify --bundle /path/CMP-0001.zip
sensemaking-skills campaign bundle-import --bundle /path/CMP-0001.zip --workspace /new/path/CMP-0001
```

Bundles contain exact workspace bytes plus a deterministic SHA-256/size manifest. Verification rejects unsafe paths, symlinks, duplicate/undeclared/missing files, digest/size mismatch, and unsupported format/version. Export destinations inside the source workspace are rejected.

Bundle integrity does not establish semantic Campaign correctness or prove the original target repository remains available.

## Handoff and resume

```bash
sensemaking-skills campaign handoff --workspace /path/to/campaigns/CMP-0001
sensemaking-skills campaign resume --workspace /path/to/campaigns/CMP-0001
```

A handoff reconstructs durable context; it does not recommend the next semantic action. Target-bound fresh-context resume verifies that the live target repository still matches the durable current snapshot.

## Make Skills discoverable to coding-agent harnesses

Harness selection is explicit; Sensemaking Skills does not auto-detect the running agent.

```bash
sensemaking-skills setup-skills --target generic --scope user
sensemaking-skills setup-skills --target claude --scope user
sensemaking-skills setup-skills --target codex --scope user
sensemaking-skills setup-skills --target opencode --scope user
sensemaking-skills setup-skills --target claude --scope project --project-root /path/to/repo
```

With no `--profile` flag every packaged Skill is installed (70). `--profile entrypoint` installs the 31-Skill dependency-closed profile, and `--include product-management` adds the 27 Product Management Skills. Setup reports installation availability of active workflows per location. That is not liveness and not execution authority. See `GETTING_STARTED.md`.

Setup preserves drift protection. Copying a Skill into a discovery root is not evidence that a harness observed or natively invoked it.

**Global versus project-local roots.** A `--scope user` root is shared by every project on the machine. Updating it from one checkout changes the Skills that all other projects load, even when those projects run an older CLI. If a project pins its own CLI revision, install with `--scope project --project-root <repo>`. After any CLI or Skill update, check that the two match:

```bash
sensemaking-skills skill-compat --target claude --scope user
```

On a mismatch it exits 1 and prints the reinstall command (`setup-skills ... --update`) and the CLI upgrade command. Package versions do not change between development commits, so it compares the installed trees' bytes, not version strings.

## Campaign schema compatibility

Current Campaign artifacts use **schema version 2**. Historical v1 artifacts are accepted only through deterministic one-way representation migration. Migration does not reinterpret evidence, select work, or grant authority.

The optional semantic companion and B7 audit remain workspace-level/additive behavior and do not introduce Campaign schema v3.

## Semantic Architecture development policy

Phase 10 already ran a bounded real-repository common-envelope experiment and retained `semantic_reasoning_profile` as an **optional** companion (**Outcome A**).

The subsequent owner-authorized policy is build-first: additional empirical experiments may be deferred while a concrete missing capability has a clear mechanical contract. Mechanical verification remains continuous.

The **Construction Diminishing-Returns Gate** stops further speculative construction when architecture can no longer resolve competing designs, formalization outpaces consumption, maintenance dominates capability growth, or the decisive question becomes behavioral value rather than mechanical correctness.

The Strategic Outer Loop uses the same discipline: higher-scope concepts should first be carried by existing authority surfaces, and new deterministic machinery must not be added merely to mirror the conceptual model.

See `docs/semantic-architecture/README.md`, `docs/semantic-architecture/implementation-plan.md`, `docs/semantic-architecture/build-first-policy.md`, and `docs/semantic-architecture/b7-semantic-reference-audit-design-preflight.md`.

## Real-harness qualification

The package includes `sensemaking_skills.external_qualification`, the **real-harness qualification verifier** for frozen evidence packages from actual coding-agent harness runs. A synthetic fixture can prove the verifier contract but cannot manufacture real-harness origin evidence.

Repository, semantic, PM, and installed-wheel qualification do not substitute for required native-harness/portability evidence when a stronger support claim depends on it.

## Release qualification

v0.3 release candidates are qualified on the exact PR head by three complementary authority lanes:

1. **Product Validation** — Python 3.11/3.12 Campaign product, installed wheel, repository contracts, and filesystem security.
2. **Lab Validation** — retained source-only research/lab suites, separate from shipped-product authority.
3. **Release Candidate Distribution** — wheel + sdist build, exact artifact/install assertions, installed validator runtime, and candidate digests.

Tagged publication remains a separate owner action.

## What this is not

- Not a centralized semantic router.
- Not an autonomous project manager.
- Not an `OuterLoopEngine` or deterministic `StrategicPlanner`.
- Not an automatic Strategic Frontier ranking system.
- Not an automatic product-thesis revision mechanism.
- Not a universal planner or capability-ranking engine.
- Not a universal semantic-reference registry.
- Not a semantic truth validator.
- Not a currentness inference engine.
- Not a complete repository knowledge graph.
- Not a cloud service.
- Not automatic external mutation authority.
- Not a claim that copied Skills were observed or invoked by a harness.
- Not a mechanism for silently rebinding an existing Campaign to a different target repository.
- Not an automatic selector that turns expertise/complexity/consequentiality into Campaign or workflow choices.

## Repository structure

```text
src/sensemaking_skills/
  campaign_semantics/       typed Campaign contracts + schema evolution
  campaigns/                durable workspace/service/admission/lineage/target snapshots/bundles
  semantic_architecture/    bounded probes/map/state/reference-audit/conformance substrate
  semantic_cli.py           mechanical semantic CLI registration
  campaign_observability_cli.py Campaign projections/companion/reference audit/portability
  external_qualification.py frozen real-harness evidence verifier
  skill_trees/              build-derived installed Skill trees
  validator_runtime/        build-derived installed validator runtime
skills/                     canonical agent-native Skill sources
skill-manifests/            repository-owned deterministic Skill interface manifests
domain-packs/               repository-owned domain reference manifests
scripts/                    canonical validation/probe tooling
tests/                      product, installed-wheel, integration, and retained-lab tests
docs/                       canonical product, strategic, semantic architecture, release, and runbook docs
experiments/                retained research evidence/lab material
```

## Canonical documentation

Read the repository from higher-scope authority into bounded execution. For ordinary usage, start with the audience map near the top of this README rather than reading this entire authority list.

- `GETTING_STARTED.md` — canonical human how-to-use entry point and first-use walkthrough.
- `skills/using-sensemaking/SKILL.md` — canonical agent-facing usage instructions.
- `skills/using-sensemaking/references/adaptive-guidance-v0.md` — detailed qualitative scaffolding/rigor/durability guidance for the active agent.
- `docs/agent-workflow-golden-path-v1.md` — canonical Campaign workflow-composition reference; static guidance only.
- `docs/product-strategy.md` — Level-4 product thesis, boundary, hypotheses, and strategic authority.
- `STATUS.md` — current Level-3 Strategic Repository Evolution state and cross-program status.
- `docs/strategic-outer-loop.md` — canonical four-level control model and Level-3/Level-4 relationship.
- `docs/strategic-state-contract.md` — Level-3 durable strategic-state contract.
- `docs/product-thesis-revision.md` — Level-4 strategy revision and owner-ratification contract.
- `docs/product-operating-model.md` — value stream, responsibility ownership, governance, delegation, and escalation.
- `docs/agent-native-operating-workflow.md` — Level-2 agent-native responsibility/Campaign operating map.
- `docs/operations-runbook.md` — current operator-facing operations and qualification runbook; checked-in workflows remain executable authority.
- `docs/sensemaking-campaign.md` — canonical durable Campaign product model.
- `docs/campaign-target-snapshot.md` — target provenance and drift contract.
- `docs/campaign-observability-and-portability.md` — observability, semantic companion, B7 reference audit, Resume Capsule, replay/graph, and bundles.
- `docs/semantic-architecture/README.md` — Semantic Architecture index; orthogonal semantic/layer view.
- `docs/semantic-architecture/implementation-plan.md` — build-first semantic roadmap.
- `docs/semantic-architecture/build-first-policy.md` — diminishing-returns gate.
- `docs/semantic-architecture/build-first-handoff.md` — B1–B7 exact-head qualification handoff.
- `docs/semantic-architecture/b7-semantic-reference-audit-design-preflight.md` — B7 design authority and resolver/abort contract.
- `docs/semantic-architecture/mechanical-semantic-substrate.md` — probes/map/state contracts.
- `docs/semantic-architecture/skill-contract-manifests-and-domain-packs.md` — manifest/domain conformance.
- `docs/product-management/capability-migration-matrix.md` — completed PM capability migration/maturity ledger.
- `docs/product-management/qualification-levels.md` — PM qualification policy.
- `docs/product-lab-boundary.md` — shipped product vs retained lab boundary.
- `docs/external-golden-path-verifier.md` — real-harness evidence verification protocol.
- `docs/strategic-repository-evolution-audit-2026-09-11.md` — current Level-3 repository-wide audit and Outer Loop v0 freeze decision.

Historical milestone runbooks are retained for reconstruction only and are not current operational authorities.

## Development

For the current locally reproducible Product Validation, Lab Validation, release-candidate, repository-contract, installed-wheel, filesystem-security, Campaign, and strategic-state commands, use `docs/operations-runbook.md`. The checked-in workflows remain executable CI authority:

```text
.github/workflows/validation.yml
.github/workflows/lab-validation.yml
.github/workflows/release-candidate.yml
.github/workflows/publish.yml
```

The release version is declared only in `pyproject.toml`; `sensemaking_skills.__version__` derives it from installed distribution metadata.

License: MIT.