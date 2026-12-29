# Forward Logical-Causal sequence (v1)

Load this reference when the owner requests the fixed Forward sequence
`1 Owner Intent -> 2 Product Definition -> 3 Product Design -> 4 Product Architecture -> 5 Development Roadmap`,
or when a caller explicitly selects one of those stages. `using-sensemaking`
remains the single controller; this reference defines the stage contract, not
an automatic router or a hidden controller.

## Stage contract

When the future is open, let every responsible specialist originate or challenge a possibility. Carry the resulting constraint, mechanism or changed premise into the next decision. Preserve the distinction between an inferred possibility and owner intent. See [inventing and testing a product future](generative-long-horizon-development.md).

| Stage | Responsible Skill(s) | Converged record |
| --- | --- | --- |
| 1 Owner Intent | `owner-intent-reconstruction` | current `owner_intent` records |
| 2 Product Definition | `domain-understanding-development` | active `forward_stage` `product-definition` |
| 3 Product Design | `product-design-construction` | active `forward_stage` `product-design` |
| 3 Adequacy | `product-design-adequacy-assessment` | `developmental_state` dimension `adequacy` consuming the active design |
| 4 Product Architecture | `product-architecture-alignment-review` | active `forward_stage` `product-architecture` |
| 4 Alignment | `product-architecture-alignment-review` | `developmental_state` dimension `architecture` consuming the active architecture |
| 5 Development Roadmap | [Forward authoring](forward-stage5-roadmap-authoring.md) under `using-sensemaking` with independent strategy review | active `forward_stage` `development-roadmap` |

`strategic-repository-analysis` and `strategic-repository-reconciliation` may
supply reviewed strategic inputs, but they do not replace the stage owners or
the typed stage records. A responsible Skill can produce a stage but cannot be
the sole reviewer of its Forward output.

## Independent execution within the selected stages

For open-ended development, follow the [independent execution procedure](independent-execution.md).
At each stage in use, do the indicated work when it could change the choice.
Pass its consequence forward in the existing record or read-only answer.
Do not add stages for coverage. Preserve historical producer IDs.

## Causal contract

Use [developmental feedback](developmental-feedback.md) in reverse when construction challenges a premise. Return the observed consequence to the earliest affected stage and retest dependent decisions before treating the roadmap as current.

- Stage 2 consumes current `owner_intent` records. Owner Intent is input, not an
  inference target; never invent speculative alternatives for it. If the
  owner-ratification queue is non-empty, keep those questions open and do not
  present pending intent as converged.
- Stage 3 consumes the active `product-definition` record and every current
  finding or review that consumes it.
- The adequacy finding consumes the active `product-design` record.
- Stage 4 consumes the active `product-design` record and every current finding
  or review that consumes that design, including adequacy findings.
- The alignment finding consumes the active `product-architecture` record.
- Stage 5 consumes the active `product-architecture` record and every current
  finding or review that consumes that architecture, including alignment
  findings.

Every `forward_stage` consumption must be an exact indexed record ID. The
preparation path emits both `references` and `derived_from` edges for those
consumptions; use the typed store rather than ad-hoc prose summaries. A stage
has at most one active `forward_stage` record. Its non-selected alternatives are
additional `forward_stage` records with `standing` `deferred` or `rejected`,
`alternative_to` set to the active record ID, `reconsider_when` containing the
exact triggering condition, and `alternative_to` included in `consumes`.
`previous_state` on a `forward_stage` record supersedes a prior active record
with the same object identity and stage. An alternative may also carry
`previous_state` to supersede an earlier alternative of the same object identity
and stage; its successor must target the current active record.

**Enrichment is not a new decision.** A successor that keeps the statement and
every other field and only adds or changes `rationale`, `completion_roadmap` or
`diagnostics` (or adds sources) enriches its predecessor. Downstream records that
consumed the predecessor stay valid; their alternatives stay linked; and a
downstream stage must consume only the findings against the version it actually
consumed. Do not re-author Stages 3-5 or invent downstream reviews after adding
reasoning to Stage 2. Any other change is substantive and requires the normal
downstream revision.

## Fresh-context substantive review

Before a stage is treated as converged for handoff, or the full chain is used as
the current development roadmap, run the [Fresh-context substantive review](fresh-context-substantive-review-v1.md)
gate with a reviewer that did not produce the stage. Use `adversarial-review`
and `architectural-review`, paired with `repository-semantic-steward` AUDIT and
RELATE. Structural checks (pins, complete query, `--check`, causal edges,
alternatives, transitions) are required but not sufficient. For a chain review,
the review finding consumes the active Stage 5 record and covers Stages 2-5;
for a stage review it consumes that stage's active record, and the next stage
must consume it when current. Record the review as a source-pinned
developmental state and remediate or surface findings rather than rewriting
history. A producer cannot be the sole reviewer; a same-context pass is
provisional only.

## Stage 2: challenge the first definition

Do not adopt the first Product Definition you extract from `MISSION.md`,
`README` or existing docs. Invoke `divergent-exploration` with that extraction as
its foothold. Develop two or three genuinely distinct candidate definitions, each
differing in product identity, target beneficiary or core operating boundary;
wording variants and strawmen do not count. Evaluate each candidate against the
current Owner Intent records and against real code that you pin as sources. Then
converge on one active definition, and persist each non-selected candidate as a
deferred or rejected `product-definition` record with an observable
`reconsider_when` and a `rationale`. New Stage 2 alternatives without a
rationale are refused at preparation.

If the exploration finds a materially better definition that would shift the
current product identity, do not lock it on `main`. Present the full comparison
and rationale for Owner Confirmation under the
[pre-merge product boundary](fresh-context-substantive-review-v1.md#pre-merge-product-boundary).

## Rationale field

`forward_stage` and `adaptive_selection` records may carry an optional
`rationale` object. When present, all four parts are required as plain sentences:

- `intent_fit`: how the option advances or strains current Owner Intent.
- `definition_fit`: how it advances or strains the active Product Definition.
  For a Stage 2 candidate, how it differs in identity, beneficiary or boundary.
- `prerequisites`: the codebase prerequisites, dependencies and risks, verified
  against code you cite in `sources`, not guessed.
- `comparison`: for the chosen option, why it wins. For a non-selected option,
  why it lost; its `reconsider_when` names what reopens it.

Packs written before the field existed remain valid, and the owner brief marks
their missing reasoning as a gap.

## Stage 5 completion roadmap

A newly prepared active `development-roadmap` record must carry
`completion_roadmap`; `continuity-prepare` refuses it otherwise, or when an entry
is a placeholder or too thin to say something:

- `horizons`: exactly `horizon-1` (immediate core), `horizon-2` (empirical
  adequacy: real user or evaluator validation) and `completion` (what a
  genuinely complete, usable product requires), in order. Each has `outcome`,
  `steps` and `builds_toward` (how it leads to completion).
- `trajectories`: two or three genuinely distinct multi-step paths to completion
  (for example fast adapter probe then planned refactor, foundational seam first,
  or empirical trial gate first). Each has a `name`, at least two `steps`, a full
  four-part `rationale`, and a `ceiling` check: `adapter_debt_risk` (does the
  near-term path pile throwaway adapters onto a brittle boundary?),
  `harder_later` (what Horizons 2-3 lose if the shortcut is taken now) and
  `pivot_condition` (the observable condition that forces the foundational
  refactor).
- `selected_trajectory`: the compared trajectory the record commits to.

"Next PR = X, everything else open" is not a roadmap. Older records without the
field stay readable; views and the owner brief mark the gap.

### From Stage 5 to action

Before releasing a roadmap, apply [developmental realization](developmental-realization-v1.md).
Make the selected immediate step executable under its stated prerequisites.
Include or point to the concrete implementation change and acceptance
check when building, the warranted comparison and decision effects when
experimenting, and their order when both apply. For a probe identify
what observation would redirect work. Use existing steps and rationale
and link to a receiving plan when detail would obscure the owner brief.
Preserve the three horizons. Give later investments the conditions under
which to elaborate them. Review this substance even when validation passes.

## Targeted divergence

Before converging Product Design, Product Architecture or Development Roadmap,
compare the strong ordinary or simpler conception with the materially different
live alternatives that could change the choice. Do not manufacture a fixed
number of alternatives or a strawman. Converge on one active choice per stage.
Persist each genuinely distinct non-selected option as a deferred or rejected
record with its reconsideration trigger; do not leave it only in prose. Owner
Intent is never generated by speculative divergence.

## Invocation and projections

Query the typed store at the committed revision before preparing the next
stage:

```bash
sensemaking-skills semantic knowledge-query --db "$DB" --repository "$ID" \
  --target-ref "$REF" --operation continuity-context --complete --json
sensemaking-skills semantic continuity-prepare --repo . --target-ref "$REF" \
  --findings "$FINDINGS" --previous "$PACK" > proposal.json
sensemaking-skills semantic knowledge-proposal-check --repo . \
  --proposal "$PACK" --json
# Review, then commit the reviewed pack.
sensemaking-skills semantic knowledge-build --repo . --repository "$ID" \
  --target-ref "$NEW_REF" --db "$DB" --json
sensemaking-skills semantic forward-render --db "$DB" --repository "$ID" \
  --target-ref "$NEW_REF" --stage product-design \
  --output docs/forward/product-design.md --check
```

`forward-render` accepts `product-definition`, `product-design`,
`product-architecture` and `development-roadmap`. `--check` is non-writing and
fails if the projection is missing or different. The generated view omits its
own enclosing commit ID and is deterministic from indexed records. A complete
`continuity-context` query is required; do not project from a truncated result.

## Owner decision brief

The stage views are audit surfaces. The owner reads
`docs/owner-decision-brief.md`, a fifth deterministic projection of the same
records:

```bash
sensemaking-skills semantic owner-brief-render --db "$DB" --repository "$ID" \
  --target-ref "$NEW_REF" --output docs/owner-decision-brief.md --check
```

When an Adaptive selection exists, lead with the recorded recommendation,
its evidence limits and the condition for reconsidering it. Test the handoff
against a changed case. If the next step succeeds without triggering a stop,
can the receiver still identify what to revisit? Keep actual competing moves
distinct even when their dispositions match. Trace each option to its own
record. A recommendation is neither owner ratification nor permission to act.

The full brief shows the rationale of every option that has one, a Stage 2 divergence check,
and the reasoned #1 recommendation. It has five sections: upstream stage choices (Stages 1-4), all explored options
with what each gives, why the chosen option wins and when to revisit, the Stage 5
roadmap with non-goals, verification results and limits, and the multi-horizon completion
roadmap, critic objections with Keep / Swap Option / Adjust Priority choice
points, and the Adaptive Assessment & Stage-Routing Brief. When a Forward run or a
Stage 5 update completes:

1. Render it and pass `--check` at the committed revision.
2. Paste its readable sections into the PR description or final response. A
   link, a count such as "6 alternatives recorded" or a commit SHA is not a
   presentation.
3. If product identity, design direction or roadmap priority changed without a
   prior explicit owner selection, present the options and tradeoffs to the
   owner before merging.

Where the brief reports "not recorded", the record lacks that content. Fix the
record through the Steward lifecycle, not by editing the brief.

## Adaptive boundary

This v1 fixes the Forward order and the stage records. The owner-committed
Adaptive Stage-Selection Skill Set is the second complementary competency under
the single `using-sensemaking` controller: it inspects the same typed records,
evidence, open findings and persisted `reconsider_when` conditions to choose
which development stage responsibility is warranted now (continue Forward,
build or verify construction, reconsider a deferred alternative, return
upstream, or ask the owner a plain-language question). It introduces no
automatic routing, scoring or hidden controller. Its contract, dispositions and
typed records are specified in [Adaptive Stage-Selection](adaptive-stage-selection-v1.md).
This contract defines the boundary, not implementation authority or a claim of
beneficiary benefit.

## Living Developmental Responsibility Register and read-only boundary

Before originating new commitments in Stage 5 (`development-roadmap`), consult
`.sensemaking/register/developmental-responsibilities.json` (and its derived
views `docs/developmental-responsibilities.md` and `docs/developmental-history.md`)
when present. Reuse existing stable identifiers, link supersessions or
reopenings explicitly, and never infer fulfillment from a contract edit, green
tests alone, or a commit.

In **strict read-only** Forward mode, never write to the register or regenerate
its views: run `sensemaking-skills semantic responsibility-render --check` (or
`responsibility-query`) to verify synchronization and inspect open commitments,
and return any proposed new responsibilities or lifecycle transitions inline.

