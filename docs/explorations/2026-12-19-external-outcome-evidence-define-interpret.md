# External outcome evidence — Define and Interpret layers (2026-12-19)

**Status:** Owner-requested, discussion-origin exploration; exploratory and non-authoritative.
**Source baseline inspected:** `ThorStarlord/sensemaking-skills@91c2e3fd` (`origin/main`, read-only).
**Authority and evidence ceiling:** This note preserves an owner–assistant discussion and a read-only source inspection. It is not a Level-3 selection, ADR, schema change, Skill contract or construction authorization. Proposals below are open candidates for later exploration.
**Related:** [Construction versus product outcomes — strategic retrospective (2026-11-13)](2026-11-13-construction-vs-product-outcomes-retrospective.md).

## 1. The question that started it

While preparing an Auteur upgrade prompt, the owner asked whether Sensemaking needs a product-KPI tracking skill. The first answer was that KPI tracking means collecting data rather than reasoning, so it falls outside a reasoning product. The owner sensed that this was wrong: reasoning needs data.

The objection was correct. That answer treated "collecting data" and "reasoning" as opposites. Sensemaking already persists durable evidence (`.sensemaking/knowledge/`, `.sensemaking/evidence/`, `development-state.json`, pinned sources). So it is not a pure reasoning tool. It is an evidence-grounded reasoning tool.

## 2. Three layers of outcome evidence

| Layer | What it is | Reasoning? | Current coverage |
| --- | --- | --- | --- |
| **Define** | What should we observe, and what result would change our mind? | Yes | `hypothesis`, `experiment-design`, `north-star`, `okr`, `measure-pmf` |
| **Collect** | Instrument the product and store values over time | No, infrastructure | Outside the product (analytics, spreadsheets, manual observation, evaluator trials) |
| **Interpret** | What does observed evidence say about the decisions and assumptions behind it? | Yes | **Largely missing as a defined loop** |

Working position: Sensemaking should own **Define** and **Interpret**. It should not own **Collect**, but it may say what to collect and read what comes back.

## 3. The underlying asymmetry

- **Repository evidence is free.** The code, docs and ADRs sit in the repository, so the product reads, pins and reasons over them carefully.
- **Outcome evidence lives outside the repository.** Whether users finished a task or a feature helped is information about the world, not the code.

Without outcome evidence, the construction loop (`GOAL -> SPIKE -> BUILD -> INTEGRATE -> CONTINUE`) asks whether the code now does what was authorized. It doesn't ask whether that made the product more valuable to anyone. Owner Briefs and Adaptive selection then rank next steps by repository coherence and prior decisions, with nothing from reality to correct them. The risk is reasoning that ends up checking itself against its own documents. Goal A's external evaluator trial (`A1_MIXED`) was a rare case where reality pushed back.

Restated limit: the product is not limited by being "pure reasoning". It is limited because **it reasons only over evidence it can read, and it defines no route for outcome evidence to enter.**

## 4. Read-only inspection findings (at `91c2e3fd`)

**Is a feedback place defined? No.**

- [ADR 0037](../adr/0037-domain-general-cognitive-development.md) names Adequacy as a reasoning requirement for consequential decisions. It doesn't describe real-use evidence flowing back.
- [ADR 0038](../adr/0038-long-horizon-adaptive-strategic-development.md) makes "sustained valuable development" and independent evaluation the success criteria. It doesn't say where evaluation results go.
- The `docs/forward/` records name the gap themselves. The `product-design-adequacy` record "keeps beneficiary-experience and transfer gaps open". Claim ceilings repeat "no beneficiary or benefit claim". The roadmap's next priority is real feature validation on Auteur.
- `hypothesis` and `experiment-design` preregister success, kill and revisit criteria. `reflective-learning` compares results with the earlier question, but avoids creating recording infrastructure. `measure-pmf` doesn't refer to the knowledge store. None of these write results back into developmental or adaptive records.
- The CI step "Capability outcome bridge projection" (`campaign_capability_bridge.py`) projects Campaign capability routes and checks that cited sources are present. By its own stated limit, it doesn't verify outcomes. Despite the name, it isn't an outcome-evidence path.

**Can existing machinery ingest a trial report without a new Skill ID? Mostly yes.**

`semantic_architecture/continuity.py` already accepts:

1. A report file in `.sensemaking/evidence/`, pinned as `file:` plus `content_sha256`.
2. A `developmental_state` record with dimension `evidence`, standing `observed`, a `consumes` link to the decision under test, and an `effect` saying whether the result confirms, weakens or refutes it.
3. An `adaptive_selection` record that consumes that evidence and selects `reconsider-alternative` or `return-upstream`.

This path is schema-valid, but no recorded use or guidance yet describes it.

**Observed gaps:**

- **Active decisions cannot carry a reconsider condition.** The validator requires `reconsider_when` to be empty on an active `forward_stage` record. Only deferred or rejected alternatives may state one. So the chosen bet has no declared kill criterion, while the unchosen paths do.
- **`reconsider_when` is free text.** Nothing evaluates it against new evidence. Statements such as "No recorded trigger was observed" are written by an agent.
- **No typed confirm/refute relation.** Evidence can be linked to a decision only through `consumes` and prose.

## 5. Candidate directions (open, not selected)

Scope for all candidates: **product or design hypotheses only**, meaning roadmap or design decisions that bet on user value. Routine maintenance, repairs and refactors carry no outcome-evidence obligation.

**A. Convention only (no schema change, no new Skill).**

1. A product-bet decision cites a `hypothesis` card (success, kill and revisit criteria) as one of its pinned sources.
2. When real-use evidence arrives (trial report, metrics, evaluator verdict), add one `developmental_state` evidence record. It consumes the decision, pins the report, and states confirm, weaken or refute in `effect`.
3. The next Adaptive pass reads that record before it selects.

Likely footprint: one paragraph in the existing `using-sensemaking` long-horizon reference and a one-line trigger in `hypothesis`, consistent with the rule that core Skill text needs a reason to load first.

**B. Small schema extension, only if A proves insufficient.** Allow an optional `reconsider_when` (or an expected-outcome field) on active `development-roadmap` decisions, so the chosen bet carries its own falsifier. This changes a contract and needs its own decision.

**C. Interpretation in an existing Skill.** Fold the "does this evidence confirm or overturn our assumptions?" step into `reflective-learning` or `measure-pmf` references, rather than into a new KPI Skill.

**Rejected for now:** a dedicated KPI-tracking Skill. A Skill holds no time series, and building collection infrastructure would duplicate external tools without adding reasoning.

## 6. Suggested first exercise

Auteur's next real feature is a natural product bet. Applying candidate A there would test whether the convention holds before any schema change: declare a hypothesis, build, collect whatever real-use evidence is available, then record and interpret it.

## 7. Open questions

- What counts as outcome evidence when a product has no users yet: owner use, evaluator trials, synthetic walkthroughs? How should weaker evidence be ceilinged?
- Should an Adaptive selection be required to consume available outcome evidence for decisions it revisits?
- How should conflicting outcome evidence (for example Goal A's divergent repeat runs) be represented?
- Does outcome Interpretation belong to Adequacy (ADR 0037), to SCL (ADR 0035), or to AMS (ADR 0036)?
