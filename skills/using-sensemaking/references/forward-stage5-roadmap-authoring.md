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

## From a path to a product decision

### Developing the frontier across cycles

When advancing the selected direction requires substantive intellectual work,
the active agent can use the [Developing Frontier method](developing-frontier.md).
Hand over the relevant current Forward stages, competing directions, evidence,
beneficiary and open decisions. The receiver may challenge the diagnosis and
return a new possibility, realization or reason to keep the current path. If it
changes a stage premise, reconsider that stage and its dependents through the
existing typed-record lifecycle. A missing record remains unknown. A proposed
direction does not become owner-ratified merely because a skill originated it.
The candidate can also be used without a new Forward run when existing context
is adequate. No new store, mandatory artifact or automatic routing is implied.

For an open-ended undertaking, apply the [frontier distinction](developmental-ontology-v1.md#developmental-frontier-and-independent-execution)
to the beneficiary's work. The developmental frontier is the boundary between what someone can reliably do now and a consequential capability still out of reach. It can move while the responsibility stays open. Before claiming progress, try the work as a returning user. Choose a live uncertainty or newly possible move yourself. Predict where your choice and its strongest rival differ. Try that case and let the result change what you build, keep or abandon. Leave the next developer the consequence, what remains uncertain and a way to challenge it. Stop if the existing route suffices.

When the test itself is unclear, first explore a real attempt. Use its
surprise to design a comparison. Reserve a fresh case before claiming the
comparison generalizes. Give successors the aim and evidence, leaving
the solution open when testing independent discovery. Ask what they
changed because of their predecessor and what they rejected. In read-only
mode use available observations and name the first unperformed action.
Update the existing brief when authorized. No extra form is required.

Apply [adaptive depth](adaptive-depth.md) inside the chosen undertaking.
Start its first meaningful construction alongside prerequisite repair where
authorized. In read-only mode describe that construction and leave writes
proposed. Keep the roadmap as specific as the decision warrants.

For the next material choice, carry product design's beneficiary and competing
experience into architecture's predicted constraint. Give the builder a
concrete integration point, an observable outcome and a failure case. Give
the evaluator the strongest ordinary comparison, equivalent information,
and the observation that would change direction. Distinguish the useful
thing being built from the experiment about how it was developed. Defer
implementation detail that depends on discoveries yet to come.

On return, repair local defects locally. If both approaches work but the
beneficiary remains stuck, reconsider the experience. If a prediction fails,
return it to architecture. When a discovery enables new work, reopen the
earliest affected premise and change the selected path or explain why it
survives. Retain only decision-changing knowledge, its source and next check
in the existing living brief or appropriate canonical record. Preserve prior
reasons and mark displaced claims. These are handoffs, not new mandatory forms.
