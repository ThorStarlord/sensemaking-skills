---
name: developing-frontier
description: Candidate specialist for advancing Frontiers 3 (missing knowledge) and 4 (missing conceptualization) when existing evidence is insufficient or the problem framing itself is wrong.
---

# Developing Frontier (Candidate Prototype)

> Status: **Candidate prototype** under `docs/candidate/` — not a public Skill, not promoted to `using-sensemaking`.
> Scope: Targets **Frontier 3 (missing knowledge)** and **Frontier 4 (missing conceptualization)** from `docs/developmental-knowledge.md` (Lesson 19).
> For Frontiers 1–2 (*missing information* and *missing understanding*), use the existing 5-verb **Good Forcing** check in `skills/development-strategy-review/SKILL.md` and `skills/using-sensemaking/references/independent-execution.md` instead of duplicating them here.

## When to Invoke

- **Use when:** Read-only evidence gathering has stopped revealing new answers—the needed knowledge *does not exist yet*, or the current problem framing keeps producing stuck/ambiguous choices.
- **Skip when:** Existing repo evidence already resolves the question (Frontier 1–2), or the task is a routine local fix.

## The 5 Concrete Frontier-Building Verbs

1. **Name the missing knowledge (not just missing file).**
   - State the exact question that **no existing file or doc can answer yet**—and why reading more docs will not resolve it.
   - **Artifact:** One sentence naming the uncreated evidence and the rival possibilities it separates.

2. **Challenge the problem framing (Frontier 4 check).**
   - Ask: *"What shared assumption do all current options take for granted? What if the real bottleneck is a level above or below where we are looking?"*
   - **Artifact:** One concrete alternative framing (even if rejected) with the condition that would make it win.

3. **Build the smallest knowledge-producing probe (Frontier 3).**
   - Construct a bounded, reversible experiment, script, or vertical slice that **generates new observation** rather than debating hypotheses.
   - **Artifact:** Executed command/probe + exact observed output (or explicit stop condition if execution requires external/live authority).

4. **Record the frontier shift.**
   - Update the boundary in one crisp triple: `previous question → observed surprise → new unresolved question` (keeping the responsibility ID stable if it is the same endeavor).
   - **Artifact:** The explicit 3-part shift line so a fresh successor inherits the *new* question, not the retired one.

5. **Draw the honest claim ceiling.**
   - Separate what the new observation **actually established** from what still requires larger-scale construction, different models, or human judgment.
   - **Artifact:** One-line ceiling statement + next smallest discriminating move.

## Guardrails

- **No proof-before-construction catch-22:** Do not demand complete test specifications before building a tiny reversible probe that discovers what actually breaks.
- **Hard size cap:** Keep this candidate under 4 KB and 5 verbs so it remains cognitive scaffolding rather than compliance theater.
- **No fabricated authority:** Finding a better framing or running a local probe does not authorize modifying unrelated repositories, merging failing checks, or claiming broad generalization.
