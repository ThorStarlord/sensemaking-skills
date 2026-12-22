# CLI Reference

**Status:** human-readable overview of the `sensemaking-skills` command line.
**Authority:** subordinate to the machine contracts
`docs/cli-contract-v1.0.yaml` and `docs/cli-json-contract-v1.0.yaml`. When this
page and a contract disagree, the contract and the code win. Regenerate exact
option lists with `sensemaking-skills <command> --help`.

Design rule shared by every command family: **the CLI performs mechanical
operations and never makes semantic decisions**. It does not select a
responsibility, rank options, choose a next action, or grant authority. The
active coding agent owns the control loop (ADR 0013).

```text
sensemaking-skills [--version] <command> ...
```

## Command families

| Command | Purpose | Detailed doc |
| --- | --- | --- |
| `setup-skills` | Copy packaged Skill trees to an explicitly chosen harness discovery root. No harness auto-detection. | `docs/harness-adapters.md`, `INSTALLATION.md` |
| `validate` | Validate a repository sensemaking brief or workflow plan (`--artifact`, `--json`). | `docs/validation-workflow.md` |
| `handoff` | Select an installed or explicit package `using-sensemaking` source, inventory a target repository, and write a ready-to-use handoff prompt (`--repo`, `--output`, `--question`, `--harness`, `--scope`, `--skill-path`, `--package-skill`, `--expected-source-ref`, `--resume-from`, `--resume-claim`, `--json`). Does not analyze semantics. | `docs/cli-reference.md` (below) |
| `analyze` | Compatibility alias for `handoff`; retained for the Version 1.0 command surface. | `docs/public-surface-v1.0.md` |
| `test` | Shadow-mode validation automation over sample repositories (`--repos`). | `docs/archive/phase-reports/` (historical) |
| `campaign` | Durable Campaign state, handoff/resume, execution companions, lineage, bundles, multi-target, provenance. | `docs/campaign-cli.md` |
| `strategy` | Inspect authored Level-3 strategic analyses. | `docs/strategic-continuity-v1.md` |
| `journey` | Read-only decision-journey projections. | `docs/decision-journey-productization-v1.md` |
| `organization` | **Advanced/optional** read-only role/capability topology; not part of the default control loop. | `docs/capability-organization-tracer-v0.md` |
| `semantic` | Mechanical semantic substrate (catalog, conformance, probes, map build, companion state). | `docs/semantic-architecture/README.md` |
| `release` | Local release-authority audit. | `docs/release-authority-audit.md` |

## `campaign`

Grouped by intent (all read/write only durable Campaign state; none infers a
decision):

- **Lifecycle:** `init`, `advance`, `defer`, `close`, `closeout`, `archive`,
  `completion-receipt`.
- **Inspect:** `status`, `inspect`, `history`, `diff`, `inventory`, `explain`,
  `working-context`.
- **Integrity:** `validate`, `doctor`, `preflight`, `graph`, `graph-integrity`,
  `replay`.
- **Evidence:** `ingest`, `lineage`, `reconciliation`.
- **Continuity:** `handoff`, `resume`, `resume-context`, `resume-profile`.
  `minimal` is compact orientation; `working` and `audit` preserve the full
  authored primary responsibility and active uncertainty without applying
  history limits to those records. Use `working` for the fresh-context
  golden path, and consult additional boundaries when needed.
- **Capabilities:** `capabilities`, `capability-context` (unranked candidates
  after the agent classifies a responsibility).
- **Execution companion:** `execution handoff|inspect|result|result-template|
  result-seal|result-import|export|factory-issue`.
- **Strategy bridge:** `strategy inspect|diff|handoff`.
- **Targets:** `target rebind|verify-rebind`;
  `multi-target add|relate|inspect|verify|refresh|rebind|graph|dependency-check|
  execution-view`.
- **Uncertainty history:** `uncertainty-record|relate|show|history|graph`.
- **Semantic companion:** `semantic-state`, `semantic-state-append`.
- **Bundles:** `bundle-export|verify|inspect|import|graph|resume-context`.
  Export stages and verifies the complete ZIP before replacing the destination;
  failed preparation preserves a prior archive. Inspection and import consume
  the same opened archive and checked manifest; import rechecks each file's
  bytes before writing. Ephemeral resume and graph use that checked import.
  Bundle format v1 and successful
  command payloads are unchanged. Verification rejects literal path aliases,
  case-folded file aliases and file/directory conflicts. These are transport
  integrity checks, not semantic truth or authorization to continue a Campaign.
- **Provenance:** `provenance`, `provenance-publish` (preview by default;
  publishing is explicit).
- **Static guidance:** `workflow list|show` - golden paths only; never routes
  or executes.

## `strategy`

`inspect`, `paths`, `uncertainty`, `assumptions`, `compare`, `drift`, `history`,
`graph`. Projections of declared state; no strategic judgment.
For developmental trajectory reasoning, `strategy paths --artifact PATH --json --include-trajectory-context`
also projects authored dependencies, capability references, transitions, unlocks,
risks, assumptions, and other existing path context. Its
`shared_trajectory_context` groups literal typed capability references by
builds-on/required roles and shared declared assumption IDs within one analysis;
legacy prose/missing fields remain unassessed. Shared references are not
validated dependencies, shared causal enablers or a priority ranking.
`strategy graph` scopes path, assumption and transition identifiers to their
original supplied analysis, using exact declared references or exact supplied
file paths; unresolved or ambiguous references remain separate. Graph node
identifiers are presentation-local, not stable semantic IDs. `strategy compare --before OLD --after NEW --json --include-trajectory-context`
also reports changed context fields for matching local path IDs and whether
declared decision assumptions differ. These are opt-in JSON projections, not
semantic path matching, validated dependencies, or automatic reconsideration.
Missing fields remain missing; inspect original artifacts and reconciliation.

## `journey`

`inspect`, `context`, `delta`, `impact-closure`, `guide`. `guide` shows static
guidance for one caller-selected intent and never routes.

## Advanced/optional: `organization`

`inspect`, `role`, `skill-profile`. Explicit topology only; no worker
allocation, Skill selection, execution authority, or default-loop role. Use only
when topology itself is decision-relevant.

## `semantic`

`catalog`, `conformance`, `probe`, `map-build`, `state-append`, `state-show`;
`workspace-orient` (source-pinned path inventory), `workspace-query`
(one-revision knowledge retrieval), and `workspace-changes --base-ref REV`
(two-commit semantic delta without manual index preparation; optional
`--pr-merge-base` for PR-scoped semantic knowledge changes).
`knowledge-recheck [--path FILE] [--all] [--json]` needs no index: it compares
each current reviewed record's citations with the committed sources at `--ref`,
using the commit that last wrote the record as the baseline, and lists records
whose cited file, quote or line is gone. Other changes are counted, and listed
with `--path` or `--all`. It describes cited bytes, not whether a record is true.
A reused index reports `index_state: reused`, `build_source: null` and `build_provenance: STORED_STATEMENT`; the acquisition recorded when the snapshot was first stored appears as `stored_build_source`. That is a stored statement, not an acquisition in this run. A cache written before the field existed reports `NOT_RECORDED` until `--refresh`. See [workspace index fields](semantic-architecture/persistent-knowledge-cli.md).
`workspace-query --operation context-for PATH --include-source-relationships`
optionally adds committed Python AST importers, direct imports, test
references, top-level symbols and leading-underscore cross-module imports to the authored path context; it is syntactic,
not a runtime call graph or coverage result. Add `--symbol NAME` for direct
references, test functions/methods, a source-level behavior surface and
guard-derived verification scenario candidates. Guard conditions preserve
enclosing if/elif/else branch polarity and include the failed assertion
predicate for an assert; they are bounded syntactic hints, not complete
execution path conditions. A clipped predicate carries
`condition_truncated: true`, also disclosed as a verification-plan gap.
Non-test CALL references retain bounded call-site keyword syntax, lexical
container and source digest (not runtime binding). Unclipped guard
predicates expose syntactic keyword-capable parameter mentions.
Test candidates are not coverage and scenario hints are not executable tests.
`semantic verification-plan --repo . --ref HEAD --path FILE --symbol NAME`
composes the same authored verification records, direct test-function
candidates and guard scenarios into one change-scoped plan: deduplicated
`pytest_target` candidates (a test file or `file::test` node), a suggested
non-executed pytest invocation that keeps function targets not subsumed by a
file candidate, separate non-executable guard scenarios, authored records that
did not map to a test file, and explicit gaps. It does not execute or generate
tests and does not establish coverage, pass status, test analysis, semantic
truth or authorization.
Opt in to `--include-workflow-expectations` to inspect bounded literal
committed local GitHub Actions run blocks mentioning both the selected
Python filename and symbol. `--workflow-term TEXT` adds up to four
contextual text nominations within matching steps. The separate
workflow_expectations result retains source blob and line provenance,
assertion-shaped text, omissions and unsupported forms; it neither
maps assertions to the symbol semantically nor runs workflows.
`workspace-query --operation context-for|workspace-impact --repo .` compares
tracked changed file names and Git's untracked entries, not every file inside a
wholly untracked directory; `change_scope` discloses the granularity and
`untracked_file_total: NOT_ASSESSED`. Cited sources and target paths are still
matched exactly. Use `workspace-review-context --include-worktree` when
individual untracked file names are required for review.
Both `knowledge-query` and `workspace-query` support `--operation product-outline` for a bounded, source-linked view of reviewed goals, non-goals, serving records and constraints. Optionally add `--subject EXACT_GOAL_ID` to either query to focus on one reviewed goal before limits, preserving its broader goal links, explicit non-standing references, recorded standing, routes and optional candidates. Focused counts exclude unrelated goals/non-goals; missing/non-goal subjects are refused as NOT ASSESSED. The links do not establish outstanding obligations or accomplishment. Add `--include-candidates` to expose separately linked possible futures without promoting them to goal service or engineering priority. `workspace-query --operation product-outline --method-question "<decision>"` and `workspace-query --operation possibility-ecology --subject ID --method-question "<decision>"` attach authored method context at the same resolved revision, with `applicability_to_present_task: NOT_ESTABLISHED`; they do not select a method. Add `--include-method-trials` (or `semantic method context --include-trials`) for question-matched historical trial pairs including trials without a lesson link; separate limits, omitted/truncated results and chronology/closure limits remain explicit. `workspace-query --operation possibility-ecology --subject <goal-or-opportunity-id>` projects one goal's or opportunity's authored candidate family with dimensions, realization state, goal links, inter-candidate relationships and claims shared by multiple candidates; for a goal it also follows exactly one explicit specialized-goal `serves_goal` hop into `descendant_goal_candidates` with `via_goals` provenance. `product-outline --include-candidates` mirrors that one-hop family in `indirect_candidate_opportunities`. Neither view infers a hierarchy, rank or selection. `workspace-changes --base-ref OLD --ref NEW --json --include-possibility-evolution` adds a bounded comparison of authored opportunity records, their incident authored relations and directly linked authored claims. It uses exact indexed revisions and existing authored-field/source-fingerprint classifications, preserves before/after source pointers and scope changes, and independently limits each delta category. Add `--possibility poss:ID` to focus that evolution projection on one opportunity present at BASE or TARGET before limits: the full authored focus record is shown on each side even when unchanged; direct incident relations and linked authored claims (including other opportunities) use scoped counts and deltas. The generic raw deltas remain repository-wide. Changed links/premises invite reconsideration; they do not establish enabling effects, emergence, causal impact or selection. `workspace-review-context --include-candidates` additionally shows BASE candidate evidence paths touched by a committed diff as reinspection signals, never automatic strategic reassessment. It also adds `candidate_reconsiderations`, which evaluates explicit `file:`, `claim:` and `symbol:` references inside an authored `revisit_when` and reports `FIRED`, `NO_MATCH` or `NOT_ASSESSED` with evidence; free text without those refs remains `NOT_ASSESSED`. In explicit `--path` review, excluded or unavailable paths and whole-claim comparison remain `NOT_ASSESSED`; the evaluator does not turn a restricted diff into a whole-repository no-match. A committed symbol comparison without a match cannot assess dirty symbol bytes; it reports `NOT_ASSESSED` when the working path changed. A fired reference is a reconsideration prompt, not a staleness verdict, selection or authorization. `semantic method context|record` reads or materializes optional experience-informed method precedents; `semantic method trial open|close|show` preserves an optional predecision method commitment and a later attributable result, with a content digest, descendant-commit close checks and a fail-closed show surface; a recorded episode may optionally reference an authored `decision` claim at its source revision so the existing decision and method consumers show the method-decision chain. Direct `semantic method context --question TEXT --lesson lesson:ID` (repeat at most eight IDs) adds exact nominated lesson reviews at the resolved revision, independent of ranked discovery and its limit; missing/non-method lessons and incomplete related records are disclosed, and the agent retains applicability and composition judgment. When an exact nominated lesson exists without an authored method, the method status remains `NOT_ASSESSED` with `NO_AUTHORED_METHOD` and no candidate; its additive `retained_lesson` view supplies the statement, recall conditions, indexed source provenance and bounded linked records. The view's `projection_status` (`PROJECTED` or `PARTIAL`) describes retrieval coverage, not applicability. Such lessons do not enter method discovery, candidate counts or method composition. Repeat `--method-lesson lesson:ID` with `--method-question` in product-outline or possibility-ecology to request the same exact review inside the resolved developmental decision. Opt-in nominations include bounded `composition_evidence` grouping visible shared related records and direct lesson links with exact relation provenance, plus a separate `authored_evidence_overlap` view of shared exact direct lesson citation strings (distinct membership, omissions and unavailable nominations). Neither shared citations nor related records establish identical historical source bytes, independent evidence, inferred complementarity or automatic method choice. `semantic decision record` materializes an agent-authored consequence-informed review of an existing `arch:` option as a new `decision` claim and relations; it preserves the option and preference and creates an unreviewed proposal. `semantic possibility record` materializes an agent-authored synthesis of existing goals, possibilities, capabilities and assumptions as a new hypothetical `opportunity` proposal with validated provenance; it does not generate, rank or select possibilities. The `semantic possibility record`, `semantic method record` and `semantic decision record` producers accept `--draft-only --output .sensemaking/proposals/NAME.json` (or `artifacts/history/NAME.json`) to keep an unreviewed output outside the knowledge index; method episode/evidence tracking, identity and disposition checks remain in force. `semantic knowledge-proposal-check --proposal DRAFT --destination .sensemaking/knowledge/NEW.json --repo . --json` checks a contained detached draft as a new unoccupied pack without writing or promoting it; the result includes the checked draft SHA-256. Relative proposal and destination paths are resolved and validated inside the explicit `--repo` root, independently of the invocation directory; absolute paths must remain inside that root. It does not replace ordinary final-path preflight, semantic review or exact clean-commit `knowledge-build`.
`workspace-changes --base-ref OLD --ref NEW --claim-focus CLAIM_ID --json`
adds a focused comparison of one exact authored claim of any kind and its
direct authored relations and linked claims. The focus is shown on each side
even when unchanged, with authored versus non-authored indexed presence,
existing fingerprint classifications and independently bounded context deltas.
The original global comparison and optional opportunity evolution are preserved;
the result supports reinspection, not a verdict or authorization.
`workspace-changes --base-ref OLD --ref NEW --goal-opportunity-focus goal:ID --json`
compares authored direct and one-specialized-goal opportunity membership,
retaining route evidence, separate record presence and independently bounded
entry, exit and change lists. It does not infer strategic impact or selection.

`workspace-changes --base-ref OLD --ref NEW --capability-opportunity-focus cap:ID --json` compares the explicit opportunity origins and prerequisites of one capability over two committed snapshots, preserving independent role witnesses and record presence. See [capability-centered opportunity evolution](semantic-architecture/persistent-knowledge-cli.md#capability-centered-opportunity-evolution).
Add `--include-goal-capability-evolution` to compare explicit required capability
and implementation-component routes of retained goal members, separately from
membership changes. The new projection preserves source pointers and scoped
route deltas; it is not a feasibility or implementation verdict.
To resume work from typed continuity records, use `knowledge-query --operation continuity-context --digest`.
It lists every current record with its limit and reopening condition, counts the superseded records it leaves out,
and marks direct inputs that a later record replaced (`rests_on_replaced`). It also repeats warnings a current stage selection recorded (`audit_warnings`).
Current means not superseded, not still true.
Follow one record with `--operation explain --subject ID`. Projections need `--complete`, which cannot be combined with `--digest`.


### Construct competing journeys

`sensemaking-skills semantic design-lab --model FILE --compare-builds` searches authored operations, tries combinations and compares how many different routes or capabilities are needed. Use `--model -` for standard input. The [model guide and executable examples](normal-use/design-lab/README.md) explain costs, budgets, blocked cases and limits.

To invent a separating task, specify `--situation NAME` with repeated `--remove FACT`. For a two-stage proposal use `--situation NAME --prepare EARLIER` with repeated `--carry ARTIFACT`. Use `--infer-operation` separately on labeled demonstrations. See [worked interventions](normal-use/design-lab/README.md#when-the-existing-operations-cannot-solve-the-job).

### Replay an interrupted decision

Use the digest for present state. When a decision has changed during a pause, compare the committed owner briefs and the same two indexed histories rendered with the installed code. Use a trusted local repository and its own trusted index. Both commits must contain docs/owner-decision-brief.md. The example uses Sensemaking's history and creates a temporary external index. Skip the builds when the exact revisions are already indexed.

```bash
index_dir=$(mktemp -d)
db="$index_dir/decisions.sqlite"
repository=ThorStarlord/sensemaking-skills
before=$(git rev-parse 3d47419)
after=$(git rev-parse b4c6262)
for ref in "$before" "$after"; do
  sensemaking-skills semantic knowledge-build --repo . --repository "$repository" \
    --target-ref "$ref" --db "$db" --temporary-checkout || break
done
sensemaking-skills semantic decision-replay --repo . --repository "$repository" \
  --before-db "$db" --before-ref "$before" --after-db "$db" --after-ref "$after"
```

The result separates differences between the earlier published brief and its replay, differences from changing records under one renderer, and disagreement with the later publication. Each comparison hashes the full text and shows only the opening diff. A changed hash with no opening diff means look further down the brief. Historical output may have been edited or generated incorrectly. The command never runs old renderer code. A single directly superseded selection can be reinstated in memory against the newer premises. Its simulated opening helps check whether blindly retaining it would be misleading.

Append `--handoff-only` to recover the current steps, recorded moves, trigger for reopening, evidence and reviews along the roadmap predecessor path. Try starting at 313c1c8 to cross two transitions. An unchanged roadmap can still have new evidence. An unconnected path cannot support this comparison. Reassess a flagged move using the replacement statements before spending effort. Review historical findings marked `current: false` against today's source. Direct verification links and their immediate reviews are covered. Neither indirect effects nor unrecorded owner instructions are inferred. The result grants no authority. Output may quote private sources.

### Search and related operations

For `knowledge-query` and `workspace-query`, `--operation search --query-text TEXT`
provides opt-in ranked lexical question matching; it never infers semantic
relevance. Existing `--subject` literal and `--term` OR search are unchanged.
For review of a specific earlier Git-authored decision, add `--decision-focus ID` to `workspace-review-context`: the independent bounded decision context includes direct authored neighbors, observation routes through explicit candidate/evidence links, and committed or opt-in working-path fingerprint overlap. It does not infer reconsideration, current standing or runtime effects.

The same opt-in `--decision-focus ID` on `semantic patch-rehearsal` attaches the prior decision to its existing full-candidate BASE review; verified patch names contribute only to working-source overlap. No patched bytes are indexed or decision reconsideration inferred.

For an explicitly nominated BASE opportunity, `--possibility poss:ID --include-possibility-revisit` adds a separate comparison of its recorded file and visible Python definition references against verified patch operands. See [prospective possibility reconsideration](semantic-architecture/persistent-knowledge-cli.md#prospective-possibility-reconsideration). Independently of `--possibility`, `--include-revisit-sweep` applies the same comparison to every BASE opportunity with a `revisit_when`, reporting `candidate_revisit_sweep` with FIRED claims, counts, `coverage_status` and `condition_coverage`. `coverage_status` is structured-reference scope: `COMPLETE_FOR_STRUCTURED_REFS` only when every opportunity's references are explicit, assessed and parsed; `PARTIAL` when any opportunity, including one that fired, has no explicit reference, an unassessed reference, an unparsed token or a reference beyond the 8-reference limit. Prose never changes it. `condition_coverage` discloses the whole condition: `STRUCTURED_REFERENCES_INCOMPLETE`, then `UNINTERPRETED_TEXT_REMAINS` when prose beside complete references was not interpreted, otherwise `COMPLETE`. `semantic_satisfaction` is always `NOT_ASSESSED`. `structured_boundaries` lists each opportunity that has no explicit reference, an unassessed reference or an unparsed token, with its own reasons. The sweep is a prompt list, not a verdict. No candidate indexing or semantic reconsideration is established.

For 1..4 explicitly selected directed Python route questions, repeat `--source-route FROM_PATH TO_PATH` on `semantic patch-rehearsal`. Independently compare literal BASE and admitted changed Python bytes with explicit edge provenance, exact changed preimages and unavailable-endpoint distinctions. Existing knowledge co-design and BASE review remain separate. See [prospective architectural routes](semantic-architecture/persistent-knowledge-cli.md#prospective-architectural-routes-within-a-rehearsed-candidate).

For two concrete interventions competing on one exact BASE, `semantic patch-rehearsal-contrast` aligns their verified path evidence without requiring a pre-existing decision or possibility. Independently nominate `--decision-focus` and/or `--possibility` to recover shared premises and structured revisit-reference evidence; unrequested context projections are null. It preserves independently nominated claim-set assessments and, when a claim set is requested, adds claim-centered comparison of returned source witnesses and matching changed-source definition evidence. Equal statuses are not equal candidate bytes; the comparison does not determine claim validity or design preference. Optional side-specific modes admit source additions or single/joint knowledge co-design while retaining each candidate's own preflight. Side-specific contract-set nominations retain each candidate's bounded declaration and direct-call evidence, aligning only exact common foci. Repeat `--source-route FROM_PATH TO_PATH` for 1..4 identical directed Python path questions across both independently verified candidate overlays; both patches must change Python source. The paired witness contrast retains each side's complete bounded route evidence and does not infer runtime dependency removal or preference. See [paired developmental intervention contrast](semantic-architecture/persistent-knowledge-cli.md#paired-developmental-intervention-contrast).

For two explicitly complementary prepared patches, `semantic intervention-compose` constructs and independently rehearses their joint candidate, preserves each component's source versions and knowledge preflight, and writes an exclusive detached patch only after joint mechanical checks. Disjoint paths remain the default; repeat `--shared-path` for the complete exact non-knowledge overlap whose before/after source versions and change kinds are identical. For divergent overlap, supply an explicitly authored full joint patch with `--resolved-patch` and repeat `--resolved-path` for every overlapping path (no mixed shared/resolved mode). The joint must preserve all exclusive bytes, the complete path union and BASE/change-kind identities; resolution reports exact A/B/joint byte versions without claiming semantic preservation. For an explicitly resolved knowledge pack nominated in both components, record composition additionally preserves all unchanged BASE records and nonconflicting authored changes, refuses divergent changes to one identity, and permits new jointly authored records. The new `knowledge_record_composition` section reports bounded record origins; joint preflight is still required. With 2..8 explicit `--call-contract-focus` nominations, `--compare-component-contracts` optionally compares independently observed declarations and byte-identical contributed call witnesses from each component to the joint overlay. This is bounded syntactic evidence, not runtime compatibility or an acceptance gate. See [complementary intervention construction](semantic-architecture/persistent-knowledge-cli.md#construct-a-complementary-intervention-from-two-detached-patches).

Use `semantic workspace-review-context --base-ref BASE --ref HEAD --json` to prepare
BASE-revision product intent and per-changed-file architectural context from two
committed Git revisions. For PR reviews, add `--pr-merge-base` with BASE as the
target-branch tip to select the unique Git merge base; the default remains the
explicit two-commit comparison. Missing or ambiguous merge bases fail closed.
The review also exposes path-level overlaps with BASE cited evidence and
uncited changed-path gaps, without inferring semantic staleness.
This is review evidence, not a drift/violation verdict. Add `--source-path PATH`
for paired BASE/TARGET committed Python relationships for one selected review
path; optionally add `--source-symbol NAME` for direct symbol/test identities
and a source-level `symbol_behavior_comparison` (signature, decorators,
docstring hash, direct raises/asserts, source-body hash). A separate
`symbol_guard_comparison` compares the visible multiset of direct guard
kind, full condition text and expected exception. Changed groups retain
counts and source occurrences on both sides; unchanged counts are not
unchanged behavior or site identity. Missing, class or ambiguous definitions
are NOT_COMPARABLE; clipped or omitted predicates yield VISIBLE_ONLY.
The separate `symbol_guard_consumer_context` joins parameter mentions from
differing guard groups to explicit same-side keyword arguments in visible
direct/re-export call references. It retains source citations, call container
and argument text, with clipping and partial evidence disclosed. Positional
binding, defaults, **kwargs, lexical rebinding and argument values are not
resolved. A missing match does not show absence of a consumer.
Inspect the paired original source and verification candidates. This does
not infer logical equivalence, semantic behavior, coverage or impact.

When a rename is the change, `sensemaking-skills semantic refactor-rename
--repo . --path FILE --symbol OLD --to NEW [--patch-out FILE]` previews a
fail-closed unified patch for one tracked top-level Python function or class.
It rewrites direct imports, unaliased name references, module-alias attributes
and literal `__all__` entries, applies the patch in a disposable checkout,
checks that the AST delta is identifiers only and reports unresolved dynamic
sites. A `READY` result is not runtime correctness, test coverage, API
compatibility or complete repository-wide renaming; star imports, rebinding,
dynamic strings/calls and name collisions block the patch.

For a directed architectural source inquiry between two known tracked Python
files, `sensemaking-skills semantic source-route --repo . --ref HEAD --from-path FILE --to-path FILE --json`
finds one bounded import-candidate witness using exact committed AST source.
It inventories the literal Git tree and reads reached regular blobs directly,
without a temporary checkout. It reports edge lines, blob identities, source
digests, ambiguity and search bounds; it is not
a runtime dependency, impact or absence-of-coupling verdict. Add
`--base-ref OLD` to compare the same question at two exact commits, with
separate endpoint and search status for each revision. A missing endpoint or
incomplete negative search is not an observed dependency change. For a single
committed ref, use `--avoid-edge IMPORTER.py CANDIDATE.py` to seek a bounded
syntactic witness avoiding that directed pair without editing source or
changing module matching; this is not runtime failure or independence. See the
[source-route contract](semantic-architecture/persistent-knowledge-cli.md#source-qualified-architectural-routes).

For local JS/TS package declaration inquiries, use the same `source-route`
with two literal committed `package.json` endpoints and repeat
`--manifest-path` for additional manifests. A unique in-scope declared name
and bare workspace marker (`workspace:*`, `workspace:^`, `workspace:~`)
can form a directed candidate. Preserve field roles, exact Git blob identities
and scoped omission counts; use `--avoid-edge` for an alternative witness.
This single-ref mode does not resolve package-manager membership, versions,
installation, import/export conditions, actual service composition or runtime
dependencies. See [package declaration routes](semantic-architecture/persistent-knowledge-cli.md#package-declaration-routes).

To investigate a staggered Python API migration, use a standard Git diff
of 2–8 modified Python files with one diff block per file.

```bash
sensemaking-skills semantic patch-rehearsal --repo . --ref HEAD \
  --patch-file change.patch --call-contract-focus api.py#price \
  --plan-call-migration --json
```

Repeat the focus for up to eight changed declarations. This opt-in mode
includes unchanged direct consumers, requires changed direct caller evidence
per focus and keeps verification planning separate. No additions or
knowledge co-design. The result includes patch text (context and removed
lines too). Treat it as private source. No patch is applied to the active tree.

| call_migration.status | What to do |
| --- | --- |
| ORDER_FOUND | Review the first deterministic file order found. Each `steps[].patch` is one UTF-8 Git diff from the input. Verify the base and hashes, inspect non-call dependencies, then test every prefix before landing it. |
| FINAL_MISMATCH | Inspect the witness in the complete candidate. A different order alone cannot repair that call. |
| NO_SINGLE_FILE_ORDER | The reported call shapes reject every one-file path. Consider joint deployment or author a compatibility bridge and rehearse both phases. |
| INSUFFICIENT_EVIDENCE | Inspect reasons and blockers. Narrow the patch, raise a clipped inventory limit within bounds, or use direct inspection. |

Scope is direct syntactic call shapes for nominated declarations. No
guarantees for behavior, deployed versions, test consumers under `tests/`,
indirect dispatch or imports outside the analysis. A clean final patch can
still have an unsafe intermediate state. Rehearse again on a changed base.
See [the development exercise](generative-long-horizon-development.md).

For an explicit proposed text patch that has not been applied to the active checkout,
`sensemaking-skills semantic patch-rehearsal --repo . --ref BASE --patch-file FILE --json`
applies it in a disposable exact-commit worktree and composes the existing
BASE-only worktree review with candidate reconsideration. It reports patch digest,
actual changed paths, before/after file digests and Python syntax results, not a
runtime or semantic verdict. For modified Python files, it also compares uniquely named top-level definitions
using exact source and normalized AST digests, with separate module-level source
and AST indicators; these are syntactic review signals, not runtime equivalence.
Opt in with both `--source-path FILE --source-symbol NAME` to compare one
actual changed Python file's BASE and candidate guard predicates and same-file
keyword witnesses in `candidate_behavior`. Each side is bound to its exact
file digest; the candidate is a disposable overlay, not a committed revision.
The additive `candidate_behavior.changed_file_guard_consumer_context`
examines direct import and call syntax in other actual changed Python files
on each side, with import citations, file digests, bounds and missing-side
disclosure. The separate `review.source_relationship_comparison` still reads
only BASE for committed cross-file source context. Add
`--include-unchanged-consumers` with both focal options to reuse visible direct
non-test BASE calls outside the verified changed paths, only after checking
each caller's exact digest against contained overlay bytes. The separate
unchanged-file context joins invariant call syntax to each guard side and
discloses incomplete inventory and unverifiable calls. It does not re-resolve
imports or establish unchanged behavior. Package re-exports in the overlay,
runtime effects and test coverage remain outside scope. Missing or
unparseable contexts are not invented empty inventories.
Add `--claim-evidence CLAIM_ID` to inspect the original local fingerprints
of one exact reviewed BASE claim in the disposable overlay. The separate
`candidate_claim_evidence` compares verified patch digests or bounded
unchanged-source reads, distinguishes the authored pack from supporting
sources, and reuses the existing normalized authored-entry comparator
when the original pack changed. Unchanged authored fields/bytes do not
establish validity; missing sources and bounded omissions are disclosed.
No hypothetical knowledge is indexed or accepted.
For a transformation affecting several claims, repeat `--claim-set-evidence
CLAIM_ID` for 2..8 distinct exact BASE claims instead of `--claim-evidence`.
The additive `candidate_claim_set_evidence` keeps each claim's own partition,
groups visible shared paths with per-claim observations, and reuses contained
overlay reads within one shared budget in nomination order. It reports omissions
and unavailable claims; shared citations are not shared validity judgments.
With a knowledge co-design pack and either claim nomination option, add
`--include-claim-relation-delta` to inspect normalized authored direct relation
entries incident on the selected BASE claims before or after the verified patch.
The separate `candidate_claim_relation_delta` reports additions, removals and
field changes within that one mechanically preflighted pack, with explicit
endpoint membership, counts and omissions. It is not a candidate graph or
a semantic validity judgment.
With single-pack or joint knowledge co-design, repeat `--design-claim ID`
for 1..8 distinct authored claim identities to receive the selected
candidate argument's records and direct incident relations. Joint mode
keeps each selected pack and the source pack/digest for every returned
record or relation; unvalidated preflight withholds the projection.
`patch-rehearsal-contrast` accepts the same design focus across independently
nominated single or joint pack arrangements on each side. This is a
bounded authored view, not a candidate graph or a semantic equivalence
judgment. See [design across pack boundaries](semantic-architecture/persistent-knowledge-cli.md#receive-an-authored-design-across-pack-boundaries).
By default it accepts at most eight existing tracked
regular-file modifications and 256 KiB UTF-8 patch text; structural changes,
links, binary changes and Git control files are refused. No target code/test
execution, active-checkout application or automatic acceptance.
Opt in with `--knowledge-proposal .sensemaking/knowledge/NAME.json`
to rehearse a patch adding one new pack and its contained regular-file evidence,
using a disposable index and the existing single-pack preflight. BASE review
remains committed-only; the separate candidate validation is not acceptance.
Use the mutually exclusive `--knowledge-update .sensemaking/knowledge/NAME.json`
for a patch revising one existing pack instead; supporting file additions use
the same contained regular-file and disposable-index rules. The update
preflight includes affected incoming relations, not whole-snapshot validation.
Add `--possibility POSS_ID` to bring one existing BASE opportunity, its
declared prerequisite routes and exact citation/ownership matches for the
actual patch paths into the rehearsal. Missing matches are NOT_ASSESSED.
See the
[patch rehearsal contract](semantic-architecture/persistent-knowledge-cli.md#prospective-patch-rehearsal).

For changes **still being edited** in the checkout, add `--include-worktree`
with `--ref HEAD` (or an exact revision equal to the checkout's HEAD).
For example:

```bash
sensemaking-skills semantic workspace-review-context \
  --base-ref HEAD --ref HEAD --include-worktree --repo . --json
```

This opt-in mode assembles baseline product/architecture context for staged,
unstaged and untracked **path names** as well as any committed differences
between the supplied commits. Original product intent and source fingerprints
remain from the committed BASE revision; working file bytes are **not**
indexed. Per-file context is allocated in `review_scope.selection_order`:
committed changes first, then staged, unstaged and untracked paths, sorted
within each group, so incidental untracked artifacts do not displace pending
source edits from `--max-paths`.

For a known pending set, repeat `--path PATH` (1..32) instead. Explicit-scope
review restricts Git reads to those literal paths, so an unrelated untracked
tree is not walked; every requested path gets BASE context and `--max-paths`
selection does not apply. `review_scope` reports `scope_mode:
explicit_paths`, `changed_requested_paths`, `unchanged_requested_paths`,
`not_found_requested_paths`, `ignored_requested_paths` and
`other_changes_assessed: false`: every other committed or working change is
NOT_ASSESSED, not silently treated as reviewed or unchanged. A requested path
that does not identify a file in the inspected revisions (and, with
`--include-worktree`, the working tree) is not-found, never unchanged. An
ignored working-tree path absent from those revisions is reported as ignored,
not unchanged.

The output distinguishes
`committed_evidence_reinspection` from
`working_evidence_reinspection`, and per-path `change_modes` and
`context.change_relevance` indicate which paths need the agent's own
source/diff inspection. A file present in both categories is reported in
both. The existing committed-only behavior and
`context.committed_change_relevance` remain unchanged without the flag.
The checkout must still point at the requested target revision; otherwise
the optional mode refuses rather than mislabeling later commits as local edits.
Neither a changed path nor a source-fingerprint overlap establishes semantic
staleness, a code defect or architectural noncompliance.

For JavaScript/TypeScript source orientation, both `semantic knowledge-build`
and zero-setup `semantic workspace-query` accept
`--include-js-module-imports --max-js-imports N`. The latter keeps its default
index untouched and stores opted-in source observations in a separate,
limit-specific derived cache, including on repeat queries. The opt-in probe
records literal static ESM import/re-export specifiers with source citations,
not module resolution, architecture coupling or complete JS/TS coverage.
See `docs/semantic-architecture/persistent-knowledge-cli.md` for exact scope,
cache, source-identity and evidence limits. Even in PR mode, it does not
verify GitHub PR identity, complete ancestry, semantic truth or Skill quality.

## `release`

`audit [--repo-root] [--json]`. Exit code 3 on error findings. See
`docs/release-authority-audit.md`.

## `handoff`

`sensemaking-skills handoff --repo TARGET [--output DIR] [--question TEXT]
[--harness generic|claude|codex|opencode] [--scope any|user|project]
[--skill-path PATH | --package-skill] [--expected-source-ref SHA] [--companion-skill SKILL_ID ...] [--include-skill-source SKILL_ID/FILE.md ...] [--resume-from RECEIPT ...] [--resume-claim PACK#CLAIM_ID ...] [--resume-source COMMIT:PATH ...] [--compare-resume] [--compare-resume-knowledge] [--resume-goal-opportunity-focus goal:ID] [--resume-capability-opportunity-focus cap:ID] [--json]` selects an installed or explicitly available `using-sensemaking` Skill source,
inventories the target repository's paths, manifests and entry documents, and
writes `handoff.json` and `handoff.md` with a ready-to-use prompt. It does not
analyze repository semantics, select work or authorize action. It fails closed
if no installed copy is found or multiple copies are ambiguous; pass
`--harness`, `--scope` or `--skill-path` to select one. Currency compares the
installed tree with the packaged source or the install record; a stale or
unrecorded copy is reported, not silently trusted. `analyze` is a compatibility
alias with the same options.

`--package-skill` explicitly selects the executing package's available Skill
source (bundled wheel or framework checkout), without harness discovery or
installation. It is separate from `--skill-path`, `--harness` and installed
user/project scope selection. The legacy `installed_skill` field identifies
the selected source in this mode; the source kind and entry-tree fingerprint
do not establish an installed or host-loaded Skill. Requested-source commit
comparison and executable provenance remain distinct.

When a wheel is built from a Git checkout and its copied Skill bytes exactly match
that commit's regular-file Skill tree, packaging includes an optional build
witness. With `--expected-source-ref`, handoff can compare the selected entry
and available packaged Skill tree to those recorded Git tree IDs even without
Git history in the execution environment. `MATCHES_BUILD_RECORDED_TREE` is a
match to the entry tree recorded at build, not a live committed-tree lookup,
authenticated source, executable-byte check or observed host loading. The
separate `build_tree_comparison` discloses the recorded ref, whole package tree
status and selected entry status. A different recorded build ref is not proof
that the requested commit has different bytes. Builds without exact Git evidence
omit the witness; unavailable/invalid records are not treated as matches.

All command examples may also use the existing
`python -m sensemaking_skills.cli` entrypoint with a verified source checkout
on a process-local `PYTHONPATH` and compatible Python/dependencies. See
[the explicit source route](../skills/repository-semantic-steward/SKILL.md#use-an-available-pinned-source-checkout-without-installing-sensemaking).
No package installation or new CLI surface is required by that route.

The additive handoff fields expose executable code provenance, expected source comparison (direct committed Skill tree when available, otherwise digest-linked record), bounded continuity path inventories and (only on explicit selection) validated prior session receipt projections. `--resume-from` accepts up to five distinct direct repository-relative `.sensemaking/receipts/*.session.yaml` paths. It uses the existing canonical validator against the current target, not a new format or automatic resume selector. Invalid/unavailable receipts are reported without a historical projection. The receipt and strategic-history Markdown path inventories each return all paths when at most forty are present; otherwise each returns the first and last twenty in filename order (`path_selection: LEXICOGRAPHIC_ENDS`, with `omitted_count`). No content is opened to choose these hints. Filename order is not update chronology, relevance, strategic precedence or authority; inspect governing sources and enumerate the relevant directory directly for omitted paths. History paths are not selected analyses. Other bounded inventories and explicit receipt selection are unchanged. The selected historical projection includes bounded authored responsibilities, reasons, artifact refs and validation entries (command and recorded PASS, FAIL or NOT_RUN result, each with omission counts) alongside goal, stop rationale, next and claim ceiling so an agent can examine consequential continuation without treating a previous stop as a current verdict. Each responsibility projects at most twelve validation entries, with `validation_omitted`; a receipt-level `VALID` is a representation check, not proof that its recorded commands ran or passed. Handoff does not run those commands, aggregate their results or establish present verification. The continuity inventory separately lists bounded direct JSON paths in `.sensemaking/proposals/` and `artifacts/history/` without reading their contents. `speculative_record_review_state: NOT_ASSESSED` means no draft validity, unresolved status, relevance, review or authority is inferred, including for previously promoted historical drafts. The handoff is not a snapshot and does not prove loaded Skill identity, relevance, currentness or permission. See [returning engagement](../GETTING_STARTED.md#re-enter-sustained-development).

For an explicitly chosen reviewed claim, `--resume-claim .sensemaking/knowledge/PACK.json#CLAIM_ID` (repeat up to five distinct addresses) carries the authored record and exact committed pack identity into the same handoff. The pack path must be direct and literal; the target must be a Git checkout root. This does not require a semantic index or a prior session receipt. Each selected regular blob at sampled HEAD is limited to 512 KiB, each projected record to 32 KiB; malformed, absent, ambiguous-in-pack or oversized inputs are disclosed as NOT_ASSESSED. The JSON projection contains the original record, blob ID and SHA-256 of its pack bytes, not a validation of all reviewed packs or referenced evidence. The prompt directs the receiving agent to the selected records and original sources, without embedding their statements as instructions. Working-tree edits and detached drafts are not read. The selected pack entry and its bounded bytes are read as literal Git objects, with replacement objects disabled and blob identity verified. Enumerated inherited Git path overrides that redirect a returning handoff's explicit target are refused. No automatic selection or relevance, currentness, truth or authority claim. Without the option the existing handoff payload is unchanged.

When two or more distinct claims in the same literal pack are explicitly nominated, each such row also carries `selected_outgoing_relations`: original authored outgoing rows to the other nominated claims, in pack order, associated with the row's exact pack identity. At most sixteen relations and 32 KiB of summed serialized relation-row bytes per nominated source are projected. The view reports matching raw-row and omitted counts, unavailable peers, and `PROJECTED`, `PARTIAL` or `NOT_ASSESSED`; an empty projected list covers only this outgoing selection, not the whole graph. Invalid, duplicate-ID, unavailable-endpoint and over-bound matching rows are omitted explicitly through the counts. Cross-pack links, unselected endpoints, semantic truth, argumentative dependence, currentness and relation evidence verification are not established. The Markdown and prompt direct the receiver to the JSON rows. Single nominations, separate-pack-only nominations and historical claim comparison retain their existing scope; no new CLI option, index or semantic admission.

For original design workpieces or other authored evidence, repeat `--resume-source FULL_COMMIT:REPO_RELATIVE.md` (1..5 distinct addresses, 128 KiB aggregate UTF-8 source). Each source can name a different exact local 40-character commit; no automatic source choice, checkout conversion, Git replacement object, working-tree read or ancestry claim. The target must be the Git checkout root. Paths use ASCII letters, digits, dots, underscores, hyphens and forward slashes (no empty, dot or parent segments; max 240 characters). The optional `continuity.selected_sources` section in JSON contains exact text, byte count, Git blob/mode, SHA-256 and source commit. Markdown displays the selected text in fences; re-encode JSON text for exact bytes. An unavailable, nonregular, oversized, unsafe-path, NUL-containing or invalid-UTF-8 nomination refuses the capture rather than delivering a misleading partial set. This is distinct from selected reviewed claims and package Skill capture; both can be used together. The option does not establish truth, currentness, relevance, dependency closure, native loading or permission. Read current governing sources; keep selected content local unless authorized to share. Both `handoff` and `analyze` accept the option; without it existing output is unchanged.

`--compare-resume` requires explicit `--resume-from`. It adds a two-tree comparison for each validated final receipt whose working bytes exactly match the receipt at sampled target HEAD. The BASE is its declared exact local end_ref; the TARGET is the sampled HEAD. The receipt need not exist at BASE. Missing history, a nonmatching committed receipt, non-final receipt or unavailable source is disclosed, not treated as unchanged. The ancestry field distinguishes witnessed ancestry, same commit, qualified non-ancestry and unavailable history. Receipt anchors, selected claims and entry comparisons use literal Git objects; ancestry ignores replacements and withholds nonidentical-commit ancestry under detected legacy graft overrides. Two-tree entry comparison does not require an ancestry claim. It compares at most forty distinct literal cited paths per receipt (nominated claim references first, then receipt responsibility/finding/question references), using exact Git object IDs and modes, with unsupported references and omissions visible. No worktree source bytes or file contents are compared, and no full semantic index is required. With `--resume-claim`, compare each nominated claim at the same literal pack#ID address at BASE and TARGET; retain historical records, changed authored field names, and both versions' cited source paths. Absence at an address is not repository-wide claim removal. This is evidence for re-inspection, not a stale verdict, test result, semantic closure or new authority. Each explicitly selected validated receipt also projects up to twelve authored `continuity.resolves_questions` references and an omission count. The opt-in revision comparison adds per-receipt `question_evidence`, linking each returned historical question to its actual durable-reference path status from the existing bounded comparison (or an explicit unassessed reason). An exact question reference can be matched to a resolution declaration only from another explicitly selected validated final receipt anchored to the sampled TARGET, with the same declared repository and an unambiguous selected origin. These are authored resolution references, not validated answers, chronology, current closure, or permission. Missing links do not establish unanswered questions. Omitted references and unselected successors are not searched; no new Git read, index, automatic selection or receipt mutation. Markdown summarizes the scoped rows; inspect original receipts and handoff.json. Without the opt-in no revision comparison is added.

For a consequential selected claim set, `--compare-resume-knowledge` additionally requires `--compare-resume` and one or more `--resume-claim` addresses. It uses existing committed indexes (build/reuse) and the composed `workspace-changes --claim-set-focus` projection once per distinct anchored receipt/target pair, rather than one full comparison per claim. The `continuity.indexed_claim_evolution` section preserves paired index identities, selected IDs, direct authored relationship/linked-record deltas, omissions and unassessed IDs. This compares the nominated ID across the indexed repository, independently of the literal pack-address comparison; it does not establish relocation or semantic identity. Missing or unavailable indexed evidence is disclosed without discarding the no-index comparison. Detected Git replacement or graft configurations leave optional indexed enrichment NOT_ASSESSED rather than mix source bases; the existing derived-cache acquisition contract is otherwise unchanged. This does not certify the historical source basis of an existing cache or atomic configuration stability. No worktree source is indexed, no semantic applicability or authority inferred. Derived index creation is opt-in; ordinary handoff and `--compare-resume` alone do not require indexes.

For goal-oriented developmental continuity, additionally pass `--resume-goal-opportunity-focus goal:ID` with `--compare-resume-knowledge` and a `--resume-claim PACK#goal:ID` that projects that exact authored goal at sampled HEAD. The same indexed comparison for each anchored receipt pair includes `goal_opportunity_evolution` (direct and one-specialized-goal membership, plus retained-member required-capability routes) alongside the original `evolution`. The generated prompt and Markdown point to this separate evidence, including omissions and unassessed pairs. This is explicit documentary scope, not strategic relevance, implementation readiness or authority. The default handoff and existing indexed comparison remain unchanged without this option. The `analyze` compatibility alias accepts the same option.

Use `--companion-skill SKILL_ID` (up to five distinct IDs other than `using-sensemaking`) to inspect explicit sibling trees in the selected root. The optional `companion_skills` rows in JSON, Markdown and the prompt report available, missing or unassessable trees; available rows retain the file digest, package comparison, install-record correspondence and exact committed-tree comparison when possible. Without a local Git comparison, a build-recorded complete package tree that matches at the requested ref can supply a nominated sibling's captured member tree ID. The selected sibling is compared separately to that ID. The entry-specific witness alone is never substituted for sibling evidence; a mismatched package tree or build ref cannot support this comparison. No extra full-package traversal per companion or new witness schema is required. A missing or stale sibling does not change the entrypoint identity result. No method is selected, installed or invoked, and no dependency closure is inferred. Both `handoff` and `analyze` accept the option; default output has no companion field.

With `--package-skill`, repeat `--include-skill-source SKILL_ID/FILE.md` to embed explicitly selected package Skill text in the handoff for a receiving context that cannot read the producer's local paths. The nominations must include `using-sensemaking/SKILL.md`; remaining files may be `SKILL.md` or regular contained Markdown files below `references/` in the selected entry or an available explicitly nominated companion tree. Limit: 1..8 distinct paths and 128 KiB aggregate UTF-8 source. Missing, linked, unassessable or changed source refuses capture. The `portable_skill_source` section preserves exact UTF-8 text, file SHA-256, byte count, selected tree digest and independent source expectation. Markdown presents the source text in fences. The receiving prompt identifies captured source rather than requiring a producer-local Skill installation. Producer-local target, Skill, companion and output paths are observations, not receiving locators or authorized destinations. Supply an explicit receiving target locator, check the sampled HEAD when available, and obtain material target evidence, omitted references and delivered continuity JSON separately if needed. No dependency closure, native loading, method selection, authorization or independent cognitive benefit is established. The ordinary invocation is unchanged. Both `handoff` and `analyze` accept this option.

For capability-centered developmental continuity, additionally pass `--resume-capability-opportunity-focus cap:ID` with `--compare-resume-knowledge` and an explicit `--resume-claim PACK#cap:ID` projecting that exact authored capability at sampled HEAD. Each anchored indexed pair reuses the existing `capability_opportunity_evolution` projection with independent origin and prerequisite witnesses, role transitions, entry/exit, record presence, changed retained authored fields, counts before bounds and omissions. The Markdown summarizes the pair and TARGET roles; the prompt points to the original structured evidence. Compose with an explicitly nominated goal when useful; no additional index is required. Without the option, no capability focus field is added. Both handoff and analyze accept it. No inferred causal, strategic, feasibility or action verdict.

## `validate`

`sensemaking-skills validate --artifact PATH [--json] [--repo-root CHECKOUT] [--target-repo TARGET]`
runs the **existing** `scripts/validate-and-report.py` router and its
artifact-specific canonical validator. Unlike the former instruction-only
placeholder, it validates file contents and returns exit code 5 on invalid
artifacts, 6 when canonical validators are unavailable or fail, and 0 on a
valid result. `--json` emits the router's single structured result object.

By default, the command uses the **existing** canonical validator runtime
already bundled in installed wheels for `campaign ingest`. In an editable
checkout it uses that checkout's canonical `scripts/` directory. An explicit
`--repo-root` overrides this resolution with the provided framework checkout.
No arbitrary current-working-directory search is performed. Missing or
untrusted validator runtime files fail **closed** with exit code 6; they never
produce false validation success. This does not add a second validator
implementation or change artifact semantics.

## Exit codes and JSON

Exit-code and JSON-envelope semantics are normative in
`docs/cli-contract-v1.0.yaml` and `docs/cli-json-contract-v1.0.yaml`; campaign
commands additionally follow `docs/campaign-cli.md`. Source-authored console text
stays ASCII-only by repository rule. User-supplied text that the terminal's code
page cannot encode is written as JSON-compatible `\uXXXX` escapes instead of
failing the command after it has written state; text the code page can encode is
written unchanged.

## Scripts that are not CLI commands

Operator scripts (validators, ledger tools, execution infrastructure) are
indexed in `scripts/README.md`.


### Godot scene composition

```bash
sensemaking-skills semantic scene-composition --repo . --ref HEAD \
  --scene-path game/actors/player_proxy.tscn --json
```

Inspect one committed Godot 4 format-3 text scene, rather than assuming
Python imports describe its composition. Explicitly select
`--project-root SUBDIRECTORY` for a nested Godot project; the nominated
project.godot and scene must be regular files in the exact commit.
The report preserves external resource declarations, their literal
`res://` candidate paths, script assignments and packed-scene instance
bindings on recognized single-line node headers, with source lines,
scene Git blob/SHA-256, and referenced target tree-entry identities.
Duplicate IDs are ambiguous, missing declarations and unsupported
recognized forms are disclosed. The selected scene is at most 512 KiB,
with up to 200 declarations and 200 bindings. The engine is not run;
UID resolution, inherited scene expansion, dynamic loads, non-nominated
property references, internal resources and runtime behavior are not assessed.
A referenced regular file establishes literal path membership, not
resource validity or load success. No target checkout is materialized.

For an actual configured destination or resource-valued assignment,
optionally nominate up to five distinct literal property names. For
example, `--resource-property target_scene` on a portal scene, or
`--resource-property piece --resource-property variant_piece
--resource-property edge_piece` on an authored dressing component.
The separate `resource_properties` rows preserve the owning node,
property line, candidate path and target entry. Single-line quoted
`res://` values retain `LITERAL_RESOURCE_PATH`. A direct
`ExtResource("id")` assignment retains its scene-local resource ID,
declaration status/line, and the URI/path of the unique recognized
declaration, if available; `EXTERNAL_RESOURCE_PATH` means that recognized
declaration supplies a supported literal path. It does not establish
a successful load or uniqueness outside the recognized declarations.
No recognized match or multiple recognized matches have MISSING or
AMBIGUOUS declaration status, null declaration line and target path,
and NOT_ASSESSED property status; an unsupported declared path remains
NOT_ASSESSED even when the declaration is FOUND. These rows do not add
node script or instance bindings. Explicitly nominating `script` can
report the same assignment in both roles; this is not independent evidence.
Other unsupported property forms remain disclosed;
an empty result does not establish absence outside recognized syntax.
There is a 200-property-row bound and 250 distinct target-path bound.
The property observation is not a claim about its script type, actual
property consumption, runtime eligibility or transition behavior.


### Focused Godot scene resource uses

```bash
sensemaking-skills semantic scene-resource-uses --repo . --ref HEAD \
  --scene-path game/chronos_archive.tscn \
  --scene-path game/ruined_causeway.tscn \
  --scene-path game/actors/player_proxy.tscn \
  --resource-path game/actors/player_proxy.tscn \
  --resource-path game/silent_archive.tscn \
  --resource-path game/scripts/runtime/combatant.gd \
  --resource-property target_scene --json
```

The opt-in source inquiry accepts 1..8 distinct selected scenes and 1..8
distinct literal repository-relative focus resources within one explicitly
selected project root (default `.`). It invokes ordinary literal committed
scene composition for each selected scene at one exact commit, preserving
scene Git blob, source SHA-256, scanner issues and original observations.
It returns `SEMANTIC_GODOT_SCENE_RESOURCE_USES`, grouped by focus target
with literal tree-entry status and per-scene declaration, node binding
and nominated property witnesses. `NO_RECOGNIZED_MATCH` does not establish
absence. Same-node contexts pair recognized script/instance bindings and
nominated property rows (literal path or direct external-resource
reference) on the same physical node header where at least one matches
a focus resource; they do not infer property consumption or behavior.
A focus resource can have both an instance-binding and a property role;
the roles remain separate, even for the same declaration. Do not join
external IDs across different scenes. No recursive expansion, global incoming-use
coverage, UID resolution, engine execution or runtime reachability.
Unavailable selected scenes fail the inquiry instead of silently dropping
them; scanner issues and omissions stay visible. Existing per-scene
bounds apply; the optional property interpretation is shared with
ordinary one-scene composition. See the [authored resource role
workpiece](normal-use/2026-12-06-integrated-intellectual-practice-authored-resource-roles.md)
for a real architectural use and its evidence boundaries.

### Prospective Godot configuration origins

For two alternative source interventions, use the existing `semantic patch-rehearsal-contrast --patch-a A.patch --patch-b B.patch --ref BASE --scene-focus SCENE.tscn --scene-resource SCRIPT.gd --scene-node-property PROPERTY --json` (repeat 1..8 scenes and 1..5 names, optional `--scene-project-root`). Single-patch rehearsal accepts the same scene options. For a nominated existing regular .gd resource, `base_script_defaults` and `candidate_script_defaults` expose literal committed and verified overlay script bytes by SHA-256 and source identity; the paired view checks the common BASE script projection. The bounded scanner recognizes column-zero, single-line plain `@export var` numeric/bool literal defaults (int/float/bool typed, untyped or inferred), at most 128 characters per literal and 512 KiB source, subject to the existing overlay-read budget. It discloses missing, multiple, unsupported, and unassessed cases, including unsupported multiline lexical contexts. Within each selected scene, compare the recognized script default with the recognized authored property expression on a uniquely recognized direct script-bound typed node. No recognized expression or declaration is not proof of absence. No effective runtime value, inherited configuration, setter semantics, script validity, runtime mutation, Godot execution, balance, or decision is established. Non-script nominations retain the prior view. Direct source reading remains a valid alternative. See [the worked architectural contrast](normal-use/2026-12-09-integrated-knowledge-based-product-development.md).

