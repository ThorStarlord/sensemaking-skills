# Multi-horizon roadmap and Adaptive diagnostic exercise - evidence (2026-12-20)

Agent-authored evidence for the first prospective exercise of the Stage 5
completion roadmap and Adaptive diagnostic contracts on sensemaking-skills
itself. Inputs read on 2026-12-20: origin/main at f126a72a, the current typed
records in .sensemaking/knowledge/, `.sensemaking/evidence/2026-12-19-auteur-live-cycles.md`,
and ThorStarlord/auteur PR #867 read with `gh pr view` (merged; title
"Sensemaking f126a72a upgrade, Stage 2 divergence, and Cycle 3 recommendation").

## Owner request (2026-12-20)

The owner asked for Stage 5 roadmaps that reach a completed, usable product rather than next-PR ticket picking, for a diagnostic Adaptive brief, and for a fix to the Stage 2 rationale-enrichment cascade exposed in Auteur PR #867.

The owner also asked the exercise to account honestly for the real Auteur evidence and for when to run cold-start or empirical trials.

## Code and state facts

C1. Recent construction PRs #1422, #1425, #1426 and #1429, and this change, each add fields, validators or rendering sections to continuity.py or the owner brief renderer, the same record boundary.

C2. Every friction item reported by the two Auteur live cycles was a defect in Sensemaking tooling (pack bloat, handoff blocking, selection identity, CLI and Skill skew, broken installed links, discoverability, label churn), not an observation about Auteur feature outcomes.

C3. Auteur PR #867 added rationale to an existing Stage 2 record; before this change the successor record changed identity and Stages 3-4 had to consume the new identity, so enrichment forced re-authored downstream reviews.

C4. Auteur PR #867 recorded an upgrade to f126a72a with skill-compat COMPATIBLE in one pull request; no setup stall is recorded for Auteur, although earlier cycles hit installed-link friction (C10), so setup was not friction-free.

C5. The Auteur cycles were run by coding agents that already held Sensemaking history and repository context; no agent without that history has run Stage 1-5 from the installed Skills alone.

C6. Recorded real-outcome data: zero observations from an independent user, beneficiary or external evaluator of sensemaking-skills; the Auteur cycles are agent-authored and not independently confirmed, and the Auteur CI baseline was not green.

C7. Tests, renders and hosted CI verify that records validate and views render; they do not show that the Forward or Adaptive output improved any owner or agent decision.

C8. ADR 0037 ratified domain-general cognitive development as the product purpose while the current engineering specialization stays repository understanding.

C9. This owner request is itself an owner redirect asking for reasoning the brief lacked: completion horizons, adapter-debt checks and a diagnostic Adaptive rationale.

C10. The installed-link friction in the Auteur cycles shows the installed Skill tree did not carry every reference the cycles relied on.

C11. No adopter has used knowledge-build, queries or renders without the Skills, and no one-off Forward commission has been requested.

C12. The rejected and deferred architecture alternatives (separate routing runtime, per-stage stores, no-index direct JSON) have no triggering event: Auteur installed and ran the CLI and the single agent controller ran both cycles.

## Exercise judgment

J1. Verdict: mixed. Auteur cycles found real defects that made the tooling more robust, but Sensemaking-side work is accreting optional schema fields at one boundary with no outcome evidence, a hard-gains pattern.

J2. The next cycle should stop adding continuity schema and run an empirical trial: an agent without Sensemaking history uses only the installed Skills on the next Auteur feature, and the owner rates the brief.

J3. Guardrail: if the next cycle needs another optional field on the continuity_v1 profile, or the cold-start agent cannot reach a Stage 1 record from the installed Skills alone, stop coding and return upstream to Product Architecture.
