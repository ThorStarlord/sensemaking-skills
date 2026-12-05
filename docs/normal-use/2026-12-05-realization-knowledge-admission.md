# Realization knowledge admission and standing projection — 2026-12-05

**Scope:** epic [#1285](https://github.com/ThorStarlord/sensemaking-skills/issues/1285), P8 continuation after [PR #1288](https://github.com/ThorStarlord/sensemaking-skills/pull/1288) (merged `e9e558a9`). Base `origin/main` `e9e558a9`. Local unit and synthetic tests NOT_RUN per [CLAUDE.md](../../CLAUDE.md#local-verification-scope); hosted CI is the test authority.

## 1. Recall deficiency (RECALL)

Inventory of reviewed knowledge at committed revision `3586ba1e`: 75 packs, 494 claims, 910 relations. The `goal` kind appeared three times, all in `product.json`. No claim stated the realization target, the R1–R7 criteria, the B1–B4 milestones or the T1–T6 transitions. Matches for "realization" were false positives (for example, possibility dimensions and a dated observation).

Lexical search for "coherent product realization" returned five unrelated claims: base review projections, possibility families, goal-family bridges and a consequence assessment.

| Candidate cause | Finding |
| --- | --- |
| **Knowledge coverage** | **Primary.** Zero claims represented the target, its criteria, milestones or transitions. |
| Relationship coverage | Compounding: no reviewed edge connected any realization element to the purpose goal. |
| Search vocabulary | Secondary: "realization" also names a ProductPossibility dimension, so lexical matches drift toward possibility records. |
| Ranking | Secondary: generic tokens ("coherent", "product") match unrelated claims. |
| Currentness | Not the cause: the authored target is current (2026-12-05); it was absent from knowledge, not stale in it. |

## 2. Representation (RELATE)

The existing product pack, `.sensemaking/knowledge/product.json`, was extended rather than replaced by a new pack. Its existing lines are unchanged: the diff is 953 insertions and no deletions. Added: 24 claims and 52 relations using only accepted kinds and predicates.

| Epistemic layer | Representation | Authority |
| --- | --- | --- |
| Intended product state | `goal:coherent-product-realization`, `goal:r1`–`goal:r7`, `goal:b1`–`goal:b4` (`declared`) | delegated, model or roadmap document |
| Selected commitment | `decision:integrated-realization-target` (`declared`), with conception A/B and route alternatives | delegated |
| Claim-level separation | `con:realization-claims-separate-levels` (constraint) | delegated |
| Conditional mechanism | `hyp:t1`–`hyp:t6` (`hypothetical`, relations `enablesConditionally`, `establishment: hypothesized`) | hypothesis, architecture document |
| Observed accomplishment | three `observation` claims with `claim_ceiling` and `assessed_at_revision` | document or code |
| Boundary | `ng:realization-as-backlog-completion` (non-goal) | delegated |

Intended criteria are goals, not capabilities. No R-criterion is represented as already achieved.

Alternatives rejected: a separate pack (would duplicate the product goal tree); capability claims for R1–R7 (would present intent as achieved); standing as goal attributes (drifts and stores achievement inside intent); document-only status quo (the deficiency being corrected).

## 3. Admission and consumers (RECONCILE)

- Preflight on the in-place pack: `SEMANTIC_KNOWLEDGE_PROPOSAL_VALID`, 35 claims checked, 98 existing endpoints, 116 affected incoming relations.
- Review found two inaccuracies, corrected before commit: the decision's alternatives were initially described from memory rather than the sources (the sources name conceptions A/B and the component-first, delivery-first and new-planner routes), and an observation's assessed revision pointed at the wrong commit.
- Commit `3ff4db5d` on this branch. Gate: `knowledge-build` at that exact clean commit (temporary checkout, scratch database outside the repository): `SEMANTIC_KNOWLEDGE_INDEXED`, 556 claims, digest `7ab25b72…`.
- Consumer at `3ff4db5d`, search for "coherent product realization" (default cache, after PR #1288): the top eight included the target goal, the target decision, T6, the non-goal and the realization-miss observation.
- Consumer at `3ff4db5d`, product-outline: all 15 goals returned, including R1–R7 and B1–B4.

## 4. Relationship-coverage limits found through the consumer (RECONCILE)

Two outline limits made the admitted structure hard to read by default. Both are now addressed in a separate branch, `claude/outline-goal-hierarchy-visibility-20261205`:

1. **Hierarchy hidden by ordering.** The outline applied one global bound to all `serves_goal` edges, sorted by goal id. For `goal:domain-general-cognitive-development`, five of 34 serving records were shown, and the new link from the realization goal was not among them. Commit `d5ee8940` places goal-to-goal edges first under the same bound. Totals and omitted counts are unchanged.
2. **Standing not projected.** No consumer surfaced observation claims that reference a goal. Commit `81c4887d` adds a bounded `assessed_standing` list to each goal, with totals, omitted counts and `assessed_standing_not_assessed`. Observed result: R1 shows one observation, R4 shows two, and R2, R3, R5, R6, R7 and every B-milestone show `NOT_ASSESSED`.

Remaining limits, not fixed here: the flat envelope is capped at 50 claims and 50 relations, with 46 claims omitted in the observed run, so standing observations can fall outside the flat list while their per-goal records remain complete; capability serving edges remain bounded (85 total, 35 omitted); search remains lexical.

## 5. Consequential decision (ACT)

**Essential accomplishment still deficient:** R5 sustained strategic realization, together with the decision-time reach of R4. A returning agent orients through product-outline. Before this episode that view showed intended goals and their declared service edges, but not what had been recorded about each criterion's standing. Reconstructing the remaining difference therefore required reading prose or per-claim `explain` calls.

**Condition or relationship causing it:** the outline's projection contained no edge from observation claims to goals, so recorded standing was not part of the orientation view at all.

**Alternatives:**

- Per-goal `explain` calls: already possible, but discovery-dependent and not in the orientation view.
- A new operation for realization status: adds a control surface, which ADR 0029 and ADR 0038 exclude.
- Standing stored as goal attributes: drifts and presents intent as achieved.
- Prose-only status: the current state.

**Selected:** an additive, read-only `assessed_standing` projection inside the existing product-outline. It uses existing `references` edges and observation claims, is bounded like the surrounding fields, and states NOT ASSESSED where nothing is recorded.

**Contribution to the whole:** R5 and R4 can now reconstruct the realized standing of R1 and R4 from reviewed knowledge, and the absence of standing for R2, R3, R5, R6 and R7 is visible rather than implied. This makes the remaining difference legible to a returning agent. It does not claim any criterion is achieved.

## 6. Verification and ceilings

- Observed: admission preflight, `knowledge-build` at the committed revision, search and product-outline at `3ff4db5d` using the working code on the ordering branch, and the standing counts above.
- Not observed: hosted CI for these branches (pending when this note was written); unit and synthetic tests (NOT_RUN); decision influence; retrieval quality; any cognitive or product benefit.
- The admitted claims are declared or observed records of a delegated design and its observed results. They are not authority verification and do not establish semantic truth.
- The three observations are limited to one environment and recorded revisions, and each carries its claim ceiling.

## 7. Realization state after this episode

- **R1:** source delivery witnessed (PR #1286 receiving run); host load and independent appropriation not assessed.
- **R4:** default reuse restored in the owner's environment (observed); the realization target is recallable at a committed revision (observed); decision-time use in a later consequential choice is not established.
- **R2, R3, R5, R6, R7; B1–B4:** no observations recorded. Standing is NOT ASSESSED. This is the next honest gap, and it closes only through real use recorded as observations, not by more representation.

## 8. Refresh-cache reassessment

This episode did not need `--refresh` of the default cache. The default search and outline worked after PR #1288, and `knowledge-build` succeeded through a temporary checkout into a scratch database. The redirected-cache publish failure (WinError 17) remains a real limitation. The explicit `--index-dir` alternative works, and the atomic staged publish was not changed. Broader storage redesign is not warranted by current evidence.

## Next responsibility

Make real use of the recorded standing: in the next consequential software decision, record whether the orientation view and the admitted criteria changed the choice, and record an observation for the criterion it exercised. Do not add representation for its own sake.
