## SessionStart hook

At session start, the **using-sensemaking** bootstrap skill is available to agents
where it is installed. If the Skill tool does not list it (for example in a fresh
cloud session), read `skills/using-sensemaking/SKILL.md` directly, or install it
from this checkout with `sensemaking-skills setup-skills --target claude --scope user`.

This skill teaches agents:
- Fog classification (4 types)
- When repository sensemaking is warranted
- How to read artifact outputs
- How to interpret validator errors (JSON format)
- How to select responsibility before Skill
- Bounded retry logic and escalation
- When validation, reconciliation, repair verification, continuation, or stopping is warranted

**Agents invoke this skill** via the Skill tool: `/skill using-sensemaking`

**The hook does NOT**:
- Inspect your repository
- Classify fog type
- Invoke workflows
- Validate artifacts

Those are agent responsibilities, taught by the skill and the agent-native operating workflow.

See `.claude/hooks/sessionstart.md` for full hook documentation and testing guide.

No executable hook is configured (`.claude/settings.json` is `{}`); the bootstrap
reaches agents through this file plus the installed `using-sensemaking` skill.
Disposition of deterministic scripts and hooks:
`docs/decision-orchestration-boundary.md`, section "Deterministic machinery and hooks".

---

## Agent skills

### Issue tracker

Issues and PRDs live as GitHub issues. See `docs/agents/issue-tracker.md`.

### Triage labels

Five canonical labels using the skill defaults. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context repo — `CONTEXT.md` at root, ADRs in `docs/adr/`. See `docs/agents/domain.md`.

### Source-linked semantic knowledge (sustained stewardship; task-relevant use)

This repository also maintains reviewed architectural memory under
`.sensemaking/knowledge/*.json`. When historical decisions, component ownership,
constraints, or alternatives could materially change a coding decision, read
`skills/repository-semantic-steward/SKILL.md` and use its lightweight RECALL
path (or inspect the Git-authored records directly if no exact-commit SQLite
index is available). When an earlier incident or methodological lesson could
materially affect a consequential method choice, repeated failure or important
engineering decision, consider a narrow, source-grounded RECALL before committing
to an approach. Check the lesson's recorded conditions (scope, claim ceiling,
revisit condition), provenance, limitations and counterevidence, then apply,
adapt or reject it as warranted. Routine work does not require a lesson lookup.
Inspect decisive original sources; a knowledge claim
is not permission or semantic truth. Do not bootstrap a complete index or
restart strategic analysis before an otherwise warranted local build.
For sustained development, follow the reciprocal intellectual-development responsibility in AGENTS.md and the integrated lifecycle, including prospective opportunities as well as reusable method experience. Selectively maintain consequential knowledge under explicit knowledge-edit authority; do not repeatedly bypass stewardship merely because each local task is clear. This is a pointer for **this repository**, not proof of native discovery by
other coding-agent harnesses or target repositories.

## Current operating discipline

Follow [environment stewardship](AGENTS.md#current-construction-orientation)
for checkout choice, service ownership and cleanup across sessions.

For the present owner-endorsed **Value-Directed Continuous Construction**
approach, see `docs/value-directed-continuous-construction.md`. Use the current
product definition and Level-3 compass, combine Architect + Builder judgment,
explore alternatives proportionately, and use source-linked
RECALL -> BUILD -> RECONCILE where it changes a consequential decision.
This guide does not alter ADR authority or the local verification policy below.

The active coding agent owns the top-level control loop (ADR 0013). Use
`docs/agent-native-operating-workflow.md` as the current operating map.

- **Choose responsibility before Skill.** Resolve the nearest unresolved
  decision-changing uncertainty before committing to an eventual solution.
- **Decision is not orchestration.** Sensemaking selects the responsibility
  warranted by current evidence. Execution/orchestration coordinates how the
  selected responsibility is performed. Do not restore automatic downstream
  routing merely because a runtime path exists.
- **Cognitive safeguards at consequential choices.** Apply the existing
  [AMS cognitive failure recognition and correction](skills/using-sensemaking/references/metareasoning-policy-v0.md#5b-cognitive-failure-recognition-and-correction-conditional)
  when goal fit, alternative coverage, omission cost, or a proposed terminal
  stop is materially uncertain. Do not treat the completion of a
  self-selected increment as exhaustion of owner scope.
- **Completed-output review (owner decision, 2026-12-06).** Apply the
  [local review obligation in AGENTS.md](AGENTS.md#local-completed-output-review-owner-decision-2026-12-06)
  to every completed work-bearing coding-agent output, including routine
  work. Load [Development Strategy Review](skills/development-strategy-review/SKILL.md)
  directly. Give every covered output a compact broad pass, then deepen
  with broad or focused review when warranted; prefer separate context,
  disclose same-context fallback, reconcile and verify adopted corrections.
  Record a short receipt (object, checked evidence, findings/retained result,
  context and limits). This is not recursive review, a human approval gate,
  automatic routing, or permission to bypass CI/authority. A Forward artifact
  chain additionally requires the independent [Fresh-Context Substantive Review](skills/using-sensemaking/references/fresh-context-substantive-review-v1.md)
  under `using-sensemaking`; a producer of the stage cannot be its sole reviewer.
- **Validation is not closure.** Mechanical PASS makes an artifact eligible
  for semantic use; it does not prove the conclusion, work claim, or original
  finding is resolved.
- **Finding is not authorization.** Diagnosis, recommendation, implementation,
  validation, owner decision, publication, and canonical closure are distinct
  lifecycle states.
- **Research hypotheses are not architecture.** Long-Horizon Adaptive Strategic Development and reciprocal cognitive development are the ratified product **purpose** (ADR 0038, preserving ADR 0037's domain-general foundation). Generic runtimes, domain-specific package frameworks and formalized decision-theory implementations remain separate unqualified architectural questions.

See `docs/decision-orchestration-boundary.md` for the control-ownership boundary
and `docs/research/control-model-research-agenda.md` for explicitly non-ratified
research paths.

## Choosing and building an increment

For a consequential new capability, material architectural/design change or
sustained development of **this repository**, invoke
[`developing-sensemaking`](.claude/skills/developing-sensemaking/SKILL.md)
as a repository-situated product-development specialist, or read its current
source directly if the host does not discover it. When explicitly commissioned, use its [situated logical-causal counterpart](docs/candidate/logical-causal-developing-sensemaking/SKILL.md) instead; both share canonical Sensemaking expertise, but do not combine their methodological control instructions in a matched exercise. The selected specialist composes the existing
portable repertoire with actual product/implementation context; it is not a
second controller, a distributed registered Skill or a whole-repository
reading requirement. Use the existing local review obligation and the
capability-realization focused operation for materially changed capabilities.

The intended product purpose is Long-Horizon Adaptive Strategic Development ([ADR 0038](docs/adr/0038-long-horizon-adaptive-strategic-development.md)); use the [integrated sustained-development lifecycle](skills/using-sensemaking/references/long-horizon-strategic-development-v1.md) to connect strategic selection, semantic stewardship and methodological learning; its current engineering specialization remains ontology-grounded repository understanding and prospective reasoning ([ADR 0034](docs/adr/0034-ontology-first-adaptive-sensemaking.md));
the [portable `using-sensemaking` Skill](skills/using-sensemaking/SKILL.md) is
its single public entrypoint. Its **Architect -> Builder -> Reconcile
construction capability** is an optional downstream use, and this repository's
own construction phase uses it. The Skill can operate after loading in a target
repository without `CLAUDE.md`, `AGENTS.md`, `CONTEXT.md`, an index, or a
Sensemaking CLI. The rules below govern how **this** repository is built, not
what the product does for users. For **this
repository's** product-value orientation read
[Value-Directed Continuous Construction](docs/value-directed-continuous-construction.md);
for **local** branch, review and merge conventions read
[the build-loop profile](docs/agents/build-loop.md) and the PR rules below.
The roles may interleave in one active coding agent, without a planner,
approval gate, or new semantic authority. For multi-increment strategic
missions, `strategic-sensemaking-loop` supplies continuation under the
`using-sensemaking` controller.

**Construction continuation (current phase):**
`GOAL -> SPIKE (only if needed) -> BUILD -> INTEGRATE -> CONTINUE`.
A spike resolves decision-changing uncertainty; it does not finish the capability.
After a spike or merged PR, compare current behavior with the authorized
end-to-end outcome. If a necessary vertical layer remains missing, build the
next warranted, authorized increment rather than automatically expanding
unit/integration tests, an evaluation harness or external qualification.
Apply verification required by the change and current repository policy;
do not ignore known consequential defects or confuse CI with closure.
Within an explicitly delegated terminal mission, continue across bounded
responsibilities until the outcome is satisfied, no further work is warranted,
or a genuine authority, safety or external boundary stops progress. A bounded
repair request does not silently authorize a larger mission.

- **Before selecting:** inspect the last relevant PR/readout and current
  source reality. Read the compass proportionately: `CONTEXT.md` "Current
  product definition", `docs/product-strategy.md`, accepted ADRs including
  0029 (scope) and 0031 (destination), the stewardship plan's sections 12
  (value criteria) and 14 (indicative construction order), and `STATUS.md`
  "Current next step". Root `roadmap.md` is historical, not a backlog.
- **For every PR:** include a brief source-grounded decision note in its
  description. A simple repair can take two sentences. Explore qualitatively
  and proportionately, without fixed candidate counts or numeric scores;
  a full Level-3 funnel requires a real strategic reopening.
- **While building:** revise the note when the design changes within the
  same goal and authority. Return to selection if the outcome, responsibility,
  scope or protected boundary materially changes.
- **After building:** review and integrate within authority, retain routine
  evidence in PR/Git, reconcile consequential semantic knowledge, and update
  `STATUS.md` only when it changes strategic/capability state or the next
  agent's decision context.
- **Product authority:** accepted owner intent, current product strategy,
  applicable ratified ADRs and authoritative product sources govern within
  their scope. Code, an index, or a past increment's source list does not
  create or restrict normative authority. Both existing stewardship goals
  remain authored; no automatic consolidation is implied.

## Verification discipline (artifacts are the API)

This repo's founding principle is *artifacts are the API between skills*. Field names
are part of that API. These rules exist because each was violated and caused a real bug.

- **Field names are part of the contract.** Before writing code that reads a machine
  field from an artifact, confirm the field name is declared in
  `skills/workflow-planner/references/artifact-contracts.yaml` for that artifact.
  Producers and consumers must agree on field names — do not read fields from memory.
  The test that enforced this for routing field reads, `tests/test_field_contract_agreement.py`,
  was retired with the auto-routing consumer it guarded (see
  `tests/quarantine-retired-runner/README.md`). If you add a field-read alias to the runtime,
  declare it in a contract too.
- **Artifact *paths* are part of the contract, too — not just field names.** One component
  owns path resolution: the runtime, via `OrchestrationRunner._resolve_artifact_path`
  (which session-scopes paths). Any component that *writes* an artifact (e.g. a skill
  executor) must receive the resolved path from the runtime — passed as
  `context["expected_output_path"]` — and write exactly there. Never recompute
  `artifacts/<id>.md` independently. Producers and consumers must agree on *where* an
  artifact lives, not only *what* is in it. A flat-path-vs-session-path mismatch once made
  an executor report success while the runtime saw `ARTIFACT_NOT_FOUND`. See ADR 0010.
- **A validator rule must trace to a real consumer.** Before a validator enforces a
  format or shape, confirm something downstream actually parses it. Enforcing a convention
  nothing consumes produces false failures and fights the producer's natural, valid output
  — an `Lx`-only evidence-line format (read by nothing downstream) repeatedly rejected
  valid bare-number citations until it was relaxed to accept both.
- **"Done" requires running the real path.** Structural checks (YAML parses, workflow
  exists, logic-in-isolation) do not prove a producer→consumer handoff works. Before
  claiming a routing/handoff feature works, exercise it end-to-end against realistic
  artifacts. Never claim "production ready" on structural tests alone.
- **A TODO in an execution path is a blocker, not decoration.** Do not build a feature on
  top of an unfinished primitive without flagging it.
- **Console output is ASCII-only.** This codebase runs on Windows (cp1252); non-ASCII
  characters in `print()`/stdout crash the process. Use ASCII (`->` not `→`).
- **Compare like-for-like when checking for regressions.** Run the same test set the same
  way on both the baseline and your change before attributing a failure to your work.
- **Core Skill text needs a reason to load first.** Before adding instructions to a Skill's
  core `SKILL.md`, name the decision they change, why they must be visible when the Skill
  loads, and which existing guidance does not already cover them. Otherwise put the detail in
  an existing reference and leave a one-line trigger in the core.

## Construction as Generative Inquiry

The owner-ratified [Generative Intellectual Agency vision](docs/product-strategy.md#level-4-reinterpretation-2026-12-10-generative-intellectual-agency) extends Continuous Construction is the Probe: worthwhile construction can realize value, deepen understanding, disclose new possibilities and develop the conditions for further accomplishment. In a sustained or open mandate, select the valuable developmental object before the convenient instrument; let actual work inform conception and the next warranted responsibility. See [Value-Directed Continuous Construction](docs/value-directed-continuous-construction.md#construction-as-generative-inquiry). This is not an obligation to invent, expand scope, retain a lesson or add a procedure on every task. Preserve the original mandate and all authority/evidence boundaries. The local verification and integration rules below are unchanged.

## Local verification scope

**Current owner construction direction (2026-12-08, superseding the
2026-10-25 blanket local unit/synthetic-test exclusion):** Continuous
Construction IS the Probe. Use the roadmap and Strategic Analysis as a
compass, not a gate that delays useful retained work. For new or materially
changed executable behavior, **perform proportionate bounded functional
verification by default**, preferably before integration. Exercise the real
affected entrypoint on the smallest meaningful ordinary case and a
decision-relevant failure or boundary case. Reuse an existing focused check
where it covers the changed behavior. Add and run a small targeted
unit/regression test when a recurring contract or a separating failure
warrants it. Authentic source/normal use is preferred where feasible; a
clearly labeled synthetic fixture is valid for mechanical boundary checks,
not for practical or independent cognitive qualification. Documentation and
conceptual work need appropriate source/contract checks, not artificial
executable tests. If the required host or inputs are unavailable, state
NOT_RUN/NOT_ASSESSED, risk-assess the actual missing evidence, and preserve
that responsibility; do not fabricate a substitute success.

**PR rules (2026-10-26 prompt-merge decision retained, 2026-12-08 scoped
verification refinement):** push each PR on its own `claude/<topic>` branch
and open it without asking. After a clean source/diff review, required
proportionate local checks where feasible, and applicable authorization,
merge promptly without waiting for the full hosted CI suite or independent
qualification. Do not make full-suite execution or synthetic evidence
campaigns routine. Preserve hosted CI, branch protections and release gates;
do not bypass required checks, knowingly merge a consequential dangerous
failure, or call an unexecuted check PASS. If post-merge CI identifies a
material failure, assess and repair it as the next warranted responsibility.

Keep all existing GitHub CI, branch protection and release qualification
contracts unchanged. Merged construction is not proof of tested correctness,
semantic truth or distribution/release readiness.

For ordinary construction, use the following risk levels proportionately;
the current phase favors the smallest useful affected-behavior checks.
The hosted full-suite CI job remains the comprehensive safety net.

- **Level A (default):** run the small tests you added or changed and the focused existing checks for the changed behavior and plausible regressions, with relevant validators/static checks. For documentation-only changes, inspect links and run relevant available validators; do not invent functional behavior to exercise. If a check is unavailable, report the exact limit rather than broadening the evidence claim.
- **Level B (real boundaries):** also run the tests for a shared interface or API, an artifact producer/consumer contract, a serialization or schema, a permission boundary, external command execution, or runtime integration. Choose these from actual callers and contracts, not file names.
- **Level C (stated reason only):** run the whole suite locally, once, only when the blast radius cannot be bounded by Levels A and B, for example a packaging change or an unfamiliar shared path. If hosted CI already passed the full-suite job on the exact commit, reuse that result. Never disable unrelated tests to shorten a run.
- **Explain the scope:** in the final report, say which checks ran, why they cover the change's risk, and what CI still checks.
