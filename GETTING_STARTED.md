# Getting Started with Sensemaking Skills

Sensemaking Skills combines agent-native Skills with an optional local Campaign CLI. The active coding agent supplies semantic judgment; deterministic tooling makes state, evidence, provenance, explicit decisions, and repository identity durable and mechanically checkable **when that durability is useful**.

**Documentation role:** this is the canonical **human how-to-use entry point** for Sensemaking Skills. Start here when you want to install the product, understand the normal usage sequence, or decide whether a task needs repository sensemaking or durable Campaign state. It intentionally points to deeper references rather than duplicating their contracts.

Use the adjacent references by audience:

- **Workflow composition / canonical Campaign golden paths:** `docs/agent-workflow-golden-path-v1.md`.
- **Single entrypoint for coding agents:** `skills/using-sensemaking/SKILL.md` — understands the repository, explores what it could become, composes the specialized Skills, and implements only when separately authorized ([ADR 0034](docs/adr/0034-ontology-first-adaptive-sensemaking.md)).
- **Long-horizon continuation:** `skills/strategic-sensemaking-loop/SKILL.md` — composed by `using-sensemaking` to resume a strategic episode or full-autonomy mission from one prompt; maintainers may invoke it directly.
- **Control architecture crosswalk:** `docs/adaptive-semantic-control-architecture-v0.md` — how existing control scopes, policy layers, authority, execution/evidence, and strategic reassessment compose; optional reference, not a required workflow.
- **Deeper Level-2 responsibility/authority model:** `docs/agent-native-operating-workflow.md`.
- **Maintainer/operator validation and qualification:** `docs/operations-runbook.md`.

```text
GETTING_STARTED.md = human how-to entry point
!= workflow engine
!= semantic routing authority
!= operations/qualification runbook
```

## Begin with direct source use or an installed environment

Start at [START_HERE.md](START_HERE.md) if you want a useful intellectual
or product-development outcome before configuring a local runtime. A
capable agent with access to the intended source files and target evidence
can read the single entrypoint and relevant references directly. Give it
the outcome and authority; choose native discovery or a compatible CLI
only when those capabilities add value.

The extracted current-source sdist includes the same direct-use entry and
the canonical Skill trees. For a development artifact, preserve the full
checkout SHA and supplied checksum; its package version alone is not a
source pin. Use the full repository at that revision to recover material
outside the bundled Skill tree when needed. No native loading, executable
availability or complete offline reference closure is inferred.

## Optional direct intellectual practice

The [Developmental Practice Studio](docs/normal-use/2026-12-11-developmental-practice.html)
is a self-contained, source-linked interactive experience for working on
actual developmental decisions. Download the HTML from the full repository
and open the original file locally; GitHub's source display is not the
executing page. Compare initial and revised judgments, inspect historical
observations and test a hypothetical change. This is an optional practice
experience, not a scored course, another agent entrypoint or an owner gate.
You can delegate an outcome without completing any case. See
[the design and scoped verification](docs/normal-use/2026-12-11-generative-product-reconstitution.md).
The source-first route and ordinary agent-led work remain available.

## Prerequisites

For installed or CLI-assisted use:

- Python 3.11+
- A repository/workspace to work on
- A coding-agent harness if you want native Skill execution

## Install

The public PyPI distribution and the repository development source are separate identities. To install the latest package currently published on PyPI:

```bash
python -m pip install sensemaking-skills
sensemaking-skills --version
```

**To use the Skills, install from source (below).** The latest published
distribution (`0.2.1`, checked 2026-10-28) contains no Skill trees and no
`setup-skills` or `semantic` commands, so the Skill installation step below
cannot run from it. A repository that receives the Skills also needs a CLI from
the same source revision for the Steward's `semantic` commands; a pinned
`uv tool install` from a commit works too (`skills/repository-semantic-steward/SKILL.md`,
"Verify and pin the CLI").

The repository source is `1.0.0rc5.dev0`, developing toward the reduced-scope `1.0.0rc5` candidate target on integrated RC4 `main`. RC4 integrated as `9ab42ee1248358bc9bf04d9f68fb49bbf1b2d776` with the exact frozen candidate tree; no RC4 qualification transfers to these changed development bytes. Install from source:

```bash
git clone https://github.com/ThorStarlord/sensemaking-skills.git
cd sensemaking-skills
python -m venv .venv
# activate the environment
python -m pip install -e .
```

## Install Skills for a harness

Sensemaking Skills does not auto-detect the active harness. Choose the target and scope explicitly.

```bash
# user scope
sensemaking-skills setup-skills --target generic --scope user
sensemaking-skills setup-skills --target claude --scope user
sensemaking-skills setup-skills --target codex --scope user
sensemaking-skills setup-skills --target opencode --scope user

# project scope
sensemaking-skills setup-skills --target claude --scope project --project-root /path/to/repo
```

Use `--dry-run` to preview. Divergent installed Skill trees are preserved unless `--force` is explicit. After upgrading the package, `--update` replaces only the copies that are unchanged since `setup-skills` recorded installing them (from a Git checkout, also unrecorded copies identical to a committed version). Each replacement is staged and verified before the existing Skill is moved; ordinary publication errors attempt to restore the prior directory. See the [recoverable installation guidance](INSTALLATION.md#updating-installed-skills) for failure and recovery boundaries.

With no `--profile` flag, every packaged Skill is installed (70), as before. To install a smaller, dependency-closed set:

```bash
# the public entrypoint and the Skills its repository-understanding path needs (31)
sensemaking-skills setup-skills --target claude --scope user --profile entrypoint

# the same profile plus the Product Management domain pack (58)
sensemaking-skills setup-skills --target claude --scope user --profile entrypoint --include product-management
```

Setup reports which active workflows have their required Skills installed in that location. That is installation availability. It is not workflow liveness and does not authorize execution. A workflow whose required Skills are missing is listed as not available.

For native harness discovery, installing the Skills is the entrypoint setup.
Direct source use does not require that installation. Repository configuration
through `setup-sensemaking-skills` is optional and never a prerequisite for
`using-sensemaking`.

## Prepare a first-use handoff

After `setup-skills`, prepare a verified handoff from the CLI to the installed entrypoint:

```bash
sensemaking-skills handoff --repo /path/to/target \
  --output artifacts/sensemaking-handoff \
  --harness generic \
  --question "What should a new agent understand first?"
```

The command verifies the installed `using-sensemaking` Skill, inventories the target repository's paths, manifests and entry documents, and writes `handoff.json` and `handoff.md`. It does **not** analyze the repository. Open the target in your coding-agent harness, make the Skill discoverable (or point the agent at the printed `SKILL.md` path), and give the agent the prompt near the top of `handoff.md`, together with relevant handoff evidence. The prompt begins with your question; the detailed target, Skill and continuity observations remain below it and in `handoff.json`. Entry documents are navigation hints, not a mandatory reading list.

When renewing an existing handoff, the command stages both representations
before publishing them and attempts to restore the previous output if final
publication fails. The Markdown header includes the SHA-256 of the exact
on-disk `handoff.json`; compare it with `Get-FileHash handoff.json -Algorithm
SHA256` (PowerShell) or `sha256sum handoff.json` before combining the files.
The digest is for the original file, not reformatted JSON or `--json` stdout.
A mismatch means do not combine the pair; recover the intended generation or
regenerate in a fresh authorized output directory. Older handoffs without the
digest are historical material, not a digest-checked pair. Even a match does
not establish Markdown integrity, source authenticity, currentness, relevance
or authority; verify the commissioned question and target separately. If
recovery or cleanup fails, the command identifies the retained staging
directory for inspection. Keep its contents private and out of tracked
artifacts unless authorized. Use a dedicated local output directory; this
is not a concurrent-writer lock, power-loss transaction or ACL-preservation
contract. See the [actual renewal exercise](docs/normal-use/2026-12-11-trustworthy-developmental-continuity.md).

If multiple installed copies exist, pass `--harness`, `--scope` or `--skill-path`. A stale or unrecorded copy is reported rather than silently trusted. A selected Skill tree with linked, special or unreadable entries cannot establish regular-tree currency; handoff refuses it and asks for inspection or another explicit source. `analyze` remains a compatibility alias with the same options.

If a coding agent can explicitly read Skill source but a harness installation
is unavailable, divergent, or inappropriate to change, select the executing
CLI's own bundled/source-checkout entry tree:

```bash
sensemaking-skills handoff --repo /path/to/target \
  --package-skill --output /path/to/handoff \
  --question "Which next responsibility advances the product purpose?"
```

This explicit alternative does not discover, create, update or replace a
harness installation. It uses the existing package Skill-source resolver;
a source checkout uses its available `skills/` tree, a wheel uses its
bundled `skill_trees/` tree. It is mutually exclusive with `--skill-path`,
`--harness` and an installed user/project scope. The handoff labels the
source and its entry-tree digest, leaves install records absent and loaded
identity unobserved, and tells the recipient to read the named source and
available sibling Skill references explicitly. Native host discovery/loading
is not established. With `--expected-source-ref`, a local committed tree
comparison may establish an entry-tree match; without independent commit
evidence, matching the executing package's own bytes is not proof of the
requested ref. If the host cannot access the named source or the CLI is
unavailable, use the intended explicit Skill source where accessible and
report the remaining limitation. Existing default installed discovery and
explicit `--skill-path` behavior are unchanged.

### Re-enter sustained development

Use the same handoff for a returning agent. It inventories bounded working-tree paths for reviewed knowledge, receipts and strategy. Select relevant prior sessions yourself rather than automatically following the latest receipt. Where you explicitly nominate receipts, claims or original documents, start with the material relevant to the current question and check its currentness and adequacy before repeating broad repository orientation:

```bash
sensemaking-skills handoff --repo /path/to/target \
  --output /path/to/handoff \
  --harness generic \
  --expected-source-ref FULL_FRAMEWORK_COMMIT \
  --resume-from .sensemaking/receipts/SESSION.session.yaml \
  --question "Which next responsibility best advances the product purpose?"
```

Replace the placeholders with actual values. Repeat `--resume-from` up to five times or omit it to inventory without reading receipts. The output separately reports the requested Skill ref, digest-linked install record, package-tree comparison, executable code provenance and unobserved loaded identity. When the requested commit exists in an available framework source checkout, the selected tree is compared directly with its committed Skill tree using the existing setup-skills tree comparator; line-ending-only differences are disclosed separately. The comparison covers only the entry Skill tree, not sibling Skills, the CLI source revision or host-loaded bytes. Otherwise a matching record is metadata, not proof of host loading. A copy matching package bytes but lacking a matching source-commit record or committed-tree comparison is not a verified requested ref; resolve through the intended source or an authorized isolated install. No automatic updates.

For a receipt or strategic-history Markdown inventory exceeding forty paths, handoff shows the first and last twenty in filename order, with the middle omission count for each inventory. This keeps later-named records discoverable without increasing either path budget. Filename order does not establish creation or update time, relevance, strategic precedence or authority. Read governing sources and enumerate the relevant directory directly if the needed path is omitted. History paths are hints only, not selected analyses; only explicitly selected receipts are read and validated.

Returning handoff inventories also separate direct JSON paths under `.sensemaking/proposals/` and `artifacts/history/` from knowledge-directory paths, with per-directory counts and omissions. These are working-tree path hints, not validated proposals or a list of pending work; historical JSON may contain prior synthesis inputs, already integrated drafts or other evidence. Inspect only relevant records and check current reviewed knowledge. An actual detached pack can be checked with the existing explicit logical-destination preflight before authorized review; no automatic promotion occurs.

Explicitly selected receipts use the existing bundled validator against the target working tree. Valid bounded historical projections, invalid results and unavailable validation are distinguished. Read the original receipt for full evidence, authority, blockers and omitted fields. A prior receipt is never authority, strategic selection or proof of currentness. Keep outputs local when they contain private domain context. Read original sources and the [integrated lifecycle](skills/using-sensemaking/references/long-horizon-strategic-development-v1.md).

If the next decision depends on the original wording of a prior design, diagnosis or rationale, optionally carry it with `--resume-source FULL_COMMIT:docs/path.md` (repeat up to five). Use an exact local commit and literal Markdown path, not a branch name or a summary. This transports explicitly selected original text and identity under a 128 KiB aggregate cap, including when its revision differs from current HEAD. It does not select relevant documents, validate their claims, establish applicability or authorize action. Compare the decisive conditions with current source; if the receiver has ordinary source access, directly reading the original may be simpler. Keep outputs local unless authorized to share their selected contents. See the [handoff CLI contract](docs/cli-reference.md#handoff).

**Develop a previous product design under a new question.** A returning agent need not inherit the previous assignment. When the task is to originate a different worthwhile product conception, provide the present question and the earlier decision-bearing argument, with original evidence and governing commitments separately reachable. Ask the receiver to reconstruct and transform the argument rather than reproduce a report or automatically extend a candidate. A strong direct source-reading route may suffice; structured prospective operations are useful where they materially change the decision. For a concrete example, see [living product design](docs/normal-use/2026-12-10-generative-developmental-intelligence.md), which uses an original provisional condition-origin design and a later value episode to develop a different receiving experience. Its Markdown argument can be explicitly selected with the existing `--resume-source` option using its full containing commit. Its underlying JSON draft and episode must be separately reachable if decisive; that option captures Markdown, not arbitrary JSON. This does not admit the proposal, establish independent uptake or prescribe a new workflow.

If a deferred intervention contains an independently useful contribution, the existing extraction operation can now [recover that exact contribution on another committed BASE](docs/semantic-architecture/persistent-knowledge-cli.md#recover-a-contribution-on-another-committed-base) with an explicit `--onto` SHA, unchanged selected preimages and independent rehearsal. This supports development of a previously unselected possibility without transferring its former standing. Changed selected source requires an authored adaptation; a successful rehearsal is not a semantic compatibility finding.


For a consequential returning engagement, add `--compare-resume` to the same explicitly selected receipt command. It compares the receipt's declared end commit with sampled HEAD, qualifies ancestry, and reports committed entry identities for bounded cited paths. Add `--resume-claim .sensemaking/knowledge/PACK.json#CLAIM_ID` to carry both versions of a nominated record at that literal address and its source evidence. Inspect changed source, unassessed references and omitted paths before re-warranting prior conclusions; the comparison neither establishes current applicability nor validates historical execution. It works without a prepared knowledge index and does not choose a receipt or expand authority. Literal committed pack and receipt blobs are verified without Git replacement objects; redirected Git paths refuse the returning handoff. If replacement or graft configuration is detected, optional indexed enrichment remains unassessed while the literal comparison remains available.

When the next decision depends on how several nominated records' direct relationships evolved, also add `--compare-resume-knowledge`. This is a separate opt-in to the existing committed index build/reuse and claim-set evolution, not a prerequisite for the literal source comparison. Read linked-record changes as candidates for source inspection and independent judgment.

When a consequential method uses a sibling Skill reference, nominate that Skill explicitly with `--companion-skill strategic-repository-analysis` (repeat for up to five distinct siblings). The handoff inspects only those trees in the selected entrypoint root, reports missing or unassessable trees, and keeps package currency, matching install-record metadata and an available exact committed-tree comparison separate. It does not install or select the method, inspect unrelated roots, establish dependency closure, or prove native loading. For an installed wheel without local Git history, an exact-ref build record and a matching complete packaged Skill tree can supply a nominated sibling's member tree ID from the same traversal. The selected sibling is compared with that member; entrypoint equality alone cannot establish it. A differing package tree or build ref does not supply sibling provenance.

When the receiving agent cannot read the producer's local Skill paths, use the optional portable source capture with explicit package selection:

```bash
sensemaking-skills handoff --repo /path/to/target --package-skill \
  --companion-skill architecture-synthesis \
  --include-skill-source using-sensemaking/SKILL.md \
  --include-skill-source architecture-synthesis/SKILL.md \
  --output /path/to/handoff
```

Give the receiving agent the resulting Markdown or JSON together with an explicit receiving repository/source locator and access to the actual target sources. The producer's target, Skill, companion and output paths remain evidence of generation, not receiving locators or write destinations. Check the sampled HEAD when available; a matching commit alone does not establish identity, overlay or authority. For continuation, supply the delivered JSON (or recover the material structured evidence separately). Repeat `--include-skill-source` for explicitly selected `SKILL.md` or `references/*.md` files, including the entrypoint; a sibling must be nominated as an available companion. At most eight distinct files and 128 KiB of UTF-8 text. The JSON carries exact text, SHA-256, byte counts, selected-tree identity and the existing requested-source comparison. This is an explicit delivery of source, not a harness installation, automatic Skill selection, native loading, or complete dependency closure. Obtain other necessary references separately. Review the handoff for private content before transferring it. Without this option the ordinary handoff is unchanged.

For a capability-centered returning engagement, select an exact capability with `--resume-claim PACK#cap:ID` and add `--resume-capability-opportunity-focus cap:ID` to the indexed comparison. The handoff describes how the documented possible futures around that capability evolved (origin-only, prerequisite-only, both, or outside scope), with entry/exit and retained authored-field changes. Read the exact per-pair evidence and omissions in `handoff.json`; neither a new connection nor an unchanged role establishes value, necessity, applicability or authority. Goal and capability focuses may be composed when both are explicitly nominated.

For direct validation without a handoff, use `sensemaking-skills validate --artifact <receipt-path> --target-repo <target-root> --json`. Wheels already bundle the canonical validator.

If the console command is missing but an exact trusted framework checkout and
compatible Python/dependencies are already available, use
[`python -m sensemaking_skills.cli` with the explicit source import path](skills/repository-semantic-steward/SKILL.md#use-an-available-pinned-source-checkout-without-installing-sensemaking).
The same handoff, receipt validator and semantic commands are available from
the source when their actual prerequisites hold; check imported code
provenance first. This avoids a Sensemaking package installation, not the
need for a compatible runtime. Use `--package-skill` for explicit entry-source
selection if no harness installation should be touched.

If no command can run, explicitly load the intended Skill source where
accessible, inspect relevant original Git-authored knowledge, receipts and
cited evidence directly, and use the existing source-checkout validator only
if it can actually execute. See
[bounded source-only RECALL](skills/repository-semantic-steward/references/recall.md#when-no-semantic-command-can-run).
Report NOT_RUN for unavailable verification; do not claim equivalent indexing,
validated receipts, native loading or retained knowledge merely from source
reading.

## Optional decision transparency

For a detailed audit, ask: "Use `using-sensemaking` on this repository with
maximum decision transparency; explain consequential Skill selections and
skips before acting, and distinguish the observed host events from your
rationale." The agent will explain its choices and reassess specialist results,
then produce a decision audit with the available evidence and its limitations.
This is opt-in; ordinary use remains concise and adaptive. Neither an audit nor
a Skill invocation grants authority to modify or publish repository content.
See `skills/using-sensemaking/references/decision-observability-v1.md` for the
contract and `examples/decision-observability-example.md` for an illustrative
report. Host telemetry varies and self-reported explanations are not proof of
hidden reasoning or causation.

## Integrated capability experiences

Ask for the outcome, not the method inventory. For example: “Use Sensemaking to discover three materially different ways our product could create value; develop concrete alternatives and stop before selecting one,” or “Develop the most valuable remaining in-scope capability, then reconcile and continue until the defined outcome is satisfied.” The controller selects and adapts methods, with the strategic loop supporting continuity. For a practical profile and its stopping boundary see [Integrated Capability Experiences](skills/using-sensemaking/references/integrated-capability-experiences-v1.md). For domain-specific judgment use [Context Guidance](skills/using-sensemaking/references/context-guidance-v1.md). No new install option is needed; these are references in the entrypoint Skill.

For an existing installation, follow [recoverable installation guidance](INSTALLATION.md#updating-installed-skills) and explicitly choose its intended source and destination. Compare intended source, installed tree, executable and actually loaded content separately; restart/reload through the host where necessary. A newer repository version does not replace or prove what an existing session loaded. Where a host cannot install, explicitly provide the intended committed Skill source and relevant sibling/reference files using the existing handoff source-delivery option below. Do not silently overwrite divergent local copies.

## Long-Horizon Adaptive Strategic Development

For sustained product development, use the single public `using-sensemaking` entrypoint. A practical prompt is:

> Use using-sensemaking to develop this repository toward its governing product purpose across successive responsibilities. Recover and maintain adequate source-grounded semantic knowledge, explore valuable future directions when open, select and execute the next worthwhile authorized responsibility, adapt your intellectual methods, and reconcile consequential experience. I authorize reviewed knowledge edits within this repository under its existing governance. Continue within the explicitly delegated implementation and integration authority; stop at a genuine boundary.

State code-write, commit, push and merge permission separately when intended. The example does not itself grant authority, and a read-only repository request stays read-only. For a terminal outcome specify what makes it complete.

The [integrated lifecycle](skills/using-sensemaking/references/long-horizon-strategic-development-v1.md) explains exactly which existing knowledge, strategic and receipt artifacts are created, consumed and revised, plus fallback when a CLI is unavailable. First sustained engagement establishes/reuses adequate semantic knowledge; subsequent engagements recover relevant knowledge before consequential decisions, re-warrant direction and reconcile material changes. Keep the work lightweight on narrow tasks, but do not repeatedly omit stewardship across sustained development. Do not require a new strategic analysis, new ontology record or learning artifact per task. Actual agent-method improvement and product outcomes are separate evidence claims.

### Realize an evolving product rather than complete its backlog

When a product has useful capacities but no coherent realization trajectory,
ask the controller to synthesize a bounded target and then pursue it within
granted authority. Example:

> Use using-sensemaking to develop this product toward its first coherent
> realization. Recover governing purpose and strategy, compare credible
> completion conceptions, define essential beneficiary accomplishments and
> their evidence, reconstruct the current product, synthesize developmental
> transitions and a roadmap, then (within separately granted implementation
> and integration permissions) execute and reconcile the highest-value
> remaining work. Preserve possibilities beyond the bounded target and
> distinguish construction, practical use and stronger qualification. Do not
> stop merely because the roadmap or one package is complete.

See [Coherent Product Realization](skills/using-sensemaking/references/coherent-product-realization-v1.md)
and the framework's [actual realization roadmap](docs/sensemaking-product-realization-roadmap.md).
No extra installation profile or workflow is required. Use the actual
intended source and confirm availability as described above. For a
roadmap-only request, stop after the requested intellectual result.

For an agent that cannot read the producer's Skill paths, the existing
portable source handoff can deliver the initial realization/continuation
repertoire explicitly. Run from a CLI whose source is the intended
framework checkout; substitute the actual commit and target/output paths:

```bash
sensemaking-skills handoff --repo /path/to/target --package-skill \
  --expected-source-ref FULL_FRAMEWORK_COMMIT \
  --companion-skill strategic-repository-analysis \
  --companion-skill strategic-sensemaking-loop \
  --include-skill-source using-sensemaking/SKILL.md \
  --include-skill-source using-sensemaking/references/coherent-product-realization-v1.md \
  --include-skill-source using-sensemaking/references/developmental-trajectory-reasoning-v1.md \
  --include-skill-source using-sensemaking/references/long-horizon-strategic-development-v1.md \
  --include-skill-source strategic-repository-analysis/references/goal-fitness-and-completion-v1.md \
  --include-skill-source strategic-sensemaking-loop/SKILL.md \
  --include-skill-source strategic-sensemaking-loop/references/autonomous-terminal-mission-v1.md \
  --question "Which remaining product-state difference should we realize next?" \
  --output /path/to/handoff
```

The seven nominations are a bounded receiving set, not dependency closure
or a claim that every method is needed. Supply the actual target's governing
sources, intended target/roadmap if already developed, and relevant selected
prior receipt where applicable. Inspect the handoff's source comparison and
limitations before use; acquire other warranted references separately. No
host installation, native load or useful result follows merely from delivery.

### Develop the product's intended experience, not another task list

Under an open developmental mandate, a useful agent can originate and
compare concrete product futures, select and realize a worthwhile direction,
and help the owner develop the intended experience without requiring the
owner to assign the next task or approve ordinary decisions.

For one actual source-grounded example, open the optional local
[Product futures HTML workpiece](docs/normal-use/2026-12-10-generative-developmental-partnership.html) in a browser.
Explore the three authored alternatives, leave intent unchanged or articulate
a value or concern, then explicitly copy/save the draft for the active agent.
Inspection is not preference, a preference is not adopted authority, and no
agent is invoked by the page. No installation or workflow is required;
direct conversation remains the primary path. See the
[design and verification](docs/normal-use/2026-12-10-generative-developmental-partnership.md).
The example is specific to Sensemaking at its recorded source basis; it is
not a generic automatic planner or a claim of realized autonomous generativity.

### Choose a development approach that fits the project

You need not choose a methodology in advance. When the way to develop the
product itself could materially affect the outcome, ask for an adaptive
strategy (not a fixed workflow):

> Use using-sensemaking on this repository. Help me realize the intended
> product outcome under its actual constraints. Compare meaningfully different
> development approaches, choose and compose them where useful, preserve the
> necessary contracts and authority boundaries, and identify the next useful
> result and its acceptance evidence. If authorized to implement, continue
> through real construction and adapt the approach when evidence changes it.
> Explain important choices in ordinary language; do not ask me to select an
> SDLC or methodology label unnecessarily.

See [Adaptive Developmental Strategy Reasoning](skills/using-sensemaking/references/adaptive-development-strategy-v1.md)
and [worked cases](skills/using-sensemaking/references/development-strategy-worked-cases-v1.md).
Skip the comparison for clear bounded work. Project conditions shape the
engineering approach; user expertise shapes explanation and scaffolding.

For a receiving agent without access to the framework's local Skill paths,
use the existing package-source handoff from the intended framework checkout:

```bash
sensemaking-skills handoff --repo /path/to/target --package-skill \
  --expected-source-ref FULL_FRAMEWORK_COMMIT \
  --include-skill-source using-sensemaking/SKILL.md \
  --include-skill-source using-sensemaking/references/adaptive-development-strategy-v1.md \
  --include-skill-source using-sensemaking/references/development-strategy-worked-cases-v1.md \
  --include-skill-source using-sensemaking/references/adaptive-guidance-v0.md \
  --include-skill-source using-sensemaking/references/context-software-products-v1.md \
  --question "Receiving target: REPOSITORY_LOCATOR at TARGET_COMMIT. What development approach and next useful outcome fit the actual project? Recheck source and authority." \
  --output /path/to/handoff
```

This is a selected initial repertoire, not automatic method selection or
complete dependency closure. Substitute actual paths and full source commit;
check the source comparison, selected bytes and limitations in the delivered
handoff. Supply the receiving repository locator and full target commit in the
question or separately, together with the actual receiving authority; this
text does not authorize execution. Read additional
warranted references and original target evidence separately. Direct reading
of the pinned framework source is also valid. No installation, native load,
execution authority or practical benefit follows merely from the command.

## Choose how much Sensemaking you need

You do not need to create a Campaign for every task. The coding agent should use the lightest process that preserves the required engineering invariants.

**Give the Skill a repository, not a feature request.** Once
`using-sensemaking` is invoked, "Use `using-sensemaking` on this repository"
is sufficient to discover **what the repository is, what it could become, and
which direction is warranted**. On a first visit the agent establishes a
source-grounded model of the product's domain and architecture (reusing one
that already exists), explores possible futures broadly enough to challenge the
first visible candidate, and then selects or recommends a direction, with its
evidence, alternatives and remaining uncertainty. A semantic foundation with a
coverage report, a possibility landscape, an architecture synthesis, a
strategic disposition, a concrete next responsibility and a justified
no-change are all complete outcomes; none requires a code change. A list of
files read, a review of just the Skill itself or "return to the roadmap" is not
that output, and the agent does not invent work.

This repository-only entry authorizes understanding and reasoning, **not
automatically code changes, push or merge**. Explicit requests for bounded implementation or
an ongoing delegated construction mission take precedence and retain the
target repository's authority and verification boundaries.

For example, "Use `using-sensemaking` to diagnose the `sensemaking-skills`
repository" names a **method** and a **repository-wide target**. "Diagnose
`skills/using-sensemaking/` itself" explicitly scopes the target to that
component. The agent should preserve that distinction and correct the scope
if the user identifies a misinterpretation; neither prompt selects a feature.

### Request an intellectual method directly

For substantial intellectual inquiry, explicitly invoke the specialized
[`divergent-exploration`](skills/divergent-exploration/SKILL.md),
[`depth-exploration`](skills/depth-exploration/SKILL.md),
[`convergent-evaluation`](skills/convergent-evaluation/SKILL.md),
[`architecture-synthesis`](skills/architecture-synthesis/SKILL.md),
[`situational-diagnosis`](skills/situational-diagnosis/SKILL.md),
[`priority-framing`](skills/priority-framing/SKILL.md),
[`generative-understanding`](skills/generative-understanding/SKILL.md),
[`adversarial-review`](skills/adversarial-review/SKILL.md),
[`failure-mode-review`](skills/failure-mode-review/SKILL.md),
[`implementation-planning`](skills/implementation-planning/SKILL.md),
[`reflective-learning`](skills/reflective-learning/SKILL.md), or
[`possibility-consolidation`](skills/possibility-consolidation/SKILL.md) Skill,
or request the relevant method through `using-sensemaking`.
These twelve experimental Skills develop substantive intellectual results
through selectively loaded instruments and worked applications: possibilities,
consequences, judgment, architecture, diagnosis, values, understanding,
challenge, corrective inquiry, construction planning, learning and consolidation. All twelve
are available in both installation profiles. They are not additional repository
controllers, automatic routes, mandatory stages, or native support claims.

Use the same public `using-sensemaking` entrypoint when you want a particular
intellectual activity rather than a complete repository-development mission.
Name the **method, target/question, purpose and desired boundary** in ordinary
language. The request can be short; provide the prior report or candidate
identity when the method consumes one. The agent reads the relevant procedure
from the [Intellectual Method Portfolio](skills/using-sensemaking/references/intellectual-method-portfolio-v1.md)
and applies its own activation and scope rules. No new Skill name, slash
command, installation profile, router or fixed sequence is required.

| Request after invoking `using-sensemaking` | Question / expected result |
| --- | --- |
| Priority Framing for this goal | What matters and why? A value/priority frame, not a rank. |
| Situational Diagnosis of this target | What is happening and why? Source-grounded explanatory understanding, including the limits of observations. |
| Divergent Exploration of these possible futures; do not rank | What else could be possible? Questions, frames, fragments and distinct possibilities. |
| Coverage Assessment of the retained landscape | Which dimensions remain, and would another lens help? Purpose-relative sufficiency and diminishing returns. |
| Possibility Consolidation of these expressions | Which are distinct, overlapping or complementary, and what combinations become possible? Integrated landscape with original provenance. |
| Comparative Evaluation for exploration priority | Which question **and investigation approach** merit further attention? Conditional comparison and optional inquiry portfolio. |
| Comparative Evaluation for strategic attractiveness | Which sufficiently investigated future is more compelling, and why? Comparative judgment, not adoption. |
| Convergent Evaluation of these directions | What should we do, and what could make a better choice? Comparative judgment, generated alternative, scoped selection, recommendation or justified nonselection. |
| Depth Exploration of candidate C1 | If this possibility holds, what follows, including after success becomes ordinary? Conditional consequences and latent possibilities. |
| Convergent Reassessment of the prior comparison | Do the new consequences change our judgment? Revised or reaffirmed preference with historical provenance. |
| Generative Understanding of this phenomenon | What deeper relationship makes it intelligible? Productive concept, explanation or new question. |
| Adversarial Review of this proposal | What could invalidate or strengthen it? Grounded objections, responses and possible refinements. |
| Failure Mode Review of this outcome | What produces the undesirable result and how could we correct it? Causal contrast, corrective response and its limits. |
| Architecture Synthesis of these supported conclusions | How can the parts make a coherent whole that enables meaningful activity? Concrete integrated design, not approval or automatic PRD. |
| Implementation Planning for the authorized outcome | What changes realize it? Work plan, dependencies and verification. |
| Compare implementation priorities for authorized changes | Which concrete responsibility should proceed first? A warranted ordering under current authority. |
| Implement this authorized change | Make the selected outcome real with normal target tools and verification. |
| Strategic Evolution Analysis of this repository | Where should it evolve and why? Bounded reasoning or the full strategic contract when warranted. |
| Reflective Learning / Reassessment of this returned work | What did experience change, and what can we now understand or do? Conditional lessons, transfer or justified no-change. |
| Capability and Skill Design for this Skill System or intended competency | What is the intended intellectual power, what constitutes it, and what resource or construction realizes it? Read [Capability and Skill Design](skills/using-sensemaking/references/capability-and-skill-design-v1.md); it is not a new slash command. |

For reasoning about this repository's Skill System, the [unified Skill System ontology v2](docs/semantic-architecture/skill-system-ontology-v2.md) deepens shared meanings of resources, powers and development; the [v1 inventory](docs/semantic-architecture/skill-system-inventory-v1.md) and [v2 operative reconstruction](docs/semantic-architecture/skill-system-reconstruction-v2.md) cover all 64 baseline Skills. Classification describes intended functions, not demonstrated effectiveness, host availability or automatic selection. You can request "Deepen the Skill System ontology; explain the constitution and development of intellectual powers; do not select a new flagship competency." This is a named intellectual inquiry through the existing controller, not a new Skill or mandatory build.

A Ranked Opportunity Portfolio is an optional result of an explicitly scoped
comparison, not a method or a construction queue. Exploration priority,
strategic attractiveness and implementation priority are **different purposes**;
one ranking does not authorize or determine another.

For example, a user who wants possibility-only work can say:

> Use `using-sensemaking` to perform broad Divergent Exploration of this
> repository's possible author experiences. Preserve distinct questions and
> ends, ground them in current source, and stop at a possibility landscape.
> Do not rank, select or implement.

Later, the user can independently request coverage, consolidation, comparison
or depth against that landscape. The agent may use necessary supporting
reasoning without silently taking on the next responsibility. If the user
instead delegates autonomous development, the agent chooses and composes
the appropriate methods and may proceed through separately warranted and
authorized work. A settled local edit does not need the repertoire loaded.

For the full range of intellectual procedures, use the portable Method
Portfolio or the existing `sensemaking-skills journey guide --intent
intellectual-development` pointer. These are guides, not automatic method
selection or proof of native loading. If a consequential sibling Skill source
is missing or unassessable, disclose it and use an available source or the
bounded ordinary-agent fallback; do not claim the missing guidance was applied.
See [an actual retained Auteur inquiry assessment](docs/normal-use/2026-12-01-intellectual-method-accessibility-auteur-assessment.md)
for how different methods change a later question without changing product
authority.

### Request focused product-design judgment

The existing `using-sensemaking` entrypoint supports a named intellectual
activity even when you are not asking for a whole-product roadmap. For
example:

> Use `using-sensemaking` to assess whether our intended first-use design
> is adequate for a returning agent. Compare direct source use with a
> compulsory handoff, preserve the actual owner intent and source
> constraints, and stop at the design judgment. Do not implement.

The result should be the intended design and its discriminating rationale
(or a justified retain judgment), not merely an architecture proposal or
a feature list. For a construction request, ask for the intended experience
and meaningful alternatives; for alignment review, ask how the actual
architecture realizes it. These can be done directly, in one useful
workpiece, using the [existing portable design guidance](skills/using-sensemaking/references/coherent-product-realization-v1.md#develop-design-that-can-govern-architecture)
and [focused activities in the Method Portfolio](skills/using-sensemaking/references/intellectual-method-portfolio-v1.md#focused-product-design-activities).
The existing `journey guide --intent intellectual-development` points to
the portfolio; it does not route or execute a method.

The five experimental product specialists and the Forward Stage 5
Development Strategy Review are shipped in `skills/` and are installed by
`setup-skills` alongside the other Skills:
[Owner Intent Reconstruction](skills/owner-intent-reconstruction/SKILL.md),
[Domain Understanding Development](skills/domain-understanding-development/SKILL.md),
[Product Design Construction](skills/product-design-construction/SKILL.md),
[Product Design Adequacy Assessment](skills/product-design-adequacy-assessment/SKILL.md),
[Product–Architecture Alignment Review](skills/product-architecture-alignment-review/SKILL.md)
and [Development Strategy Review](skills/development-strategy-review/SKILL.md).
They remain experimental and are not automatically routed or invoked. Ordinary
use does not depend on them. If a specialist is unavailable, state which
existing source or direct method was used; do not claim native loading or
comparative benefit. Neither a named request nor a design recommendation
grants implementation authority.

### Ground an unfamiliar target repository for autonomous work

Start with the target's product intent and current code, not a procedural
checklist. If `.sensemaking/intent.md` and `invariants.md` already exist,
read those plus the task-relevant context or decisions, then check consequential
claims at their sources. If no pack exists, reuse `CONTEXT.md`, `AGENTS.md`,
`CLAUDE.md`, tests, and product documentation; a pack is **optional** and
must not block useful authorized work. The small
[`templates/grounding-pack/`](templates/grounding-pack/README.md) format is
for non-derivable intent, domain distinctions, traps, and decisions that
another session would otherwise lose. Never duplicate the repository's class
or module inventory.

When implementation of a product goal is delegated, the agent should identify the highest-value
remaining difference between intended user experience and current behavior;
select, implement, and verify a bounded improvement; update only affected
durable knowledge; and continue without repeated owner routing until the
goal or a genuine authority/external boundary is reached. The owner can
delegate product and architectural choices within an agreed goal; delegation
does not itself authorize protected external actions.

### Use existing repository knowledge during active coding

When a consequential architecture choice depends on a previous design
decision, look for reviewed `.sensemaking/knowledge/*.json` records in the
target repository. The
[Repository Semantic Steward](skills/repository-semantic-steward/SKILL.md)
provides source-checked RECALL and RECONCILE guidance, including historical
alternatives and conservative change auditing. For an exact committed index
already present outside the target checkout, retrieve relevant context with:

```bash
sensemaking-skills semantic knowledge-query --db /outside/knowledge.sqlite \
  --repository owner/repository --target-ref "$INDEXED_SHA" \
  --operation context-for --subject src/relevant_module.py --repo . --json
```

`owner/repository`, the source path and `$INDEXED_SHA` are caller-provided
examples, not repository-specific facts. If no suitable index exists, read the
Git-authored knowledge and cited current source directly; normal engineering
work must not wait for an index bootstrap. The query only describes its
indexed revision, and `workspace_context` discloses unindexed edits. Review
`context.alternatives` and any `NOT_ASSESSED` / `TRUNCATED` gaps rather than
assuming historical information is complete. See the
[persistent knowledge CLI contract](docs/semantic-architecture/persistent-knowledge-cli.md).
This discovery guidance does not install Skills or enable other harnesses
automatically.

#### Keep workspace commands usable across a sustained session

The source-installed workspace commands normally use the per-user derived
index cache. If the default location is unsuitable (for example, the OS
refuses the atomic rename required by an explicit refresh), select a
**private, writable directory outside every target checkout** on a
filesystem that supports the required rename. You can choose it once for
the current shell and its child processes rather than repeat
`--index-dir` on every command.

PowerShell (replace the example with your own absolute private cache path):

```powershell
$env:SENSEMAKING_INDEX_DIR = 'D:\private-cache\sensemaking'
sensemaking-skills semantic workspace-query --operation search --query-text "product purpose" --refresh --json
sensemaking-skills semantic workspace-query --operation product-outline --json
# Restore the ordinary per-user default when finished:
Remove-Item Env:SENSEMAKING_INDEX_DIR
```

Bash or a compatible shell:

```bash
export SENSEMAKING_INDEX_DIR="$HOME/private-cache/sensemaking"
sensemaking-skills semantic workspace-query --operation search --query-text "product purpose" --refresh --json
sensemaking-skills semantic workspace-query --operation product-outline --json
unset SENSEMAKING_INDEX_DIR
```

The same setting is used by `semantic workspace-changes`,
`semantic workspace-review-context`, `semantic verification-plan`,
`semantic method context` and the optional method precedents requested
by `workspace-query`. A returning agent can consult relevant lessons
directly without leaving the chosen operating environment:

```bash
sensemaking-skills semantic method context --question "Which prior lesson applies to this decision?" --json
```

Set the environment value first as shown above (or pass an explicit
`--index-dir`).
An explicit `--index-dir` overrides it for that command. With neither
setting, the ordinary platform-specific default is unchanged. Set the
variable in the shell or process that actually launches the coding agent;
an already running agent or another host does not acquire it automatically.
Inspect the returned index path and source revision before relying on
results. This setting does not move existing caches, repair the underlying
filesystem, change the trusted source or bypass security and publication
checks. Use direct source reading if no safe index route is available.

### Regulate reasoning with AMS

**Adaptive Metareasoning System (AMS)** names the existing using-sensemaking
agent's intended cognitive-regulation capability. It is useful when the hard
part is deciding *which question, method or next intellectual move* is
appropriate, not merely retrieving another fact. It does not require a new
installation, CLI mode, Skill package, periodic reflection or log.

For a consequential task, you can ask:

> Use using-sensemaking with Adaptive Metareasoning System (AMS) on this
> repository. Recover my actual purpose and the current decision; assess
> whether the question and method still fit that purpose; choose the
> smallest warranted ACT, INQUIRE, CHALLENGE, EXPLORE, VERIFY, ESCALATE
> or STOP move. If the existing question is valid but reveals another
> consequential question, preserve the original answer and assess the new
> question separately. Do the authorized useful work without mandatory
> reflection or inventing a new product goal.

For a clearly scoped change, simply ask for the change: AMS should remain
implicit and let the coding agent act. For an apparent mismatch, distinguish
source or host problems from an inadequate method or problem frame before
proposing a fix. The optional [decision transparency](#optional-decision-transparency)
feature is available when you specifically need an observable decision audit;
self-reported rationale cannot reveal private reasoning or prove benefit.

[AMS capability contract](docs/adr/0036-adaptive-metareasoning-system.md) |
[Canonical metareasoning policy](skills/using-sensemaking/references/metareasoning-policy-v0.md) |
[AMS development program](docs/superpowers/plans/2026-11-12-adaptive-metareasoning-system.md)

**Evidence limit:** This first-use path establishes how to request existing
agent guidance. It does not demonstrate independent method-selection
reliability or improved engineering outcomes.

### Learn from prior engineering episodes (SCL)

[Sensemaking Continuous Learning](docs/adr/0035-sensemaking-continuous-learning.md)
is the selected future-facing capability for making engineering experience
useful across sessions. Every real, observable engineering episode is
**eligible** for a cheap learning consideration; not every task needs a new
lesson, new file or a time-consuming postmortem.

Ask the active coding agent a consequential, source-oriented question such as
*"What did previous work teach us about query completeness, and does that
experience apply to the code I am modifying?"* If reviewed lesson records
exist, the current source-installed CLI can narrow lexical discovery to them,
without requiring the historical lesson's ID up front:

```bash
sensemaking-skills semantic workspace-query --operation search \
  --search-kind lesson --query-text "query completeness evidence" --json
```

The no-setup command builds or reuses a **derived** index of a committed Git
revision outside the checkout; on a dirty worktree it indexes committed
source rather than uncommitted edits. It is a read-only source-backed query
from the user's point of view, with a separately cached index; it is **not**
a passive monitor of every work session. Search is lexical, so zero hits
mean no matching indexed text, **not** no relevant experience.

A useful next step is to ask the agent to open the returned lesson's original
`authority_ref` and `evidence_refs`, inspect the current target file, and
explain whether the original failure mechanism still applies. The agent may
**apply, narrow or reject** the historical method/knowledge. The source
episode and current repository retain distinct revisions and authority.

After the real task, use the **existing** Learning/Reconciliation guidance to
decide whether new evidence materially changes product knowledge, the old
lesson's interpretation, the responsibility or the agent's conditional
reasoning method. Preserve only changes future sessions need in the narrowest
existing Git-reviewed or execution surface. A routine correct edit can finish
with implicit `NO_MODEL_CHANGE` and no extra artifact. Never infer causal
benefit merely from a query hit, an agent's post-hoc account or passing CI.

Current implementation includes reviewed lesson retrieval, source/revision
disclosure, and agent-facing eligibility/reconciliation guidance. **A
fully automatic learning engine, independent reuse, comparative benefit and
cross-repository method transfer have not been established.** See the
[SCL program](docs/superpowers/plans/2026-11-12-sensemaking-continuous-learning.md)
for evidence gates and
[the CLI contract](docs/semantic-architecture/persistent-knowledge-cli.md#search-only-reviewed-lessons-or-other-claim-kinds---search-kind)
for query details. No additional Skill or Campaign is required for this use.

### Optional: attach the view to an active Campaign

Use this only when a Campaign already binds the target and its responsibility is
the change in progress. The intended sequence is: read the Campaign
responsibility; request the context of the files that change; inspect the
original authority and source those records cite; build ordinary code; and
reconcile only consequential knowledge. No Skill, planner or onboarding step is
required.

```bash
sensemaking-skills campaign working-context --workspace "$CAMPAIGN" --json \
  --knowledge-db /outside/knowledge.sqlite \
  --knowledge-repository owner/repository \
  --knowledge-ref "$INDEXED_SHA" \
  --knowledge-repo . \
  --knowledge-path src/relevant_module.py \
  --knowledge-path src/related_module.py
```

- The four `--knowledge-*` identity and index options are all-or-nothing. Repeat
  `--knowledge-path` for up to eight files. Each file keeps its own coverage; the
  files are not implied to depend on one another.
- The knowledge checkout must be the Campaign target's repository. A mismatch, an
  unindexed revision or a failed query is an explicit error, never a silent
  fallback.
- The attached view is added beside the Campaign fields and changes none of them.
  It describes the indexed revision. Read the original source before relying on
  it, and check `caveats` for historical, dirty or unassessed coverage.

Skip Campaign entirely for a clear bounded task. Using this view does not establish
S5 longitudinal reuse or S6 transfer; those claims need separate qualification.

### Default product-facing path

You normally need only three entry surfaces:

```text
human first use
-> GETTING_STARTED.md

any repository request (understand, explore, decide, or implement when authorized)
-> using-sensemaking

long-horizon or full-autonomy continuation
-> composed by using-sensemaking (strategic-sensemaking-loop)
```

Use a specialized Skill directly when its bounded responsibility is explicitly
what you need. Deeper policy, continuity, Campaign, journey, organization,
semantic-architecture, and validator surfaces should appear only when they
materially help the current work.

For the full map, see
[`docs/system-capability-atlas-v1.md`](docs/system-capability-atlas-v1.md).


```text
Known narrow change, locally evidenced, one context
-> direct bounded work + relevant tests

Exploratory creative/UI design with unresolved experiential value
-> expose an isolated bootable preview with enough smoke checks to inspect it
-> observe genuine interaction before hardening speculative layout behavior
-> keep no-data-loss, persistence, security and author-authority safeguards

You want to understand a repository or what it could become
-> use using-sensemaking; it builds or reuses the semantic foundation first
   and can finish with no code change

Repository/product future itself is open and you want plausible construction paths
-> using-sensemaking composes strategic-repository-analysis for Level-3 analysis

You want a long-horizon episode to resume from one prompt
-> using-sensemaking composes strategic-sensemaking-loop
-> it reuses current artifacts and skips stages that are already complete

You want FULL AUTONOMY / FULL DELEGATION toward a terminal repository outcome
-> using-sensemaking with strategic-sensemaking-loop's autonomous terminal mission
-> it continues across bounded responsibilities until the terminal goal or a genuine stop boundary

Material completed-work or repair claim
-> stronger evidence / reconciliation / finding-specific verification when warranted

Repository-specific decision state must survive fresh contexts,
agents, machines, or a long-running responsibility
-> use a Campaign for durability and reconstruction
```

The current product model separates several reasons for stronger support:

- **user supervision capability** affects how much explanation/scaffolding is useful;
- **desired delegation** affects how much repository-answerable judgment the agent should exercise within granted authority;
- **decision complexity** affects investigation/sensemaking rigor;
- **consequentiality** affects caution, evidence, validation, and reconciliation;
- **continuation complexity** affects whether durable Campaign state is worth its cost.

These are qualitative agent judgments, not scores, modes, or routing rules.

A preview booting successfully verifies inspectability, not usability. Firsthand
feedback may justify a reversible personal design direction but not universal
preference; before a development default handles real content, verify touched
save/reopen/recovery and authority invariants. This is existing proportional
rigor, not a new Spike Mode or permission to bypass protected transitions.

```text
more guidance != more visible machinery
large task != Campaign required
high consequentiality != Campaign required
desired delegation != granted authority
```

For the detailed agent-facing interpretation, see `skills/using-sensemaking/references/adaptive-guidance-v0.md`.

## Delegate a complete repository mission

For high-delegation development, you can delegate a **terminal repository
outcome** instead of manually sequencing every feature, refactor, or repair.

A useful product-completion mission is:

```text
Goal: Build this repository until every feature and capability explicitly
required by the current authoritative product scope is implemented and satisfies
its applicable acceptance and repository-qualification criteria.

Operating policy: Reconstruct current repository reality before assuming work is
still missing. Resolve decision-changing uncertainty before implementation. Use
repo-sensemaker when repository-wide evidence could materially change the next
responsibility. Use durable Campaign state when continuation complexity makes
transient context unreliable. After each bounded responsibility, reassess what,
if anything, is warranted next.

Scope discipline: Treat only current authoritative product commitments as
requirements. Backlog items, candidate directions, stale issues, historical
plans, and speculative improvements do not become required work unless current
authority promotes them.

Authority discipline: Desired delegation does not expand granted authority. Do
not silently revise product-thesis commitments or infer permission to merge,
release, deploy, publish, mutate external systems, or perform destructive
actions.

Stop conditions: Stop when authoritative requirements are satisfied or
legitimately dispositioned and no decision-changing gap blocks the completion
claim; when no further repository change is warranted; when a reserved owner or
product-thesis decision is required; or when an external blocker prevents
further authorized work.
```

This delegates **intermediate engineering judgment**, not unlimited scope or
authority. For additional bounded mission patterns and anti-patterns, see
`skills/using-sensemaking/references/delegated-goal-patterns.md`.

### Run a full-autonomy terminal mission

When you want Sensemaking to keep selecting and completing warranted
responsibilities until a terminal outcome is reached, use
`strategic-sensemaking-loop` with the autonomous terminal-mission profile.

A canonical prompt is:

```text
Run this repository mission with FULL AUTONOMY and FULL REPOSITORY DELEGATION.

TARGET:
[TARGET_SYSTEM_OR_FEATURE]
or AUTONOMOUS_HIGHEST_LEVERAGE_BOTTLENECK

TERMINAL GOAL:
Advance the authoritative product scope until the target capability/system is
construction-complete and satisfies all repository-answerable acceptance and
qualification criteria.

AUTONOMY:
Proceed through repository-answerable decisions and implementation
responsibilities without waiting for further approval. After each consequential
responsibility, reconcile current reality, identify the highest-value remaining
difference to the terminal goal, establish the next warranted responsibility,
and continue automatically.

STRATEGIC SEARCH:
Run repository-wide breadth -> frontier candidates -> proportional depth ->
construction paths only when Level 3 is genuinely open or reopened. Generate
only materially real alternatives; do not force an arbitrary count. When
strategy is already settled, resume at the current responsibility/execution/
reconciliation boundary.

CONSTRUCTION:
Prefer BUILD / REVERSIBLE BUILD when retained construction is warranted and more
useful than separate evidence-only work. Complete every decision-relevant
vertical layer required by the capability without manufacturing irrelevant
architecture.

FIELD VALIDATION:
External trials, panels, professional asset production, and live telemetry are
deferred until construction completeness unless current authoritative
requirements make them genuine prerequisites. Synthetic personas and
first-principles reasoning may guide construction decisions but are not empirical
evidence.

EVIDENCE:
Implement -> verify -> reconcile -> promote repository status only when the
evidence supports the claim. Do not leave TODOs, placeholders, empty stubs, or
deliberately incomplete happy-path-only behavior where the target requires the
omitted behavior.

AUTHORITY:
Full repository delegation covers ordinary repository-local construction,
repair, refactor, deletion, documentation, tests, qualification, status updates,
issues, branches, commits, and pull requests. Merge, release/deployment,
credentials/billing, Level-4 thesis choices, genuine owner-preference decisions,
destructive external mutation, and cross-repository scope expansion remain
separately governed unless explicitly granted.

STOP ONLY WHEN:
- the terminal repository outcome is satisfied and supported by applicable
  repository-answerable evidence;
- no further repository change is warranted;
- a genuine owner/Level-4 decision is required;
- an unavoidable external blocker prevents all remaining warranted work; or
- the next required action exceeds granted authority.
```

The target token `AUTONOMOUS_HIGHEST_LEVERAGE_BOTTLENECK` means: select the
highest-value remaining difference between current repository reality and the
authoritative terminal outcome, using qualitative Sensemaking judgment rather
than a numeric priority score.

Full autonomy does **not** force breadth search after every responsibility and
does not imply automatic backlog execution. A responsibility can complete while
the terminal mission remains open; after reconciliation, the loop should select
the next warranted responsibility and continue.

Construction-before-field-validation is a mission policy, not a universal
Sensemaking law. When external evidence is an authoritative prerequisite for a
specific safety, legal, regulatory, or product claim, the agent must preserve
that prerequisite or narrow the claim rather than bypass it.

Synthetic personas are design-reasoning aids, not observed users:

```text
synthetic persona
!= empirical user evidence

repository qualified
!= externally validated
!= production deployed
```

Protected-transition authority may be granted separately, for example:

```text
MERGE_AUTHORITY = YES
RELEASE_AUTHORITY = NO
DEPLOY_AUTHORITY = NO
```

Repository policy still controls whether the transition is actually available.

### Verify Skill identity before attribution-sensitive trials

Record three separate identities: the reviewed source revision, the installed
Skill tree in the intended discovery root, and the instructions actually loaded
by the host. A matching installation does not prove which Skill the host loaded,
especially when multiple discovery roots or cached sessions exist.

For a file-based installation, run the existing drift probe from a reviewed
source checkout, selecting the actual root and Skill explicitly:

```bash
git rev-parse HEAD
python scripts/probe_skill_distribution.py --repo-root . \
  --installed-dir /path/to/actual/skills --skill using-sensemaking --no-write
```

Without `--installed-dir` the probe uses `~/.agents/skills`, which may not be
the Codex, Claude, or other host's selected root. It compares the entrypoint
and references; inspect the complete tree separately when extra files or local
customizations matter. Without `--sync`, the probe does not modify installed
Skills. **`--no-write`
only suppresses the report file: `--sync --no-write` still changes installed
Skills.** Without `--skill`, sync can affect multiple Skills. Before an explicit
replacement, identify the intended root, inspect and preserve divergent files,
and limit the operation to the authorized Skill.

For the loaded identity, use the host's actual invocation and content or version
evidence when available. A catalog entry or a file comparison alone does not
establish it. If the host does not expose that evidence, record the loaded
identity as unknown; a running session need not reload an updated file. Hosted
or non-filesystem Skill surfaces may have a separate update mechanism.

```text
repository Skill current
!= harness-loaded Skill current automatically

behavior observed under stale/unknown Skill identity
-> useful normal-use evidence may remain
-> causal attribution to the current Skill revision is weaker
```

Do not throw away the episode. Record the mismatch and narrow the claim.

The first bounded normal-use episode is preserved in
`docs/normal-use/autonomous-terminal-mission-trial-001.md`.

Canonical details:
`skills/strategic-sensemaking-loop/references/autonomous-terminal-mission-v1.md`.

## Diagnose or analyze repository evolution

Ask the active coding agent to use `using-sensemaking` as its control discipline.

When repository-wide evidence could materially change the next bounded responsibility, `repo-sensemaker` can produce a diagnostic `repository_sensemaking_brief`.

When the question is higher-level—**what could this repository become, what coherent ways could it be constructed from here, and what strategic uncertainty distinguishes those futures?**—use `strategic-repository-analysis`. It produces a `strategic_repository_analysis` containing a current-system model, capability/limitation map, Strategic Frontier, coherent construction paths, qualitative comparison, decision-changing uncertainty, and a semantic strategic disposition.

When you want the agent to **start or resume the entire strategic episode without manually prompting every transition**, use `strategic-sensemaking-loop`. It composes the existing strategic analysis, responsibility, execution, evidence-return, reconciliation, and reserved-decision surfaces. It does not create a master artifact or force all stages to run.

When a later repository state needs to be compared with an earlier strategic
analysis, author a new analysis with explicit continuity metadata when that
relationship is decision-relevant. Deterministic projections are then available:

```bash
sensemaking-skills strategy inspect --artifact artifacts/strategic_repository_analysis.md
sensemaking-skills strategy paths --artifact artifacts/strategic_repository_analysis.md
sensemaking-skills strategy uncertainty --artifact artifacts/strategic_repository_analysis.md
sensemaking-skills strategy assumptions --artifact artifacts/strategic_repository_analysis.md
sensemaking-skills strategy compare --before /path/to/older.md --after /path/to/newer.md
sensemaking-skills strategy drift --artifact artifacts/strategic_repository_analysis.md --repo /path/to/repo
sensemaking-skills strategy history --artifact /path/to/sra-1.md --artifact /path/to/reconciliation.md --artifact /path/to/sra-2.md
sensemaking-skills strategy graph --artifact /path/to/sra-1.md --artifact /path/to/reconciliation.md --artifact /path/to/sra-2.md
```

`strategy drift` reports typed mechanically observable source/evidence/declared
governing-authority currentness. `strategy history` and `strategy graph`
project only relationships declared in explicitly supplied analysis/reconciliation
artifacts. They do not declare strategy invalid, infer causal history, select a
path, or require reanalysis by themselves.

Optional path-transition references such as `PATH-2/T1` help locate bounded
work inside a longer strategic trajectory when that reconstruction would
otherwise be difficult. They are not roadmap tasks or automatic next actions.

```text
repository diagnosis
!= repository evolution synthesis

strategic disposition
!= implementation authorization
```

Typical reasons include:

- repository reality may contradict the apparent task;
- ownership or architecture boundaries are unclear;
- docs, tests, implementation, and plans may disagree;
- the task crosses unfamiliar subsystems;
- the next responsibility cannot be selected safely from the request alone.

Skip repository-wide diagnosis when the task is already mechanically narrow and locally evidenced.

The Skill performs semantic diagnosis. Deterministic scripts/CLI validate and persist results; they do not replace the agent's judgment.


When the open strategic question spans **multiple repositories whose identities are already explicitly selected**, use `multi-repository-strategic-analysis` to compare capability ownership and boundary/allocation futures. Do not use it to discover repositories automatically or to turn explicit dependencies into an execution schedule.

```text
explicit repository set + material boundary decision
-> multi-repository-strategic-analysis

automatic repository discovery
-> not supported / not authorized
```

When strategic work reaches a return or reserved-decision boundary, use the
smallest companion surface that preserves the decision:

```text
returned evidence materially changes a prior strategic analysis
-> strategic-repository-reconciliation

owner preference / policy / reserved authority is the missing premise
-> owner-decision-capsule

a governing Level-4 commitment is materially challenged
-> thesis-review-packet

decision-changing evidence comes from outside repository authority
-> external-evidence-packet
```

These packets are semantic-agent artifacts. They do not automatically mutate
strategy, make the owner's choice, ratify a thesis revision, or turn external
evidence into repository truth.

## Analyze consequential change impact

Use `change-impact-analysis` when the implementation target is known but a safe
completion claim depends on understanding what else the change materially affects.

Typical examples:

- a shared contract/API change;
- an ADR/authority boundary change;
- a release identity or qualification change;
- a change that can stale documentation/claims;
- an explicitly scoped cross-repository interface change.

```text
reference occurrence != material impact
impact identified != change authorized
follow-up responsibility != backlog item
```

The output is `change_impact_analysis`. It records affected surfaces,
verification/reconciliation needs, bounded follow-up responsibilities, and one
closure effect; it does not execute or authorize the follow-up.

## Start a Campaign when durable continuation is warranted

A Campaign is the central durable Level-2 abstraction. Use it when repository-specific decision state needs to survive agent/session boundaries or otherwise become reconstructible. A Campaign is **not** the universal entry point for Sensemaking.

For a directly initialized Campaign:

```bash
sensemaking-skills campaign init \
  --workspace /tmp/CMP-0001 \
  --campaign-id CMP-0001 \
  --mission "diagnose and repair the repository boundary" \
  --target-repo /path/to/repository

sensemaking-skills campaign status --workspace /tmp/CMP-0001
```

Initialization records repository identity/state and creates durable structure. It does not infer the uncertainty, responsibility, capability selection, or authority.

For repository-level strategic work, inspect Level-3 state first and use `campaign strategy handoff` only after the active agent has explicitly selected a current frontier item and responsibility.

## Use the small Campaign root first

`campaign --help` shows the durable kernel only. Secondary composition,
history, portability, graph, strategy, and compatibility tools are under
`campaign advanced`. Historical direct command paths remain callable during
the compatibility window, but new guidance should use the advanced namespace.

## See the current Campaign golden paths

When Campaign durability is warranted, the CLI exposes static navigation for composing existing Campaign surfaces. It does not choose a flow or execute its steps. The canonical workflow-composition reference is `docs/agent-workflow-golden-path-v1.md`.

```bash
sensemaking-skills campaign advanced workflow list
sensemaking-skills campaign advanced workflow show single-repository
sensemaking-skills campaign advanced workflow show fresh-context
sensemaking-skills campaign advanced workflow show transferred-campaign
sensemaking-skills campaign advanced workflow show multi-repository
```

The same agent-facing reference ships at `skills/using-sensemaking/references/golden-paths-v1.md`.

```text
flow shown != flow recommended
step listed != step authorized
golden path != workflow engine
Campaign flow catalog != mandatory Sensemaking choreography
```

## Admit validated evidence

Installed v0.3 distributions carry the canonical validator runtime:

```bash
sensemaking-skills campaign ingest \
  --workspace /tmp/CMP-0001 \
  --artifact /path/to/repository_sensemaking_brief.md
```

For development, `--framework-root /path/to/sensemaking-skills` may explicitly select a source checkout. A bad explicit override fails closed.

## Reconstruct and preflight

```bash
sensemaking-skills campaign resume-profile \
  --workspace /tmp/CMP-0001 \
  --profile working \
  --json

sensemaking-skills campaign advanced preflight \
  --workspace /tmp/CMP-0001 \
  --json
```

The working profile recovers the complete authored primary responsibility (including scope, trigger evidence, success conditions and dependencies) and active uncertainty (including consequences). The minimal profile is for orientation; use working or the existing full `resume-context` before relying on the operative records. Use audit or original state when additional boundaries or history matter. Neither a recorded authority classification nor mechanical preflight grants permission.

Use `campaign doctor` when a mechanical preflight failure needs a bounded diagnostic path.

## Inspect capabilities after responsibility selection

```bash
sensemaking-skills campaign advanced capability-context \
  --workspace /tmp/CMP-0001 \
  --responsibility-type architectural_review \
  --json
```

Capability results are deterministic and unranked. Availability/compatibility is not selection or execution authority.

## Record an agent-authored decision

Use the explicit decision commands after the active agent has made the semantic judgment:

```bash
sensemaking-skills campaign advance --help
sensemaking-skills campaign defer --help
sensemaking-skills campaign close --help
```

The decision surface now treats bookkeeping as machinery: `--transition-id`,
`--to-state`, and (for advance) `--responsibility-id` are optional and are
generated deterministically when omitted. The agent still supplies the semantic
content: decision, responsibility statement, blocked decision, scope, authority
classification, evidence, and success conditions.

```text
agent supplies semantics
machine supplies bookkeeping

authority classification recorded
!= authority granted or enforced
```

## Complete and optionally archive a terminal Campaign

`campaign close` remains the semantic terminal decision. Only afterward can a deterministic completion receipt be created:

```bash
sensemaking-skills campaign advanced closeout --workspace /tmp/CMP-0001 --json
sensemaking-skills campaign advanced completion-receipt --workspace /tmp/CMP-0001 --json
sensemaking-skills campaign advanced archive --workspace /tmp/CMP-0001 --json
```

Archive is a nondestructive marker, not a success judgment.

## Transfer a Campaign to a different path or machine

Inspect bundle bytes before durable import:

```bash
sensemaking-skills campaign advanced bundle-inspect --bundle /path/to/CMP-0001.bundle --json
sensemaking-skills campaign advanced bundle-resume-context --bundle /path/to/CMP-0001.bundle --json
```

After explicit import, provide the local target path rather than asking Sensemaking to discover it:

```bash
sensemaking-skills campaign advanced target rebind \
  --workspace /path/to/imported/CMP-0001 \
  --target-repo /new/path/to/repository \
  --json
```

Rebinding accepts only the same recorded repository identity and exact recorded Git/worktree state. It is not target refresh.

## Multi-repository Campaigns

Additional repositories are explicitly added by alias. Relationships are explicitly authored, then mechanically checked:

```bash
sensemaking-skills campaign advanced multi-target add --help
sensemaking-skills campaign advanced multi-target relate --help
sensemaking-skills campaign advanced multi-target verify --help
sensemaking-skills campaign advanced multi-target dependency-check --help
sensemaking-skills campaign advanced multi-target graph --help
```

Multi-target membership or dependency validity is not proof that the architecture or execution order is correct.

## Inspect evidence lineage and reconciliation

```bash
sensemaking-skills campaign advanced lineage --workspace /tmp/CMP-0001
sensemaking-skills campaign advanced reconciliation --workspace /tmp/CMP-0001
```

These commands reconstruct mechanical provenance/disposition state; they do not decide what the evidence means.

## Handoff and resume

```bash
sensemaking-skills campaign advanced handoff --workspace /tmp/CMP-0001
sensemaking-skills campaign advanced resume --workspace /tmp/CMP-0001
```

The durable handoff allows a fresh context to reconstruct the Campaign without relying on the previous chat transcript.

## Schema compatibility

Current Campaign artifacts use schema version 2. Historical v1 artifacts can be inspected and deterministically qualified through the schema-evolution surface documented in `docs/campaign-schema-evolution.md`.

## Real-harness qualification

A real coding-agent harness attempt can be frozen into the evidence package described in `docs/external-golden-path-verifier.md` and verified with the `sensemaking_skills.external_qualification` module.

Synthetic fixtures validate the verifier itself; they are not substitutes for a real empirical harness run. Current owner direction does not require new experiments as a prerequisite for bounded repository-only/hermetic construction.

## Important boundaries

```text
validator passed != semantic truth
available capability != selected or authorized capability
handoff != recommendation
lineage != warrant
flow shown != flow recommended
step listed != authorized action
completion receipt != proof of correctness
archive != success
repository rebound != repository selected
multi-target relation valid != architecture correct
Skill installed != Skill observed/invoked by the harness
external verifier PASS != universal compatibility
```

For current release/strategic state, see `STATUS.md`, `docs/operations-runbook.md`, and `docs/release-v1.0-contract.md`.

## Reconstruct a full decision journey

When strategy, responsibility, execution, evidence return, and reassessment already exist but are spread across different surfaces, use Decision Journey Productization v1.

Start with caller-selected guidance:

`bash
sensemaking-skills journey guide --intent repository-future
`

Available intents are deliberately small and static:

- `repository-future`;
- `responsibility-unclear`;
- `selected-work`;
- `returned-work`;
- `repository-changed`;
- `change-consequences`;
- `multi-repo-boundary`;
- `intellectual-development`.

This is guidance, not automatic routing. The command does not invoke the suggested capability. For intellectual method or integrated cognitive capability development, choose `sensemaking-skills journey guide --intent intellectual-development`. Its source pointer leads to the [Intellectual Method Portfolio](skills/using-sensemaking/references/intellectual-method-portfolio-v1.md), not a separate controller or a required workflow.

For fresh-agent context, explicitly choose a profile:

`bash
sensemaking-skills journey context --profile strategic --strategy-artifact artifacts/strategic_repository_analysis.md
sensemaking-skills journey context --profile responsibility --workspace /path/to/CMP-1
sensemaking-skills journey context --profile execution --workspace /path/to/CMP-1
sensemaking-skills journey context --profile reassessment --workspace /path/to/CMP-1 --change-impact-artifact artifacts/change_impact_analysis.md
`

For the complete contract, companion templates, and playbooks, see:

- `docs/decision-journey-productization-v1.md`
- `docs/decision-journey-playbooks.md`

