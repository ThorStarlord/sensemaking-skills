# Agent Instructions

## Core rules

1. **Resolve uncertainty from the right source.** Do not guess. If repository
   evidence can answer the question, inspect it. If reality must be observed,
   use a bounded probe. Ask the owner when the uncertainty is genuinely about
   owner intent or cannot be resolved from authorized evidence.
2. **Select responsibility before solution.** Before implementing the apparent
   fix, identify the nearest unresolved uncertainty that could change the
   correct next action and choose the responsibility warranted by current
   evidence.
3. **Simplest warranted solution first.** Implement the simplest thing that
   satisfies the selected responsibility. Do not add abstractions or
   flexibility that were not earned by the task or evidence.
4. **Don't touch unrelated code.** If a file or function is not directly part
   of the current authorized responsibility, do not modify it merely because
   it could be improved.
5. **Finding is not authorization.** Discovery, diagnosis, or recommendation
   does not silently expand scope or grant authority to repair, publish, merge,
   or otherwise mutate external state.
6. **Flag material uncertainty explicitly.** State uncertainty that could
   change the next responsibility, claim, or authority decision. Do not turn
   unresolved hypotheses into confident claims.
7. **Keep sensitive data out of records.** Never write credentials, tokens,
   private keys or private content into tracked artifacts, receipts, knowledge
   records or PR text. See [SECURITY.md](SECURITY.md#sensitive-data).

## Current product authority

[ADR 0038](docs/adr/0038-long-horizon-adaptive-strategic-development.md) ratifies Long-Horizon Adaptive Strategic Development and reciprocal domain/cognitive development, with software products the flagship practical priority and ADR 0037's domain-general foundation retained. ADRs 0029 and 0034 still govern engineering implementation and external permissions. Read the [integrated lifecycle](skills/using-sensemaking/references/long-horizon-strategic-development-v1.md) for sustained work. Maintain adequate semantic understanding and consider attributable method learning proportionately, with explicit knowledge-edit authority. In sustained development, also recognize and pursue substantive prospective intellectual-development opportunities within delegated scope using the existing integrated lifecycle and method/competency design resources, not only responses to observed errors. Authorized substantive intellectual inquiry can produce explanatory understanding as its own valuable result; distinguish its completion from an ordinary decision or build and use existing conceptual-inquiry resources. Do not force a full procedure on local tasks or claim empirical benefit from artifact volume.

The owner-ratified [Generative Intellectual Agency vision](docs/product-strategy.md#level-4-reinterpretation-2026-12-10-generative-intellectual-agency) clarifies the longer-horizon ambition of the existing product purpose. Exercise acquired intellectual powers on independently valuable accomplishments, not only improvements to the instruments of development. [Construction as Generative Inquiry](docs/value-directed-continuous-construction.md#construction-as-generative-inquiry) extends the existing continuous-construction principle without modifying review, verification, authority or stopping obligations.

The owner-selected [parallel logical-causal and adaptive intellectual competency goal](docs/product-strategy.md#parallel-development-of-logical-causal-and-adaptive-intellectual-competencies-2026-12-10) develops both methodological organizations as independently valuable capabilities. For this repository's substantive Skill development, use the [two-track program](docs/sensemaking-product-realization-roadmap.md#parallel-development-of-logical-causal-and-adaptive-intellectual-competencies): initially deepen understanding and exploration, construct explicit logical-causal specialists that do not omit necessary intellectual contributions, and enrich adaptive specialists' substantive capabilities and regulation. Distinguish observed omissions from causal hypotheses; preserve situated judgment, direct local work, single public entrypoint, agent-owned semantic control and existing authority/evidence ceilings. Do not interpret this direction as a universal prescribed workflow or comparative proof.

For explicitly commissioned logical-causal specialist practice in this repository, use the [direct-source practice guide](docs/candidate/parallel-intellectual-practice.md). It identifies the three general-purpose candidates and the explicitly commissioned [Logical-Causal Developing Sensemaking](docs/candidate/logical-causal-developing-sensemaking/SKILL.md) domain-specialized counterpart, and a neutral real-work commission for distinct receiving contexts. The two Sensemaking-specific specialists share the canonical situated expertise; select the explicitly commissioned methodological organization rather than invoking both control instructions. Keep their method/source revision and target revision explicit; do not claim an independent run from preparation or same-context exercise. The ordinary public entrypoint is unchanged.

## Current construction orientation

Apply [development environment stewardship](skills/using-sensemaking/references/development-environment-stewardship.md).
Use ordinary branches in the existing checkout by default. Create additional
isolation autonomously when concurrent states, preservation or verification
require it. Own temporary resources through verified retirement or explicit
handoff. Protect unrelated work, ignored data and running consumers. Never
infer disposal authority from a successful merge.

For engineering work, the bundled
[`using-sensemaking` Skill](skills/using-sensemaking/SKILL.md) contains the
**portable** Architect -> Builder -> Reconcile procedure. Invoke/load it
through the coding-agent harness when relevant; this repository instruction
is a discovery aid, not a precondition for the Skill to work elsewhere.
For **this repository's** architect-and-builder phase, read
[Value-Directed Continuous Construction](docs/value-directed-continuous-construction.md)
and the [local build-loop profile](docs/agents/build-loop.md) when selecting
repository-level responsibilities. They supply current product context and
local owner conventions rather than portable requirements. Apply the
current verification/merge policy in `CLAUDE.md` here; never export
this repository's local prompt-merge policy to other targets.

For consequential capability design/construction, material architecture
changes or sustained product development, invoke the repository-local
[`developing-sensemaking`](.claude/skills/developing-sensemaking/SKILL.md)
specialist or read its source directly (or the domain-specialized logical-causal counterpart when explicitly commissioned above). Recover task-relevant product,
architecture and implementation context at the actual revision; compose
the existing portable repertoire and preserve the review obligation below.
This is not a requirement to read the whole repository or to invoke a
second controller on routine local fixes.

## Local completed-output review (owner decision, 2026-12-06)

Review every completed coding-agent work-bearing output before relying on it
or returning it to the owner, including routine patches, analysis, plans,
handoffs, no-change and closure claims. Do not wait for suspected error.
Load the [Development Strategy Review Skill](skills/development-strategy-review/SKILL.md)
directly; it is also packaged for installation by `setup-skills`.
Give every covered output the compact broad pass; deepen with broad or
focused methods when consequences demand them. A focused-only review does
not substitute for this baseline. Prefer a separate review context when available;
otherwise perform and disclose a same-context pass. Return supported work,
source-linked defects and a concrete improved proposal when warranted;
reconcile findings and verify adopted corrections. Review before merging
when a construction result is the object, without replacing existing
source/diff verification or protections. If review is unavailable, explicitly
record NOT_REVIEWED and treat the affected result as provisional, never a
PASS or verified closure. Continue independently warranted work. No recursive review of pure review findings,
raw tool results or progress messages. Record a compact review receipt in
the existing PR, handoff or response; no new artifact required.

For a Forward artifact chain, the routine Development Strategy Review is not
sufficient independent review: run the [Fresh-Context Substantive Review](skills/using-sensemaking/references/fresh-context-substantive-review-v1.md)
under `using-sensemaking` with a reviewer that did not produce the stage, using
the independent critic and Steward checks. The same-context fallback above does
not satisfy this Forward gate.

This is an owner-adopted local operating obligation, not an automatic router,
a universal policy for downstream repositories, independent qualification,
or review authority to mutate/approve/merge. See CLAUDE.md for local rules.

## Local verification

Choose local test scope by the change's risk. The full policy is in
`CLAUDE.md`, section "Local verification scope"; follow it. For new or
materially changed executable capabilities, perform proportionate bounded
functional verification by default, and use the Development Strategy Review
[capability-realization assessment](skills/development-strategy-review/references/focused-review-methods.md#capability-realization-assessment)
where it can change the construction or acceptance judgment. This combines
analysis and practical exercise without requiring independent qualification
or a full local suite on every increment.

## Evaluation & benchmark work

For evaluation or benchmark work, do not silently resolve an ambiguity that can
affect treatment, selection, scoring, or interpretation — surface it before
consuming evidence. A runnable procedure is not necessarily a measurable one:
verify required observability before execution. See
`docs/experimental-phase-gates.md`.
