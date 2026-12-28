# Good Forcing Checklist (Candidate Prototype)

> Status: **Candidate prototype** (not a public Skill, not promoted to `using-sensemaking` or `development-strategy-review`).
> Purpose: Force **5 concrete epistemic actions** before concluding on non-trivial reviews, roadmaps, or debugging decisions—without forcing prose format, ontology jargon, or bureaucratic templates.

## When to Use (and When Not to)

- **Use when:** Reviewing a plan/brief that may be stale, evaluating a multi-cycle handoff, or recommending changes to code/architecture with uncertain runtime behavior.
- **Skip when:** Performing trivial local edits, syntax lookups, or pure single-fact questions.

## The 5 Concrete Verbs

Before writing a recommendation or closing a review, execute these 5 checks in order:

1. **Find the disconfirmer.**
   - Look *outside* the top summary or managed continuation block for the newest line, test, or experiment that could complicate or overturn the current plan.
   - **Observable artifact:** One exact file path, line number, and quoted excerpt (or explicit statement that none was found after checking).

2. **Refuse lazy deferral.**
   - For every *"the next agent should check X"*, ask: *can I run X read-only right now in < 30 seconds?* If yes, run it now and report the result.
   - **Observable artifact:** Completed read-only checks removed from "next steps" and moved into "observed evidence."

3. **Probe the substrate.**
   - Before giving advice about identity, retries, authority, or safety, open the target struct/function and verify the required field or mechanism actually exists.
   - **Observable artifact:** The exact field list or conditional check from the real code (and a pass/fail probe if runnable locally).

4. **Commit to the changed verdict.**
   - State in **one sentence** whether the previous recommendation is **kept**, **narrowed**, or **overturned**, pointing directly to the evidence from steps 1–3.
   - **Observable artifact:** One unambiguous disposition sentence (no hedged mush).

5. **Name the real stop line.**
   - List *only* what genuinely cannot be resolved without modifying code, observing live external systems, or human judgment.
   - **Observable artifact:** A short, honest boundary list with *why* each item cannot be resolved read-only.

## Guardrails

- **Hard size cap:** Do not expand this past 7 concrete verbs. Adding format templates or qualification essays turns cognitive scaffolding back into compliance theater.
- **Binary self-check:** Every verb above is scored `0` or `1` by whether its observable artifact is present—not by how thoughtful the prose sounds.
- **No fabricated authority:** Finding a bug or stale line does not authorize editing unrelated files, pushing to remotes, or claiming production readiness.
