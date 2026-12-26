# Deep Review, Continuity & Developmental Handoff Guidance

Load this reference when conducting a **consequential broad review**, a **reflexive/method-development review**, or a **commissioned repository continuity / Stage 5 roadmap** pass. Routine 6-question passes do not need to load this file.

## 1. Consequential broad review (ten stable obligations)

For a broad consequential review, cover these ten stable obligations:
1. Objective fidelity
2. Problem framing
3. Evidence and currentness
4. Method selection
5. Method execution
6. Alternatives
7. Developmental coherence
8. Authority
9. Verification and calibration
10. Continuation

Mark material unassessed or inapplicable checks rather than inventing findings. For a specifically requested narrow review, apply the named method and state the limits of its coverage; a narrow pass is not a broad clearance.

## 2. Environment, delivery and constructive reconstruction

Where environment choices matter, compare the value of concurrency with setup, integration and owner maintenance costs. Check that the intended checkout or service actually received the result and that spare resources were safely retired or handed over. A passing test on a stale copy leaves delivery open.

When the strategy or design is inadequate and evidence permits, **produce a usable better strategy**, not just advice to improve it:
- Preserve the legitimate outcome and protected constraints.
- Reconstruct the missing transition, propose a concrete alternative or revised sequence, and explain its mechanism and tradeoffs against the original.
- Name the next bounded responsibility and acceptance/reconsideration conditions.
- Challenge the proposed improvement with the strongest relevant counterexample.
- If evidence is insufficient, offer a conditional improvement and name the discriminator instead of inventing certainty. If the original remains strongest, retain it. A review proposal is not a selected implementation or owner approval.

For an explicit generative construction inquiry or a substantive constructive opportunity disclosed by evaluation, construct a worthwhile new possibility even if the original is adequate; use [generative reconstruction from judgment](strategic-review-operations.md#8-generative-reconstruction-from-judgment). Preserve the original's standing and distinguish a candidate from adoption.

## 3. Reflexive method development

Develop the review or producer method when an established deficiency, recurring limitation or substantive developmental opportunity warrants it. Distinguish correcting inadequate activity from constructing qualitatively more powerful capabilities. Respect separate method-edit, shared-knowledge and qualification authority. Keep method changes distinct from task corrections and shared-knowledge admission. Compare methods in real work with matched source boundaries and frozen instructions only when the comparison changes a decision; preserve negative/null results and context/effort limits.

## 4. Commissioned repository continuity & Stage 5 roadmap contract

Consume the exact indexed current `owner_intent` and `developmental_state` records under the [continuity execution contract](../../repository-semantic-steward/references/continuity.md). Check original evidence and pending owner questions before assessing direction, evidence standing and residual risks. Emit consequential `developmental_state` records with stage `review`, dimension `risk` (or another warranted profile dimension), precise effect, standing, claim ceiling, exact consumed IDs and `previous_state` where a state changed. Neither a review finding nor inferred intent is owner ratification.

As the Forward Stage 5 owner, after changing the roadmap record, regenerate `docs/owner-decision-brief.md` with `semantic owner-brief-render --check`. Give the owner the brief's roadmap, explored options and choice points in the PR or final response. If roadmap priority changed without a prior explicit owner selection, present the options before merging.

When proposing next development paths, do not recycle leftover backlog items:
1. **Diverge.** Invoke `divergent-exploration` to widen the path set. Challenge the current framing, remove a hidden prerequisite, or put a different user-value lever first.
2. **Ground every path.** Write the four `rationale` parts (`intent_fit`, `definition_fit`, `prerequisites`, `comparison`) pinned to verified code.
3. **Commit to a #1 recommendation.** Argue why one path is strongest now, then give the owner the full comparison to approve or redirect.

A new Stage 5 record also needs the multi-horizon `completion_roadmap` (horizons to a complete product, compared trajectories with a ceiling check); persist non-selected paths as deferred `development-roadmap` alternatives.

## 5. Immediate handoff, continuing ideas & register verification

- **Immediate handoff:** Use [developmental realization](../../using-sensemaking/references/developmental-realization-v1.md). Try starting the first move from the proposed sources and repair the first missing implementation dependency or unobservable experimental result.
- **Developed practice:** When a changed premise requires constructing or reconstructing a trajectory, read [generative strategy expertise](generative-strategy-expertise.md).
- **Continuing an idea:** Compare strategic reach before implementation convenience. Evaluate unrealized benefit separately from confidence. When prior ideas could change the result, use [generative continuity](../../using-sensemaking/references/generative-continuity.md) with recipient `development-strategy-review`.
- **Developmental handoff:** Before handing off a roadmap, reconcile actual implementation and later experiments against the active recommendation. Name the retired or transformed work, evidence, strongest contrary interpretation and reopening condition.
- **Responsibility Register check:** When `.sensemaking/register/developmental-responsibilities.json` is present, challenge any `fulfilled` or closure claim directly against the responsibility's recorded `fulfillment_criteria` and `evidence_and_limits`. Distinguish `in_progress`, `exercised`, `evaluated` and `fulfilled`; reject closure supported only by a contract edit, green unit tests alone, or a commit without the stated receiving evidence.
