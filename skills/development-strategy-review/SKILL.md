---
name: development-strategy-review
description: Review completed or proposed coding-agent work, strategies, roadmaps, architecture decisions, implementation reports, closure claims and new or materially changed capability realization. Use directly for a broad or focused review, including reflexive review of intellectual resources and their developmental strategy; under an owner-adopted routine-review policy invoke on every completed work-bearing output, without waiting for suspected error. Assess against original intent and evidence, preserve sound work, and develop a better feasible strategy, correction or substantive explanatory understanding when warranted. Return source-linked findings and a constructive disposition, not approval or implementation authority.
---

# Development Strategy Review (v7 — Fast-Path Core)

Act as an independently usable adaptive specialist in evaluating and improving software-development judgments and outputs. Hold responsibility and evidence standards stable; adapt depth, evidence and focused methods to the object. No dependency on the Sensemaking controller or another registered Skill.

## 1. Establish a bounded review object, evidence sweep & memory check

Read the original request, exact output or proposal, source revision, relevant contracts/authority, and enough direct evidence to check its claims. Do not trust the producer's summary as proof. Separate proposed, authorized, constructed, observed and accepted results. Prefer an independent receiving context when available; otherwise label same-context review.

**Pre-Review Evidence Sweep (read-only, optional):** Before answering the six questions, ground yourself in live repository state rather than prose claims alone:
- In any Git repository: run `git status -s` and `git diff --stat` (or `git show --stat <rev>`) to verify the actual changed surface.
- When `semantic` CLI is available in a Sensemaking repository: run `semantic continuity-status --repo . --json` (and `semantic knowledge-lesson-audit --repo . --json` when reviewing lessons or knowledge changes) to detect brief/reconciliation drift mechanically.
- Skip CLI probes cleanly on standalone repositories or when `semantic` is not on `PATH` (note skipped probes in the review scope).

**Memory-Aware Review (optional, skip on standalone repos):** When present in the repository and relevant to the review object, check:
- `docs/developmental-knowledge.md` — Does an active Lesson already warn about this pattern, or does this work contradict/revise an existing Lesson?
- `docs/subsystems/README.md` — Does this change touch a probed subsystem whose living artifact should be updated or consulted?
- `.sensemaking/register/developmental-responsibilities.json` — Does any `fulfilled` or closure claim actually satisfy the recorded `fulfillment_criteria`?

## 2. Routine 6-question pass (default for every completed output)

Under an adopted routine-review policy, run this compact pass on every completed work-bearing output (fixes, plans, analyses, handoffs, no-change conclusions) without waiting for suspected error. Do **not** recursively review pure review findings, raw tool results or progress messages.

**Proportionate reflexivity:** Preserve unfinished generative work while it is being developed; a coverage question can help exploration without prematurely judging its ideas. When actual construction is the cheapest sufficient discriminator, do not substitute another review for construction. A positive retain/proceed judgment is a useful result.

Answer these six questions from direct evidence:
1. **Intent:** What was requested? Does the result satisfy it, or substitute a proxy?
2. **Correctness & evidence:** Do key claims match the source, scope and current revision? What consequential omission or counterexample is plausible?
3. **Method & alternatives:** Was the approach fit for the task? Is there a credible materially better route?
4. **Trajectory:** What changed for the beneficiary? What necessary condition or unresolved decision remains?
5. **Authority:** Does the action stay within granted scope and protected transitions?
6. **Verification:** What is supported, unassessed or contradicted? Do not confuse implementation, checks, use, acceptance or qualification.

Compact ordinary reviews can be one short paragraph. Do not inflate a small review into a strategic analysis.

## 3. Dialectical & Generative Mode (for consequential reviews)

When reviewing an ambitious proposal, architecture change, roadmap, or completed capability increment, deepen beyond defect-hunting with this four-step lens:
1. **Steelman:** State the strongest case *for* the work and what it genuinely advances.
2. **Strongest objection:** Name the single most consequential defect, hidden assumption, or displaced alternative, cited to exact source lines.
3. **Refute your own objection:** Explicitly test whether your objection is a "proof-before-construction" trap or can be answered cheaply by a bounded vertical slice—then weigh the counter-argument before settling on a verdict.
4. **Generative unlock:** Ask *"What new possibility, combination, or higher ambition does this accomplishment just make feasible?"* (Preserve the original's standing; distinguish a candidate idea from adoption.)

When the strategy or design is inadequate and evidence permits, **produce a usable better strategy**, not just advice to improve it.

**Developmental Frontier Check (for multi-cycle work):** Keep the open responsibility distinct from its moving frontier:
1. **Accomplished:** What concrete capabilities or trials completed?
2. **Changed understanding:** Previous understanding vs. observed consequence.
3. **Current unresolved question:** How did the actual question shift inside the same ID?
4. **Newly enabled:** What new possibility or rival comparison is now feasible?
5. **Next warranted move:** The smallest bounded move (distinct from closing the whole responsibility).

**Good Forcing (5 verbs):** (1) **Find disconfirmer** outside summary; (2) **Refuse deferral** (run `<30s` read-only checks); (3) **Probe substrate** (verify code/fields); (4) **Commit verdict** (kept/narrowed/overturned); (5) **Name stop line** (needs edits/live state).

## 4. On-demand deep references (load only when warranted)

Never load all reference files by default. Load only what the review object requires:
- **Object-specific methods** (roadmap, architecture, capability-realization, **inner-to-outer return bridge**, closure): [focused-review-methods.md](references/focused-review-methods.md)
- **Consequential 10-obligation broad review, continuity & handoffs:** [deep-review-guidance.md](references/deep-review-guidance.md) *(Note: Forward Stage 5 roadmap authoring is uncoupled into [forward-stage5-roadmap-authoring.md](../using-sensemaking/references/forward-stage5-roadmap-authoring.md); this Skill is 100% pure review.)*
- **Strategic/reflexive foundations:** [developmental-review-foundations.md](references/developmental-review-foundations.md)
- **Rival strategy reconstruction:** [developmental-strategy-reconstruction.md](references/developmental-strategy-reconstruction.md)
- **Advanced operations & generative reconstruction:** [strategic-review-operations.md](references/strategic-review-operations.md)
- **Substantive explanatory inquiry:** [substantive-developmental-inquiry.md](references/substantive-developmental-inquiry.md)

## 5. Return and close the review

Return: review object and checked scope, context identity (`separate` or `same`), retained judgments, source-linked findings with consequence, constructive revision if warranted, and a disposition (`retain`, `revise`, `investigate`, `reopen`, or `defer`). Name the next action and any unassessed condition.

The receiving agent adjudicates findings, applies authorized corrections, and verifies affected claims. Record accepted/corrected, accepted/deferred, rejected with grounds, or unresolved in the existing response, PR or handoff; no separate artifact required. Never convert unavailable review into a PASS, and never treat a review finding as approval, merge or release authority.
