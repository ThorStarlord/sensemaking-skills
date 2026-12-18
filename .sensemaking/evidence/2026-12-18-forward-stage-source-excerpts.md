# Forward stage source excerpts (2026-12-18)

Excerpts copied from Sensemaking `main` at
`81e8f0de74def029bac5e79139609be93d43c21e` while preparing the Forward
Stages 2-5 records. This file is immutable review evidence; the implementation
and governing documents continue to evolve.

## Product purpose and boundary

From `docs/product-strategy.md`:

Sensemaking's **owner-ratified defining purpose** is **Long-Horizon Adaptive Strategic Development**: the sustained development of a product or other worthwhile endeavor through persistent understanding, prospective discovery, reflective strategic judgment, adaptive intellectual activity and learning from consequential experience.

`using-sensemaking` is the single public entrypoint and adaptive controller.

Directly exercised logical-causal specialists may coexist with the public adaptive controller; no second public controller, deterministic router, universal prescribed workflow, ontology/schema migration, installation, release or comparative claim is selected. Substantive Skill construction, public distribution and qualification remain distinct.

From `CONTEXT.md`:

The **core CLI/package is local-first**: repository inspection, artifact validation, registry/contract use, and most support utilities do not require an external model API or hosted Sensemaking service.

From `docs/skill-catalogue.md`:

The repository ships 70 Skills under `skills/`.

## Forward contract and Skill boundaries

From `skills/using-sensemaking/SKILL.md`:

The active agent remains the single controller;
no automatic Skill routing or mandatory procedure for ordinary local tasks.

The stages are Owner Intent (`owner-intent-reconstruction`), Product Definition
(`domain-understanding-development`), Product Design plus adequacy
(`product-design-construction`, `product-design-adequacy-assessment`), Product
Architecture plus alignment (`product-architecture-alignment-review`), and
Development Roadmap (`development-strategy-review`). Each stage must consume the
previous stage's exact active typed record from the indexed store, retain
source-pinned `forward_stage` records, and render its own deterministic view
with `semantic forward-render --stage ... --check`. Non-selected alternatives
stay in the store with their reconsideration triggers.

From `skills/using-sensemaking/references/forward-logical-causal-v1.md`:

`using-sensemaking`
remains the single controller; this reference defines the stage contract, not
an automatic router or a hidden controller.

- Stage 3 consumes the active `product-definition` record and every current
  finding or review that consumes it.
- The adequacy finding consumes the active `product-design` record.
- Stage 4 consumes the active `product-design` record and every current finding
  or review that consumes that design, including adequacy findings.
- The alignment finding consumes the active `product-architecture` record.
- Stage 5 consumes the active `product-architecture` record and every current
  finding or review that consumes that architecture, including alignment
  findings.

`forward-render` accepts `product-definition`, `product-design`,
`product-architecture` and `development-roadmap`. `--check` is non-writing and
fails if the projection is missing or different. The generated view omits its
own enclosing commit ID and is deterministic from indexed records.

This v1 fixes the Forward order and the stage records. A later Adaptive
Stage-Selection Skill Set may choose stage entry, reentry, skip or return, but it
must use these same typed records, causal edges, findings and projections. No
automatic routing, scoring or hidden controller is introduced here.

## Specialist responsibilities

From `skills/product-design-construction/SKILL.md`:

A product design expresses what valuable activity the product makes possible, how its constituent experiences and relationships create that value, and the obligations a realization must preserve.

From `skills/product-architecture-alignment-review/SKILL.md`:

Determine whether the existing or proposed organization realizes the intended product experience under meaningful conditions.

## Implementation and verification anchors

From `src/sensemaking_skills/semantic_architecture/continuity.py`:

FORWARD_STAGES = {"product-definition", "product-design", "product-architecture", "development-roadmap"}

From `src/sensemaking_skills/semantic_architecture/forward_projection.py`:

def project_forward_view(db_path: Path, *, repository: str, target_ref: str, view: str) -> str:

From `src/sensemaking_skills/semantic_cli.py`:

    def semantic_forward_render(

From `docs/sensemaking-product-realization-roadmap.md`:

First realize the integrated Long-Horizon Adaptive Strategic Development experience for software products with domain-general foundations and unequal domain maturity. Keep wider evolution open.
