# Forward development — Product architecture and alignment

Repository: **ThorStarlord/sensemaking-skills**

Generated from exact indexed typed continuity records. Do not edit this view.
Update reviewed records through the existing Steward lifecycle and regenerate.
Original authority prevails; source attribution is not independent authentication,
and no record, issue or projection grants action authority.
Missing records mean not assessed, not absent.

Owner-ratification queue: 1 pending question(s); do not treat pending intent as converged.

This view includes the active layer record, its consumed records and context, linked developmental records and retained alternatives.
Record IDs, original pinned source revisions and content-addressed evidence identify this view's inputs;
the rendering does not include its own enclosing commit ID.

## Active product-architecture record

### sensemaking-product-architecture

- Record: `stage:8fdc561ba8f3d09b808cefb1`
- Forward stage: product-architecture; standing: **active**
- Statement: The product is realized as portable Skill text working together with the typed semantic store and its deterministic projections. \`using-sensemaking\` remains the single controller and contract; stage Skills under \`skills/\` produce typed records; authored JSON packs carry source-pinned owner\_intent, forward\_stage, developmental\_state and adaptive\_selection records; the local semantic CLI provides preparation, validation, indexing, query and deterministic render/check operations, including the complete adaptive-context query and the adaptive-render projection; generated docs under \`docs/forward/\`, \`docs/living-owner-intent.md\` and \`docs/adaptive-stage-selection.md\` are projections only. A Skill-only, file-only or no-CLI mode remains a supported fallback to the same contract; it is not the whole product. The Adaptive Stage-Selection Skill Set is realized under the same controller and typed store as a routing contract and typed selection records, without a second controller or automatic router. Direct JSON/file reading and source inspection remain available without the CLI. No second controller, automatic router or isolated per-stage store is introduced.
- Effect: Defines the integrated Skills-plus-store realization, the two complementary Skill Sets under one controller, and the non-controller limits.
- Claim ceiling: Architecture description at this revision; the prior revision was independently reviewed and this revision's fresh-context review is recorded separately; not release qualification, semantic truth or implementation authority.
- Previous state: stage:1cffda7467a9ba1e52eeb0bc
- Consumes: stage:cfc758118da710bdfcec5c53, devstate:e30f0288a1d294f0baedda39, devstate:916049fe3ccbb920b1bdf5e1, devstate:3d38dcea1db7eb55731d8648, devstate:4d730236f7c925a6251978c8, devstate:9b9c167147b92ce93f15eaab, devstate:b3d469c3de20f90bea6835bf, devstate:c8c6c9c88256c323fa9693bf
- Pinned sources:
  - `skills/using-sensemaking/SKILL.md` line 8, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `49ef3f41af0828be9343d6f73e6e693698ec9b3be4a1c3d669498053911b7f8f`)
    — It needs no \`CONTEXT.md\`, index or CLI
  - `START_HERE.md` line 7, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `861e94582379b5b837b9dffac7d96cc4588e7efa707b275c6e360c56dea8625f`)
    — You do not need to install Python, a CLI, a Skill profile, or a Campaign
  - `CONTEXT.md` line 398, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `e2cd83392aefb41358535d3ef035e9b8cd22b5b0a1ad81713d5d64907839afe4`)
    — The \*\*core CLI/package is local-first\*\*
  - `src/sensemaking_skills/semantic_architecture/continuity.py` line 32, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `f2c32366fdc975df07ec755d570fb41009fd7448ceea95454a5c25db01cd05fd`)
    — FORWARD\_STAGES = \{"product-definition", "product-design", "product-architecture", "development-roadmap"\}
  - `src/sensemaking_skills/semantic_architecture/forward_projection.py` line 273, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `7f72931c1f6bc84e2fc812a034a8f582dae8610985f5ce8e1e79ff7ad8dad64b`)
    — def project\_forward\_view(db\_path: Path, \*, repository: str, target\_ref: str, view: str) -\> str:
  - `src/sensemaking_skills/semantic_cli.py` line 412, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `6e976efc48ca495d8087601209bc83a0fdc60fc4ab8bfc99198ff47b7dd3b348`)
    — def semantic\_forward\_render(
  - `skills/using-sensemaking/SKILL.md` line 160, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `49ef3f41af0828be9343d6f73e6e693698ec9b3be4a1c3d669498053911b7f8f`)
    — The active agent remains the single controller;
  - `.sensemaking/evidence/2026-12-18-owner-product-commitments.md` line 7, immutable file at target revision
    (SHA-256: `3e6b1a8d8b9b306415e9bdd1367a5794009d187c250d9327ed0039bb93b3d5f1`)
    — sensemaking-skills's intended product is the integrated system of portable Skills working together with the ontology-grounded typed semantic knowledge store and continuity projections.
  - `.sensemaking/evidence/2026-12-18-owner-product-commitments.md` line 9, immutable file at target revision
    (SHA-256: `3e6b1a8d8b9b306415e9bdd1367a5794009d187c250d9327ed0039bb93b3d5f1`)
    — The system explicitly comprises two complementary competencies under the single public controller (\`using-sensemaking\`):
  - `skills/using-sensemaking/references/adaptive-stage-selection-v1.md` line 28, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `53c2722ae4dc6e288ce9a7a6ac08fa0b9f69cd77a55510cad608735f6ff21c76`)
    — \#\# Dispositions
  - `src/sensemaking_skills/semantic_architecture/adaptive_selection.py` line 28, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `2a1f6785f118ff694d108380d8e805e1d0a518186a51cd9220c3bb24afe91a59`)
    — def adaptive\_inputs(records: list, context: dict) -\> dict:
  - `src/sensemaking_skills/semantic_cli.py` line 442, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `dfbf2a6f62afeb28158a66faa9fdf73eea01a7bce051656b630781d8a820fa69`)
    — @semantic\_group.command(name="adaptive-render")
  - `.sensemaking/evidence/2026-12-18-adaptive-exercise-remediation.md` line 32, immutable file at target revision
    (SHA-256: `41905588901d76c2caad762ec3853d130ed7f8ae7f28e2b43a0558a53a4055a4`)
    — Each was superseded by a source-pinned successor with \`previous\_state\`; the

## Consumed records and context

### adaptive-next-milestone

- Record: `intent:dfa2d49fcab5c57e92c74b95`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: Build and exercise the Adaptive Stage-Selection Skill Set next, followed by real product/feature validation on Auteur.
- Role: goal
- Owner attribution: Direct owner statement in the current development directive, recorded from the owner's message by the acting agent; not independent authentication.
- Consumes: none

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

### integrated-product

- Record: `intent:b8fb9060eeb1ee295921ba7d`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: The intended Sensemaking Skills product is the integrated system of portable Skills working together with the ontology-grounded typed semantic knowledge store and its continuity projections. A Skill-only or no-CLI mode is a graceful fallback for a repository that has not adopted the store, not a demotion of the semantic continuity system to an optional supporting surface.
- Role: commitment
- Owner attribution: Direct owner statement in the current development directive, recorded from the owner's message by the acting agent; not independent authentication.
- Consumes: none

### parallel-competencies

- Record: `intent:bf459a4a44bd70dbb5c726a7`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: The two complementary competencies of the product, the Forward Logical-Causal Skill Set and the Adaptive Stage-Selection Skill Set, are an explicit owner commitment under the single using-sensemaking controller, not merely exploratory or lightweight ambitions; the owner has set building and exercising the Adaptive Stage-Selection Skill Set as the next milestone priority.
- Role: commitment
- Owner attribution: Direct owner statement in the current development directive, recorded from the owner's message by the acting agent; not independent authentication.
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

### two-part-skill-architecture

- Record: `intent:7174d90c5934d13681be3244`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: The system explicitly comprises two complementary competencies under the single public controller using-sensemaking: the Forward Logical-Causal Skill Set (1 Owner Intent, 2 Product Definition, 3 Product Design, 4 Product Architecture, 5 Development Roadmap) and the Adaptive Stage-Selection Skill Set, which inspects devstate, evidence and reconsider\_when conditions to choose which development stage responsibility is warranted now.
- Role: commitment
- Owner attribution: Direct owner statement in the current development directive, recorded from the owner's message by the acting agent; not independent authentication.
- Consumes: none

### typed-projection

- Record: `intent:379b3d86205081fa985890d7`
- Owner intent; standing: **direct\_owner\_statement**
- Statement: For this commissioned capability, Markdown is a projection of typed semantic records, not the communication medium itself.
- Role: constraint
- Owner attribution: Direct user technical commission received by acting agent on 2026-12-17; excerpt retained by this agent, not independently authenticated.
- Consumes: none

### sensemaking-product-definition

- Record: `stage:0040a69c580c299d4f6b0689`
- Forward stage: product-definition; standing: **active**
- Statement: Sensemaking Skills serves owners and coding agents undertaking sustained software work. Its intended product is the integrated system of the portable \`using-sensemaking\` controller and its specialist Skills working together with the ontology-grounded typed semantic knowledge store and its continuity projections: Skills author and consume source-pinned typed records, the local semantic CLI indexes them, and deterministic Markdown views project them. A Skill-only or no-CLI mode is a graceful fallback for a repository that has not adopted the store, not a demotion of the continuity system to an optional supporting surface. The system explicitly comprises two complementary competencies under the single public controller: the Forward Logical-Causal Skill Set (Owner Intent, Product Definition, Product Design, Product Architecture, Development Roadmap) and the Adaptive Stage-Selection Skill Set, which inspects devstate, evidence and reconsider\_when conditions to choose which development stage responsibility is warranted now. The domain is software-first with a retained domain-general cognitive core. The product is not an automatic planner, automatic router, second controller, qualification authority or guarantee of semantic truth.
- Effect: Defines the integrated Skills-plus-store product, its two complementary Skill Sets under one controller, and the non-authority boundary for design.
- Claim ceiling: Product definition at this revision; not a market, design, implementation, qualification or owner-ratification claim.
- Previous state: stage:184576d6edccc6138ca32faf
- Consumes: intent:0b53bdebd47d011f0e4e0a52, intent:23716c1f1673209c96d64755, intent:2ef4435bd0dfa2f109cb2ede, intent:379b3d86205081fa985890d7, intent:3e9f0ab169b5fac1b1740ced, intent:407e6a246e09399bffc05d90, intent:46586757da01e125aa8d75c0, intent:4a1e983b9348dc976e1055d6, intent:7a3437049ed8a84ad2f70888, intent:bf459a4a44bd70dbb5c726a7, intent:a2bd4f32219cfc83ee13d866, intent:a47d851a938dc585c2af2f18, intent:eae8cbda45fff817b4937692, devstate:3d38dcea1db7eb55731d8648, devstate:4d730236f7c925a6251978c8, devstate:9b9c167147b92ce93f15eaab, devstate:4eb3c9addd74ebc1e5d5ee57, devstate:b3d469c3de20f90bea6835bf, devstate:c8c6c9c88256c323fa9693bf, intent:b8fb9060eeb1ee295921ba7d, intent:7174d90c5934d13681be3244, intent:dfa2d49fcab5c57e92c74b95

### sensemaking-product-design

- Record: `stage:cfc758118da710bdfcec5c53`
- Forward stage: product-design; standing: **active**
- Statement: A maintainer or coding agent explicitly commissioning the Forward sequence can inspect a compact source-pinned chain and see what the product is, what design and architecture were chosen, which alternatives remain live and what would reopen them, and what the next bounded step is. The product is experienced as an integrated system: the portable Skills work together with the typed semantic store and its deterministic continuity projections, and a target without a CLI or index still uses the Skills directly as a graceful fallback. A later agent can recover the same chain without the conversation, inspect original sources, and correct or stop a stage. Ordinary repository work remains direct source reading and lightweight guidance; the Forward chain is used only for an explicit commission. The experience must also hold for a changed case: a target without a CLI or index uses the portable Skills directly; pending owner intent remains visible rather than settled; a missing source or failed review blocks or qualifies the relevant claim; and a returned or rejected stage leaves its typed alternative and reconsideration trigger intact. The second complementary competency, the Adaptive Stage-Selection Skill Set, uses the same typed records, evidence and reconsider\_when conditions to choose which development stage responsibility is warranted now: continue a Forward stage, execute or verify construction, reconsider a deferred alternative, return upstream, or ask the owner a plain-language question. Stage records remain agent-delegated decisions; the owner can inspect and correct them, but this design does not encode a per-stage owner-ratification gate.
- Effect: Defines the intended integrated owner/agent experience, ordinary practice, changed cases, two complementary Skill Sets, delegated correction boundary and review requirement.
- Claim ceiling: Design choice; no adequacy, implementation, owner-ratification or comparative benefit claim.
- Previous state: stage:0d71f3efaa0c38da5b3086e4
- Consumes: stage:0040a69c580c299d4f6b0689, devstate:916049fe3ccbb920b1bdf5e1

### product-design-adequacy

- Record: `devstate:e30f0288a1d294f0baedda39`
- Developmental state (adequacy; review); standing: **reviewed**
- Statement: The revised Forward design is adequate only for a bounded mechanism proof: the actual Sensemaking chain exists, consumes the required typed records and renders deterministically, and the Adaptive Stage-Selection Skill Set now exists at the mechanism level with adaptive\_selection records, an adaptive-context query and an adaptive-render projection. The prior revision was independently reviewed and this revision's fresh-context review is recorded separately; the synthetic and focused tests establish schema, rendering and validation behavior, not beneficiary value. A chain can render fully while remaining ceremony for its owner; the two-part experience with a working Adaptive selector in real use, the CLI-less Forward path, return or failure cases and independent beneficiary benefit remain unassessed. The design is not adequate for claiming general product experience or qualification.
- Effect: Narrows the adequacy claim to the evidence actually available and keeps beneficiary-experience and transfer gaps open.
- Claim ceiling: Bounded mechanism adequacy at this revision; no beneficiary-experience, transfer or benefit claim.
- Previous state: devstate:66fbf6f4e8fb191a3c3fd295
- Consumes: stage:cfc758118da710bdfcec5c53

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

### intent-projection

- Record: `devstate:3d38dcea1db7eb55731d8648`
- Developmental state (capability; review); standing: **reviewed**
- Statement: Owner review confirmed six recorded owner-intent ratifications; the generated living owner-intent view remains a projection of indexed typed records.
- Effect: The six confirmed claims keep their repository provenance; the projection is regenerated from indexed typed records and other pending questions are neither resolved nor removed.
- Claim ceiling: Direct owner confirmation of the six listed claims only; no independent authentication of older repository sources and no decision on other owner-ratification questions.
- Previous state: devstate:ed8d1bae621ad6c30658e736
- Consumes: devstate:ed8d1bae621ad6c30658e736, intent:7a3437049ed8a84ad2f70888, intent:a2bd4f32219cfc83ee13d866, intent:0b53bdebd47d011f0e4e0a52, intent:46586757da01e125aa8d75c0, intent:2ef4435bd0dfa2f109cb2ede, intent:407e6a246e09399bffc05d90

### product-definition-established

- Record: `devstate:916049fe3ccbb920b1bdf5e1`
- Developmental state (capability; review); standing: **reviewed**
- Statement: The product definition is established at this revision as the integrated system of portable Skills working together with the ontology-grounded typed semantic store and continuity projections, comprising two complementary competencies under the single public controller: the Forward Logical-Causal Skill Set and the Adaptive Stage-Selection Skill Set. A Skill-only or no-CLI mode is a graceful fallback. The Adaptive Stage-Selection Skill Set is now realized at the mechanism level, with adaptive\_selection records, an adaptive-context query and an adaptive-render projection; the first prospective exercise is recorded separately. No implementation qualification or beneficiary-benefit claim is made.
- Effect: Carries the corrected integrated-product definition into the design stage and preserves the prior definition as history.
- Claim ceiling: Definition-stage state at this revision; not implementation, qualification or benefit claim.
- Previous state: devstate:740b6c0eaf5d3cce596d079d
- Consumes: stage:0040a69c580c299d4f6b0689

## Linked developmental records

### product-architecture-alignment

- Record: `devstate:44906f67feff09ecf188cd62`
- Developmental state (architecture; review); standing: **reviewed**
- Statement: The implemented mechanisms correspond to the revised architecture for the Forward and Adaptive sequences: the schema, CLI commands including adaptive-context and adaptive-render, projection modules, tests and packaged Skills exist; the actual Sensemaking chain is recorded; the local semantic store and its projections are part of the integrated product, while direct JSON/file reading and source inspection remain available. The Adaptive Stage-Selection Skill Set is now implemented at the mechanism level. This is not evidence of beneficiary experience, automatic routing or independent benefit. Independent review found the earlier claims overstated and they were narrowed; the current fresh-context review is recorded separately.
- Effect: Records code-to-architecture correspondence for the Forward and Adaptive mechanisms and the limits exposed by independent review; keeps mechanism claims separate from benefit.
- Claim ceiling: Source-inspected code and focused-test alignment at this revision; fresh-context review is recorded separately; no independent benefit, release qualification or semantic truth.
- Previous state: devstate:cc234e7595a4d4b6cd099a87
- Consumes: stage:8fdc561ba8f3d09b808cefb1
- Pinned sources:
  - `tests/test_forward_stage_projection.py` line 241, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `83f5a9fd9aefc81f760e2466852fd1326ccc5959d3919082d603b6c5b92a9426`)
    — def test\_forward\_stage\_projection\_and\_cli(
  - `src/sensemaking_skills/semantic_architecture/forward_projection.py` line 273, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `7f72931c1f6bc84e2fc812a034a8f582dae8610985f5ce8e1e79ff7ad8dad64b`)
    — def project\_forward\_view(db\_path: Path, \*, repository: str, target\_ref: str, view: str) -\> str:
  - `src/sensemaking_skills/semantic_cli.py` line 412, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `6e976efc48ca495d8087601209bc83a0fdc60fc4ab8bfc99198ff47b7dd3b348`)
    — def semantic\_forward\_render(
  - `skills/product-architecture-alignment-review/SKILL.md` line 18, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `281698068ec7387f6fd1c3b3d95265ab549b191e72a438008d1dfbc0660abcca`)
    — successful schema validation or generic green CI does not establish a beneficiary experience.
  - `START_HERE.md` line 7, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `861e94582379b5b837b9dffac7d96cc4588e7efa707b275c6e360c56dea8625f`)
    — You do not need to install Python, a CLI, a Skill profile, or a Campaign
  - `.sensemaking/evidence/2026-12-18-owner-product-commitments.md` line 9, immutable file at target revision
    (SHA-256: `3e6b1a8d8b9b306415e9bdd1367a5794009d187c250d9327ed0039bb93b3d5f1`)
    — The system explicitly comprises two complementary competencies under the single public controller (\`using-sensemaking\`):
  - `skills/using-sensemaking/references/adaptive-stage-selection-v1.md` line 28, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `53c2722ae4dc6e288ce9a7a6ac08fa0b9f69cd77a55510cad608735f6ff21c76`)
    — \#\# Dispositions
  - `src/sensemaking_skills/semantic_architecture/adaptive_selection.py` line 28, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `2a1f6785f118ff694d108380d8e805e1d0a518186a51cd9220c3bb24afe91a59`)
    — def adaptive\_inputs(records: list, context: dict) -\> dict:
  - `tests/test_adaptive_stage_selection.py` line 255, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `2c8960d3e2155b0dc6754f6e05d0ec655d41dcdbe3fc919fe841944fcf46e366`)
    — def test\_adaptive\_context\_exposes\_all\_dispositions\_and\_inputs(repo, tmp\_path):
  - `.sensemaking/evidence/2026-12-18-adaptive-exercise-remediation.md` line 32, immutable file at target revision
    (SHA-256: `41905588901d76c2caad762ec3853d130ed7f8ae7f28e2b43a0558a53a4055a4`)
    — Each was superseded by a source-pinned successor with \`previous\_state\`; the

### forward-skill-set

- Record: `devstate:9df7ba4f32c5b4e140df71bb`
- Developmental state (capability; verification); standing: **observed**
- Statement: The fixed Forward Logical-Causal Skill Set and the owner-committed Adaptive Stage-Selection Skill Set are both operational at this revision: Stages 1-5 retain their specialist Skills and typed forward\_stage records with derived\_from causal edges and deterministic stage views; the Adaptive Skill Set adds adaptive\_selection records with five typed dispositions, source-pinned evidence and reconsider\_when triggers, a complete adaptive-context query and a deterministic adaptive-render projection, packaged under using-sensemaking with tests. The earlier 'Adaptive stage selection remains out of scope' gap is closed at the mechanism level. The first prospective exercise, its superseding record and the fresh-context review are recorded separately; no effectiveness, Auteur validation, independent qualification or beneficiary value is established.
- Effect: The controller can operate both the Forward and Adaptive contracts with typed provenance and deterministic views; the first prospective exercise is recorded separately, and external validation and independent evaluation remain ahead.
- Claim ceiling: Mechanism observation at PR \#1422's merge commit, file-pinned implementation/tests and a hosted-check observation; not pinned test output, independent evaluation, production-scale, Adaptive-selection efficacy, Auteur or beneficiary claim.
- Previous state: devstate:46b7cdce7900eeeb269b0a34
- Consumes: intent:7174d90c5934d13681be3244, intent:46586757da01e125aa8d75c0, stage:8fdc561ba8f3d09b808cefb1
- Pinned sources:
  - `skills/using-sensemaking/references/adaptive-stage-selection-v1.md` line 28, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `53c2722ae4dc6e288ce9a7a6ac08fa0b9f69cd77a55510cad608735f6ff21c76`)
    — \#\# Dispositions
  - `tests/test_adaptive_stage_selection.py` line 255, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `2c8960d3e2155b0dc6754f6e05d0ec655d41dcdbe3fc919fe841944fcf46e366`)
    — def test\_adaptive\_context\_exposes\_all\_dispositions\_and\_inputs(repo, tmp\_path):
  - `src/sensemaking_skills/semantic_architecture/adaptive_selection.py` line 28, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `2a1f6785f118ff694d108380d8e805e1d0a518186a51cd9220c3bb24afe91a59`)
    — def adaptive\_inputs(records: list, context: dict) -\> dict:
  - `src/sensemaking_skills/semantic_architecture/continuity.py` line 34, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `69bd0a7f790809fee2e37cc543fdc94d184a41b63957fc6530a0be7009d075e7`)
    — ADAPTIVE\_DISPOSITIONS = \{
  - `src/sensemaking_skills/semantic_cli.py` line 442, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `dfbf2a6f62afeb28158a66faa9fdf73eea01a7bce051656b630781d8a820fa69`)
    — @semantic\_group.command(name="adaptive-render")
  - `skills/using-sensemaking/SKILL.md` line 181, revision `b6c9885a41cbec4e1021ded2619ff967016d9a8c`
    (SHA-256: `a14a53de0a3795775e6d91723a7b43cc883939279fe477a13b8ed6a42301693b`)
    — references/adaptive-stage-selection-v1.md
  - `.sensemaking/evidence/2026-12-18-adaptive-exercise-remediation.md` line 10, immutable file at target revision
    (SHA-256: `41905588901d76c2caad762ec3853d130ed7f8ae7f28e2b43a0558a53a4055a4`)
    — The selection authorizes no more than
  - `.sensemaking/evidence/2026-12-18-adaptive-exercise-remediation.md` line 32, immutable file at target revision
    (SHA-256: `41905588901d76c2caad762ec3853d130ed7f8ae7f28e2b43a0558a53a4055a4`)
    — Each was superseded by a source-pinned successor with \`previous\_state\`; the

## Deferred or rejected alternatives

### product-architecture-file-only

- Record: `stage:1fb2fc3037f3c4e895cd02b6`
- Forward stage: product-architecture; standing: **deferred**
- Statement: Realize Forward stages with direct JSON/file evidence and source inspection, without the local SQLite index or CLI; projections remain optional derived helpers.
- Effect: Keeps a file-only, CLI-optional realization available as a live architectural choice.
- Claim ceiling: Deferred alternative; not the active architecture.
- Previous state: stage:b6b12ca8e2a9d9bfb3b44895
- Alternative to: stage:8fdc561ba8f3d09b808cefb1
- Reconsider when: A target cannot install the CLI or the index cost exceeds its benefit for a small repository.
- Consumes: stage:8fdc561ba8f3d09b808cefb1, stage:cfc758118da710bdfcec5c53, devstate:e30f0288a1d294f0baedda39, devstate:916049fe3ccbb920b1bdf5e1
- Pinned sources:
  - `START_HERE.md` line 7, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `861e94582379b5b837b9dffac7d96cc4588e7efa707b275c6e360c56dea8625f`)
    — You do not need to install Python, a CLI, a Skill profile, or a Campaign
  - `skills/using-sensemaking/SKILL.md` line 8, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `49ef3f41af0828be9343d6f73e6e693698ec9b3be4a1c3d669498053911b7f8f`)
    — It needs no \`CONTEXT.md\`, index or CLI
  - `CONTEXT.md` line 398, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `e2cd83392aefb41358535d3ef035e9b8cd22b5b0a1ad81713d5d64907839afe4`)
    — The \*\*core CLI/package is local-first\*\*

### product-architecture-separate-stores

- Record: `stage:5d265ba215f7dedac6cca5d8`
- Forward stage: product-architecture; standing: **rejected**
- Statement: Give each Forward stage its own independent store and controller instead of one shared typed continuity store under the single public controller.
- Effect: Would isolate stage data but duplicate the continuity store and controller.
- Claim ceiling: Rejected alternative; conflicts with the single-controller and shared typed-store architecture.
- Previous state: stage:763b291bf8f5da702a3342ec
- Alternative to: stage:8fdc561ba8f3d09b808cefb1
- Reconsider when: A target or tenant isolation boundary forbids a shared typed store or the single controller.
- Consumes: stage:8fdc561ba8f3d09b808cefb1, stage:cfc758118da710bdfcec5c53, devstate:e30f0288a1d294f0baedda39, devstate:916049fe3ccbb920b1bdf5e1
- Pinned sources:
  - `skills/using-sensemaking/SKILL.md` line 160, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `49ef3f41af0828be9343d6f73e6e693698ec9b3be4a1c3d669498053911b7f8f`)
    — The active agent remains the single controller;
  - `CONTEXT.md` line 398, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `e2cd83392aefb41358535d3ef035e9b8cd22b5b0a1ad81713d5d64907839afe4`)
    — The \*\*core CLI/package is local-first\*\*

### product-architecture-workflow-runtime

- Record: `stage:e3f69c5d9837bb0593224be4`
- Forward stage: product-architecture; standing: **deferred**
- Statement: Add a separate workflow/routing runtime while keeping using-sensemaking as the public entrypoint; that runtime would execute and select stages automatically.
- Effect: Would move stage execution and selection into a new runtime.
- Claim ceiling: Deferred alternative; no second controller or automatic router is part of the active architecture.
- Previous state: stage:4cd58ca5be22162d96437798
- Alternative to: stage:8fdc561ba8f3d09b808cefb1
- Reconsider when: A live commissioned chain needs multi-session orchestration that the single agent controller cannot reliably provide, and the owner authorizes a runtime boundary.
- Consumes: stage:8fdc561ba8f3d09b808cefb1, stage:cfc758118da710bdfcec5c53, devstate:e30f0288a1d294f0baedda39, devstate:916049fe3ccbb920b1bdf5e1
- Pinned sources:
  - `skills/using-sensemaking/references/forward-logical-causal-v1.md` line 111, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `a8ab4a4a7c191c8a17ccffdaf76bba2476a440028ad2fc01e03d9f2282ffa7d7`)
    — automatic routing, scoring or hidden controller is introduced here.
  - `docs/product-strategy.md` line 223, revision `084b788ae7ef217a10922ec2544d5b4d73c3294c`
    (SHA-256: `f5939caeb810d448c3473133c293461e871e71c2ff66dfe5e4de892bad39041f`)
    — Directly exercised logical-causal specialists may coexist with the public adaptive controller; no second public controller, deterministic router
