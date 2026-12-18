# Forward development — Product architecture and alignment

Repository: **ThorStarlord/sensemaking-skills**

Generated from exact indexed typed continuity records. Do not edit this view.
Update reviewed records through the existing Steward lifecycle and regenerate.
Original authority prevails; source attribution is not independent authentication,
and no record, issue or projection grants action authority.
Missing records mean not assessed, not absent.

Owner-ratification queue: empty.

This view includes the active layer record, its consumed records and context, linked developmental records and retained alternatives.
Record IDs, original pinned source revisions and content-addressed evidence identify this view's inputs;
the rendering does not include its own enclosing commit ID.

## Active product-architecture record

### sensemaking-product-architecture

- Record: `stage:c4a4eef04bc6fab91e04d785`
- Forward stage: product-architecture; standing: **active**
- Statement: The Forward chain is realized as portable Skill text plus optional supporting machinery. \`using-sensemaking\` remains the single controller and contract; stage Skills under \`skills/\` produce typed records; authored JSON packs carry source-pinned forward\_stage and developmental\_state records; the local semantic CLI provides preparation, validation, indexing, query and deterministic render/check operations; generated docs under \`docs/forward/\` are projections only. Direct JSON/file reading and source inspection remain available without the CLI. No second controller, automatic router or isolated per-stage store is introduced; the CLI/store is a supporting surface, not a mandatory authority.
- Effect: Defines the actual mechanisms, optional CLI/store boundary and non-controller limits that realize the revised design.
- Claim ceiling: Architecture description at this revision; independent review is recorded separately; not release qualification, semantic truth or implementation authority.
- Previous state: stage:3f75f2f77e11bf240f1547b3
- Consumes: stage:a2c49ec7684bcfec3c8a9d92, devstate:593fe3afb8b6575f6b350146, devstate:0144b6b86d06dba5cb7d88ae, devstate:3d38dcea1db7eb55731d8648, devstate:4d730236f7c925a6251978c8, devstate:9b9c167147b92ce93f15eaab, devstate:4eb3c9addd74ebc1e5d5ee57, devstate:b3d469c3de20f90bea6835bf, devstate:c8c6c9c88256c323fa9693bf
- Pinned sources:
  - `skills/using-sensemaking/SKILL.md` line 8, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `2fc8c7437169ed24ea5aa0fbc348e6e803745c3f732ec172c236615c3c92e2c6`)
    — It needs no \`CONTEXT.md\`, index or CLI
  - `START_HERE.md` line 7, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `861e94582379b5b837b9dffac7d96cc4588e7efa707b275c6e360c56dea8625f`)
    — You do not need to install Python, a CLI, a Skill profile, or a Campaign
  - `CONTEXT.md` line 398, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `e2cd83392aefb41358535d3ef035e9b8cd22b5b0a1ad81713d5d64907839afe4`)
    — The \*\*core CLI/package is local-first\*\*
  - `src/sensemaking_skills/semantic_architecture/continuity.py` line 32, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `3cbcd67662f19243401f07eaca225a69fbc57bf09c996ab7a8a15cb88c4dc515`)
    — FORWARD\_STAGES = \{"product-definition", "product-design", "product-architecture", "development-roadmap"\}
  - `src/sensemaking_skills/semantic_architecture/forward_projection.py` line 273, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `0e96aaf5952b24cd4c11a319597abb28a46ddbdfe74bedaccfe3bc94627e6d63`)
    — def project\_forward\_view(db\_path: Path, \*, repository: str, target\_ref: str, view: str) -\> str:
  - `src/sensemaking_skills/semantic_cli.py` line 412, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `6e976efc48ca495d8087601209bc83a0fdc60fc4ab8bfc99198ff47b7dd3b348`)
    — def semantic\_forward\_render(
  - `skills/using-sensemaking/SKILL.md` line 159, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `2fc8c7437169ed24ea5aa0fbc348e6e803745c3f732ec172c236615c3c92e2c6`)
    — The active agent remains the single controller;

## Consumed records and context

### generative-agency

- Record: `intent:407e6a246e09399bffc05d90`
- Owner intent; standing: **recorded\_ratification**
- Statement: Develop generative intellectual agency as a longer-horizon vision, not evidence of realized mastery.
- Role: goal
- Owner attribution: Repository-recorded authority assertion, not independently authenticated human evidence.
- Consumes: none

### generative-ecosystem

- Record: `intent:3e9f0ab169b5fac1b1740ced`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: Keep Generative Ecosystem exploratory or lightweight rather than a heavy mandatory commitment unless strictly needed.
- Role: preference
- Owner attribution: Direct owner guidance received on 2026-12-18, which explicitly delegated the five remaining continuity questions as implementation and ADR-reconciliation details; recorded without claiming independent authentication.
- Consumes: none

### inheritance-scope

- Record: `intent:a47d851a938dc585c2af2f18`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: Preserve consequential rejected/deferred alternatives and their reconsideration conditions in the knowledge store.
- Role: value
- Owner attribution: Direct owner guidance received on 2026-12-18, which explicitly delegated the five remaining continuity questions as implementation and ADR-reconciliation details; recorded without claiming independent authentication.
- Consumes: none

### parallel-competencies

- Record: `intent:95ff86bda5e5b8375933636b`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: Keep parallel-competencies exploratory or lightweight rather than a heavy mandatory commitment unless strictly needed.
- Role: preference
- Owner attribution: Direct owner guidance received on 2026-12-18, which explicitly delegated the five remaining continuity questions as implementation and ADR-reconciliation details; recorded without claiming independent authentication.
- Consumes: none

### reciprocal-development

- Record: `intent:a2bd4f32219cfc83ee13d866`
- Owner intent; standing: **recorded\_ratification**
- Statement: Both the domain and the agent’s attributable intellectual capabilities should develop through consequential work.
- Role: value
- Owner attribution: Repository-recorded authority assertion, not independently authenticated human evidence.
- Consumes: none

### representation-choice

- Record: `intent:23716c1f1673209c96d64755`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: Keep typed semantic records primary and Markdown deterministically projected, while letting agents read source code directly for normal work.
- Role: preference
- Owner attribution: Direct owner guidance received on 2026-12-18, which explicitly delegated the five remaining continuity questions as implementation and ADR-reconciliation details; recorded without claiming independent authentication.
- Consumes: none

### retention-threshold

- Record: `intent:4a1e983b9348dc976e1055d6`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: A no-change disposition suffices on no-op tasks; emit full transitions on consequential changes.
- Role: preference
- Owner attribution: Direct owner guidance received on 2026-12-18, which explicitly delegated the five remaining continuity questions as implementation and ADR-reconciliation details; recorded without claiming independent authentication.
- Consumes: none

### separate-product-state

- Record: `intent:eae8cbda45fff817b4937692`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: Repository developmental state is distinct from the history of the owner intent artifact.
- Role: constraint
- Owner attribution: Direct user technical commission received by acting agent on 2026-12-17; excerpt retained by this agent, not independently authenticated.
- Consumes: none

### single-controller

- Record: `intent:46586757da01e125aa8d75c0`
- Owner intent; standing: **recorded\_ratification**
- Statement: Keep using-sensemaking as the sole public agent-native controller; specialized Skills retain their responsibilities.
- Role: constraint
- Owner attribution: Repository-recorded authority assertion, not independently authenticated human evidence.
- Consumes: none

### software-first

- Record: `intent:0b53bdebd47d011f0e4e0a52`
- Owner intent; standing: **recorded\_ratification**
- Statement: Prioritize software product development while retaining a domain-general cognitive core.
- Role: preference
- Owner attribution: Repository-recorded authority assertion, not independently authenticated human evidence.
- Consumes: none

### stewardship

- Record: `intent:2ef4435bd0dfa2f109cb2ede`
- Owner intent; standing: **recorded\_ratification**
- Statement: Maintain adequate source-grounded semantic knowledge under explicit knowledge-edit authority in sustained development without imposing exhaustive per-task ceremony.
- Role: commitment
- Owner attribution: Repository-recorded authority assertion, not independently authenticated human evidence.
- Consumes: none

### sustained-development

- Record: `intent:7a3437049ed8a84ad2f70888`
- Owner intent; standing: **recorded\_ratification**
- Statement: Develop worthwhile endeavors through sustained strategic and cognitive activity within delegated authority.
- Role: purpose
- Owner attribution: Repository-recorded authority assertion, not independently authenticated human evidence.
- Consumes: none

### typed-projection

- Record: `intent:379b3d86205081fa985890d7`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: For this commissioned capability, Markdown is a projection of typed semantic records, not the communication medium itself.
- Role: constraint
- Owner attribution: Direct user technical commission received by acting agent on 2026-12-17; excerpt retained by this agent, not independently authenticated.
- Consumes: none

### sensemaking-product-definition

- Record: `stage:f5be164de9f9946d46dbc6dd`
- Forward stage: product-definition; standing: **active**
- Statement: Sensemaking Skills serves owners and coding agents undertaking sustained software work. Its canonical deliverable is the portable \`using-sensemaking\` Skill and its specialist Skills, usable from original repository sources without installation, an index or a CLI. A local semantic CLI, source-pinned typed continuity records and deterministic projections are an optional supporting surface for configured repositories; agents author the records and mechanically pin selected excerpts. The domain is software-first with a retained domain-general cognitive core. The product is not an automatic planner, router, second controller, qualification authority or guarantee of semantic truth.
- Effect: Defines the canonical portable Skill, optional continuity/CLI surface, software-first with domain-general core, and non-authority/controller boundary for design.
- Claim ceiling: Product definition at this revision; not a market, qualification, implementation or owner-ratification claim.
- Previous state: stage:c7c4aef2c10aaf294039e284
- Consumes: intent:0b53bdebd47d011f0e4e0a52, intent:23716c1f1673209c96d64755, intent:2ef4435bd0dfa2f109cb2ede, intent:379b3d86205081fa985890d7, intent:3e9f0ab169b5fac1b1740ced, intent:407e6a246e09399bffc05d90, intent:46586757da01e125aa8d75c0, intent:4a1e983b9348dc976e1055d6, intent:7a3437049ed8a84ad2f70888, intent:95ff86bda5e5b8375933636b, intent:a2bd4f32219cfc83ee13d866, intent:a47d851a938dc585c2af2f18, intent:eae8cbda45fff817b4937692, devstate:3d38dcea1db7eb55731d8648, devstate:4d730236f7c925a6251978c8, devstate:9b9c167147b92ce93f15eaab, devstate:4eb3c9addd74ebc1e5d5ee57, devstate:b3d469c3de20f90bea6835bf, devstate:c8c6c9c88256c323fa9693bf

### sensemaking-product-design

- Record: `stage:a2c49ec7684bcfec3c8a9d92`
- Forward stage: product-design; standing: **active**
- Statement: A maintainer or coding agent explicitly commissioning the Forward sequence can inspect a compact source-pinned chain and see what the product is, what design and architecture were chosen, which alternatives remain live and what would reopen them, and what the next bounded step is. A later agent can recover the same chain without the conversation, inspect original sources, and correct or stop a stage. Ordinary repository work remains direct source reading and lightweight guidance; the Forward chain is used only for an explicit commission. The experience must also hold for a changed case: a target without a CLI or index uses the portable Skills directly; pending owner intent remains visible rather than settled; a missing source or failed review blocks or qualifies the relevant claim; and a returned or rejected stage leaves its typed alternative and reconsideration trigger intact. Stage records remain agent-delegated decisions; the owner can inspect and correct them, but this design does not encode a per-stage owner-ratification gate.
- Effect: Defines the intended owner/agent experience, ordinary practice, changed cases, delegated correction boundary and review requirement.
- Claim ceiling: Design choice; no adequacy, implementation, owner-ratification or comparative benefit claim.
- Previous state: stage:3681dce17f9db03d519b5a0c
- Consumes: stage:f5be164de9f9946d46dbc6dd, devstate:0144b6b86d06dba5cb7d88ae

### product-design-adequacy

- Record: `devstate:593fe3afb8b6575f6b350146`
- Developmental state (adequacy; review); standing: **reviewed**
- Statement: The revised Forward design is adequate only for a bounded mechanism proof: the actual Sensemaking chain exists, consumes the required typed records, renders deterministically and has been independently reviewed. The synthetic tests establish schema and rendering behavior, not beneficiary value. A chain can render fully while remaining ceremony for its owner; the CLI-less Forward path, return or failure cases and independent beneficiary benefit remain unassessed. The design is not adequate for claiming general product experience or qualification.
- Effect: Narrows the adequacy claim to the evidence actually available and keeps beneficiary-experience and transfer gaps open.
- Claim ceiling: Bounded mechanism adequacy at this revision; no beneficiary-experience, transfer or benefit claim.
- Previous state: devstate:fa6abd68be902caf8548cc45
- Consumes: stage:a2c49ec7684bcfec3c8a9d92

### pinned-history-access

- Record: `devstate:c8c6c9c88256c323fa9693bf`
- Developmental state (architecture; verification); standing: **verified**
- Statement: Continuity pins now distinguish durable historical commit pins from content-addressed evidence file pins verified at the target committed tree; PR evidence survives shallow clones while historical citations still require their commits.
- Effect: A shallow clone with the target commit can verify immutable PR evidence; historical main commit pins remain explicit and still require their commit objects.
- Claim ceiling: Focused continuity tests and source inspection; no full-suite, release, or independent qualification claim.
- Previous state: devstate:a32b9f5deea67145e64102d9
- Consumes: devstate:a32b9f5deea67145e64102d9, intent:379b3d86205081fa985890d7, intent:eae8cbda45fff817b4937692

### specialist-skill-distribution

- Record: `devstate:9b9c167147b92ce93f15eaab`
- Developmental state (architecture; verification); standing: **verified**
- Statement: The packaged specialist set now includes the Forward Stage 5 Development Strategy Review; setup-skills installs 70 Skills, including all five Forward stage owners, with explicit invocation and no automatic routing.
- Effect: External repositories can install and explicitly invoke all Forward stage owners while the active agent remains the single controller.
- Claim ceiling: Packaged inventory and setup check; no native harness load, automatic routing or comparative quality claim.
- Previous state: devstate:a1b28e75c205dc5f5b7e94bb
- Consumes: intent:46586757da01e125aa8d75c0, intent:23716c1f1673209c96d64755

### auteur-target-continuity

- Record: `devstate:4d730236f7c925a6251978c8`
- Developmental state (evidence; verification); standing: **verified**
- Statement: Auteur, as external target repository \#2, recorded 14 source-pinned owner\_intent records and a proposed-to-verified continuity state from MISSION.md; the packaged Skill and CLI built, queried and projected them with an empty ratification queue.
- Effect: The continuity system has been exercised on one repository outside Sensemaking with committed, queryable typed records and a generated view.
- Claim ceiling: One external target validation; source-grounded reconstruction and focused native checks, not independent comparative benefit, human authentication or general transfer.
- Consumes: intent:379b3d86205081fa985890d7, intent:eae8cbda45fff817b4937692

### continuity-query-bound

- Record: `devstate:b3d469c3de20f90bea6835bf`
- Developmental state (risk; verification); standing: **verified**
- Statement: Continuity projection now uses an opt-in complete continuity-context query that returns the full continuity record and relation set beyond the generic 250-record envelope.
- Effect: Long continuity histories can be retrieved and projected without the generic 250-record envelope cutting them off; ordinary continuity-context queries remain bounded and still disclose truncation.
- Claim ceiling: Source-inspected implementation and a focused 251-record index test; no production-scale, performance or comparative qualification claim.
- Previous state: devstate:c210a56ed4c5f4981ad90b7b
- Consumes: devstate:c210a56ed4c5f4981ad90b7b

### forward-skill-set

- Record: `devstate:4eb3c9addd74ebc1e5d5ee57`
- Developmental state (capability; verification); standing: **verified**
- Statement: The fixed Forward Logical-Causal Skill Set is operational at this revision: Stages 1-5 have responsible Skills, continuity\_v1 supports forward\_stage records with derived\_from causal edges and deferred/rejected alternatives, and forward-render generates deterministic stage views. Adaptive stage selection remains out of scope.
- Effect: The controller can execute the fixed forward contract with typed cross-stage provenance and deterministic views; it cannot yet choose or adapt stage order.
- Claim ceiling: Source-inspected schema, CLI, tests and packaging at this revision; no independent comparison, production-scale or Adaptive selection claim.
- Consumes: intent:46586757da01e125aa8d75c0, intent:379b3d86205081fa985890d7, intent:23716c1f1673209c96d64755

### intent-projection

- Record: `devstate:3d38dcea1db7eb55731d8648`
- Developmental state (capability; review); standing: **reviewed**
- Statement: Owner review confirmed six recorded owner-intent ratifications; the generated living owner-intent view remains a projection of indexed typed records.
- Effect: The six confirmed claims keep their repository provenance; the projection is regenerated from indexed typed records and other pending questions are neither resolved nor removed.
- Claim ceiling: Direct owner confirmation of the six listed claims only; no independent authentication of older repository sources and no decision on other owner-ratification questions.
- Previous state: devstate:ed8d1bae621ad6c30658e736
- Consumes: devstate:ed8d1bae621ad6c30658e736, intent:7a3437049ed8a84ad2f70888, intent:a2bd4f32219cfc83ee13d866, intent:0b53bdebd47d011f0e4e0a52, intent:46586757da01e125aa8d75c0, intent:2ef4435bd0dfa2f109cb2ede, intent:407e6a246e09399bffc05d90

### product-definition-established

- Record: `devstate:0144b6b86d06dba5cb7d88ae`
- Developmental state (capability; review); standing: **reviewed**
- Statement: The revised product definition is established for this Forward pass: the portable Skills are canonical, the local semantic CLI/store and generated projections are optional supporting surfaces, and the purpose remains software-first with a domain-general cognitive core.
- Effect: Carries the corrected definition boundary into the design stage and preserves the prior definition as history.
- Claim ceiling: Definition-stage state at this revision; not new authority, qualification or benefit claim.
- Previous state: devstate:c032496dc4647d748840441e
- Consumes: stage:f5be164de9f9946d46dbc6dd

## Linked developmental records

### product-architecture-alignment

- Record: `devstate:1550280ca8af529d7a9490d2`
- Developmental state (architecture; review); standing: **reviewed**
- Statement: The implemented mechanisms correspond to the revised architecture for the fixed forward sequence: the schema, CLI commands, projection modules, tests and packaged Skills exist; the actual Sensemaking chain is recorded; and the CLI/index is optional with projections as derived views. This is not evidence of beneficiary experience, design adequacy, automatic routing or Adaptive selection. Independent review found the earlier claims overstated and they were narrowed.
- Effect: Records code-to-architecture correspondence and the limits exposed by independent review.
- Claim ceiling: Source-inspected code and focused-test alignment at this revision; independent review is recorded separately; no independent benefit, release qualification or semantic truth.
- Previous state: devstate:2419567a21efe903a977871b
- Consumes: stage:c4a4eef04bc6fab91e04d785
- Pinned sources:
  - `tests/test_forward_stage_projection.py` line 241, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `8f730d6b5842e2e7b1c1f226b2898596d57bb407639a97c2c2768036c0d03773`)
    — def test\_forward\_stage\_projection\_and\_cli(
  - `src/sensemaking_skills/semantic_architecture/forward_projection.py` line 273, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `0e96aaf5952b24cd4c11a319597abb28a46ddbdfe74bedaccfe3bc94627e6d63`)
    — def project\_forward\_view(db\_path: Path, \*, repository: str, target\_ref: str, view: str) -\> str:
  - `src/sensemaking_skills/semantic_cli.py` line 412, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `6e976efc48ca495d8087601209bc83a0fdc60fc4ab8bfc99198ff47b7dd3b348`)
    — def semantic\_forward\_render(
  - `skills/product-architecture-alignment-review/SKILL.md` line 18, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `281698068ec7387f6fd1c3b3d95265ab549b191e72a438008d1dfbc0660abcca`)
    — successful schema validation or generic green CI does not establish a beneficiary experience.
  - `START_HERE.md` line 7, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `861e94582379b5b837b9dffac7d96cc4588e7efa707b275c6e360c56dea8625f`)
    — You do not need to install Python, a CLI, a Skill profile, or a Campaign

## Deferred or rejected alternatives

### product-architecture-file-only

- Record: `stage:ce291f6fb7caeaa1634daf79`
- Forward stage: product-architecture; standing: **deferred**
- Statement: Realize Forward stages with direct JSON/file evidence and source inspection, without the local SQLite index or CLI; projections remain optional derived helpers.
- Effect: Keeps a file-only, CLI-optional realization available as a live architectural choice.
- Claim ceiling: Deferred alternative; not the active architecture.
- Alternative to: stage:c4a4eef04bc6fab91e04d785
- Reconsider when: A target cannot install the CLI or the index cost exceeds its benefit for a small repository.
- Consumes: stage:c4a4eef04bc6fab91e04d785, stage:a2c49ec7684bcfec3c8a9d92, devstate:593fe3afb8b6575f6b350146
- Pinned sources:
  - `START_HERE.md` line 7, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `861e94582379b5b837b9dffac7d96cc4588e7efa707b275c6e360c56dea8625f`)
    — You do not need to install Python, a CLI, a Skill profile, or a Campaign
  - `skills/using-sensemaking/SKILL.md` line 8, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `2fc8c7437169ed24ea5aa0fbc348e6e803745c3f732ec172c236615c3c92e2c6`)
    — It needs no \`CONTEXT.md\`, index or CLI
  - `CONTEXT.md` line 398, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `e2cd83392aefb41358535d3ef035e9b8cd22b5b0a1ad81713d5d64907839afe4`)
    — The \*\*core CLI/package is local-first\*\*

### product-architecture-separate-stores

- Record: `stage:f7c86974c7dd0771347b335f`
- Forward stage: product-architecture; standing: **rejected**
- Statement: Give each Forward stage its own independent store and controller instead of one shared typed continuity store under the single public controller.
- Effect: Would isolate stage data but duplicate the continuity store and controller.
- Claim ceiling: Rejected alternative; conflicts with the single-controller and shared typed-store architecture.
- Previous state: stage:6ac071619fbfd045263542d6
- Alternative to: stage:c4a4eef04bc6fab91e04d785
- Reconsider when: A target or tenant isolation boundary forbids a shared typed store or the single controller.
- Consumes: stage:c4a4eef04bc6fab91e04d785, stage:a2c49ec7684bcfec3c8a9d92, devstate:593fe3afb8b6575f6b350146
- Pinned sources:
  - `skills/using-sensemaking/SKILL.md` line 159, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `2fc8c7437169ed24ea5aa0fbc348e6e803745c3f732ec172c236615c3c92e2c6`)
    — The active agent remains the single controller;
  - `CONTEXT.md` line 398, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `e2cd83392aefb41358535d3ef035e9b8cd22b5b0a1ad81713d5d64907839afe4`)
    — The \*\*core CLI/package is local-first\*\*

### product-architecture-workflow-runtime

- Record: `stage:d1a25fe56df5d86fbf08911e`
- Forward stage: product-architecture; standing: **deferred**
- Statement: Add a separate workflow/routing runtime while keeping using-sensemaking as the public entrypoint; that runtime would execute and select stages automatically.
- Effect: Would move stage execution and selection into a new runtime.
- Claim ceiling: Deferred alternative; no second controller or automatic router is part of the active architecture.
- Previous state: stage:01fb2ed35e603c20fa003630
- Alternative to: stage:c4a4eef04bc6fab91e04d785
- Reconsider when: A live commissioned chain needs multi-session orchestration that the single agent controller cannot reliably provide, and the owner authorizes a runtime boundary.
- Consumes: stage:c4a4eef04bc6fab91e04d785, stage:a2c49ec7684bcfec3c8a9d92, devstate:593fe3afb8b6575f6b350146
- Pinned sources:
  - `skills/using-sensemaking/references/forward-logical-causal-v1.md` line 91, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `0e995715dcd41e500a3c5adf0cd783c6379e6818b05841791af31de59cdaeb59`)
    — automatic routing, scoring or hidden controller is introduced here.
  - `docs/product-strategy.md` line 223, revision `7e065deaab87fdf39c900baf7668fa137a642c61`
    (SHA-256: `f5939caeb810d448c3473133c293461e871e71c2ff66dfe5e4de892bad39041f`)
    — Directly exercised logical-causal specialists may coexist with the public adaptive controller; no second public controller, deterministic router
