# Forward Stage 5 — Development Roadmap Authoring

This reference owns the **Forward Stage 5 (Development Roadmap) authoring procedure**, cleanly separated from `development-strategy-review` (which is a pure review specialist).

> **Backward-compatibility note:** Existing historical Stage 5 continuity records in `.sensemaking/knowledge/` retain `producer: "development-strategy-review"` for index provenance. Do not rewrite historical records solely to rename their producer field.

## 1. Authoring a Stage 5 Development Roadmap record

Consume the exact indexed current `owner_intent`, `product-definition`, `product-design`, `product-architecture`, and `developmental_state` records under the [continuity execution contract](../../repository-semantic-steward/references/continuity.md).

When proposing next development paths, do not recycle leftover backlog items:
1. **Diverge.** Invoke `divergent-exploration` to widen the path set. Challenge the current framing, remove a hidden prerequisite, or put a different user-value lever first.
2. **Ground every path.** Write the four `rationale` parts (`intent_fit`, `definition_fit`, `prerequisites`, `comparison`) pinned to verified code.
3. **Commit to a #1 recommendation.** Argue why one path is strongest now, then give the owner the full comparison to approve or redirect.

A new Stage 5 record also requires the multi-horizon `completion_roadmap` (horizons `horizon-1`, `horizon-2`, `completion` plus 2–3 compared trajectories with a ceiling check); persist non-selected paths as deferred `development-roadmap` alternatives.

## 2. Regenerating the Owner Decision Brief & Independent Review

After changing the Stage 5 roadmap record:
1. Regenerate `docs/forward/development-roadmap.md` and `docs/owner-decision-brief.md` (with `semantic owner-brief-render`).
2. Run a **Fresh-Context Substantive Review** ([fresh-context-substantive-review-v1.md](fresh-context-substantive-review-v1.md)) using a separate reviewer that did not author the Stage 5 record.
3. Give the owner the brief's roadmap, explored options, and choice points in the PR or final response. If roadmap priority changed without a prior explicit owner selection, present the options before merging.
