# Adaptive Stage-Selection Skill Set (v1)

The second complementary competency under the single public controller
(`using-sensemaking`). It chooses which development stage responsibility is
warranted *now*, using the same typed records, pins, findings and projections as
the [Forward Logical-Causal sequence](forward-logical-causal-v1.md). It is not a
second controller, an automatic router, a scoring model, an authorization or a
claim of realized benefit.

## Required inputs

Query the complete typed continuity context before selecting:

```bash
sensemaking-skills semantic knowledge-query --repository "$ID" --db "$DB" \
  --target-ref "$COMMITTED_REF" --operation adaptive-context --complete --json
```

Read the current owner intent and pending owner questions, active Forward stage
records, current `developmental_state` records (including adequacy and alignment
findings), and every deferred or rejected alternative with its persisted
`reconsider_when` trigger. Also inspect the owner intent and the actual evidence
behind each condition; a recorded trigger is a prompt to check reality, not a
mechanical predicate. When the CLI is available, run `semantic knowledge-recheck`
first: an active or deferred stage it lists rests on text that is no longer in
the cited source, so reread that source before marking the assumption `held`.
Aborting on a truncated result is mandatory. If the store
is unavailable, use the documented direct source reading or no-CLI fallback and
record that the typed application was not established.

## Dispositions

Every selection names one disposition and one target. The statement explains
the grounded reason; `consumes` lists the exact record IDs actually used.

1. **`advance-forward` — Continue Forward / Advance stage.** When the upstream
   active records hold and the next Forward stage or the next Roadmap step is
   ready. `target` is the next stage (`product-definition`, `product-design`,
   `product-architecture`, or `development-roadmap`), and the corresponding
   Forward specialist performs that stage. Advancement does not waive the
   [fresh-context review](fresh-context-substantive-review-v1.md) gate.
2. **`execute` — Execute Construction / Verification.** When architecture holds
   and concrete implementation or fix work is warranted. `target` is
   `construction` or `verification`. The selection records why construction (or
   verification) now, what result is expected and what would stop or redirect
   it. Existing authority, scope, repository rules and stop conditions still
   govern the work; this selection authorizes none of it by itself.
3. **`reconsider-alternative` — Reconsider Deferred Alternative.** When observed
   `devstate` or new evidence triggers a persisted `reconsider_when` condition.
   `target` is that alternative's stage and `alternative_ref` is the exact
   deferred or rejected `forward_stage` record, which must also be in `consumes`.
   Name the observed condition and the evidence. Adopting the alternative means
   recording a new active `forward_stage` that supersedes the current active
   record (with the old active record available as a new deferred alternative);
   never edit or delete the old records. A trigger firing does not by itself
   establish that adoption is warranted.
4. **`return-upstream` — Return Upstream.** When real build, test or usage
   evidence contradicts an upstream assumption. `target` is `product-definition`,
   `product-design` or `product-architecture`. State the contradicted
   assumption, the evidence and the expected upstream revision. Return to the
   responsible specialist; do not silently rewrite an active stage or owner
   intent. If the challenge reaches Product Identity or Major Roadmap Direction,
   raise a plain-language Owner Confirmation item before any merge.
5. **`owner-question` — Escalate Plain-Language Owner Question.** Only for a
   genuine high-level product or intent conflict that the agent cannot resolve
   from the owner's existing statements and evidence. Phrase one concrete
   question in plain language with the options and consequences, and never use
   it for schema, JSON, CLI, naming or other technical micro-details. A genuine
   owner question is recorded as a pending `owner_intent` item (standing
   `unresolved` or `direct_owner_statement` as appropriate) with its question;
   do not resolve it by agent consensus. Until the owner answers, the challenged
   stage stays provisional.

A selection that fits none of these dispositions (for example a pure no-op or a
waiting period) needs no record. Do not manufacture a decision. A consequential
selection that changes product direction uses the existing
[fresh-context substantive review](fresh-context-substantive-review-v1.md) gate;
record that review as a separate source-pinned `developmental_state` consuming
the selection record, and do not claim review without a separate reviewer.

### Realize the selected move

When the result challenges the selected move, compare a rival explanation under [developmental feedback](developmental-feedback.md) and reselect from current evidence.

A lack of external evidence limits claims about transfer. Check whether an independent reversible construction would yield useful learning now. Apply a stop only to the responsibility it governs. See [inventing and testing a product future](generative-long-horizon-development.md).

Apply [developmental realization](developmental-realization-v1.md).
When construction and inquiry interact, select the first warranted target
and explain the dependency and follow-through. Use execute/construction for
a useful build, execute/verification for a warranted trial or check when
the current design holds. For exploratory reframing choose the stage whose
understanding must change. Preserve the existing dispositions. Show why a
cheaper source is insufficient for any trial, how contrasting observations
change the next responsibility and which guardrail stops the cycle.
Reassess the underlying goal after the selected action. Zero observations
limit conclusions and warrant considering a trial, never automatic execution.

## Reasoned recommendation

A selection is the controller's #1 recommendation. Before recording it, use
`divergent-exploration` to consider the dispositions and development paths that
could plausibly be better, including ones that challenge the current framing.
Give the selection a `rationale` (see the Forward sequence reference, "Rationale
field") that ties it to Owner Intent, the Product Definition and code you
verified, and says why it beats the paths considered. Persist the materially
different paths as deferred `development-roadmap` alternatives with their own
rationale. The owner brief presents the recommendation with the full comparison.

## Diagnostic sections (required)

A newly prepared selection must carry `diagnostics`. `continuity-prepare` fails
closed, naming the missing section, when any part is absent, a placeholder
("none observed", "TBD") or too thin:

1. `reality_check`: `verdict` (`compounding`, `hard-gains` or `mixed`) and
   `evidence` from real code or state. Ask whether recent cycles compound toward
   completion or pile adapters onto a brittle boundary (a local maximum).
2. `outcome_evidence`: `code_verification` (tests, renders, CI) kept apart from
   `real_outcome_data` (real users, beneficiaries or external evaluators), and
   `real_outcome_observations`, an integer count. Zero is reported as a warning,
   never hidden behind passing tests.
3. `assumption_audit`: one entry per current `forward_stage` record:
   `check: assumption` for each active stage, `check: reconsider_when` for each
   deferred or rejected alternative, with `status` (`held`, `strained`,
   `broken`, `fired`, `unverified`) and concrete `evidence`. The CLI checks
   coverage against every pack in `.sensemaking/knowledge/` and refuses an audit
   that omits one.
4. `competing_moves`: at least two distinct moves spanning at least two
   dispositions, each with `disposition`, `target`, `move` and a four-part
   `rationale`. Test more code (`execute`) against stopping to fix
   Architecture, Design or Roadmap (`return-upstream`), reopening an alternative,
   pausing for an empirical outcome trial (`execute` -> `verification`),
   advancing or asking the owner. The first move is the #1 move and must equal
   the record's `disposition` and `target`.
5. `guardrail`: an observable `condition` in the next cycle and the `response`
   (stop coding, return upstream or switch trajectory).

Heavy forcing belongs at Stage 5, Adaptive selection and milestone checkpoints,
not on routine build commits.

## Record and projection

Persist the selection as a source-pinned `adaptive_selection` record in
`.sensemaking/knowledge/` (a dedicated pack such as `adaptive-selections.json`
is appropriate) through the normal Steward lifecycle: `continuity-prepare`,
`knowledge-proposal-check`, review, commit by target policy, then
`knowledge-build`. The record carries `object_id`, `record_type:
adaptive_selection`, `standing: selected`, `disposition`, `target`,
`alternative_ref` (for `reconsider-alternative`, otherwise null), `statement`,
`producer` (the actual Skill, typically `using-sensemaking`), `consumes`,
`sources`, `effect`, `claim_ceiling`, `reconsider_when` and `previous_state`
(null or the prior selection it supersedes). Consumption emits `references`
edges. Superseding a prior selection uses `previous_state`; never overwrite a
record. For a consequential directional selection, record any resulting
`developmental_state` as a separate superseding transition rather than editing
history.

```bash
sensemaking-skills semantic adaptive-render --repository "$ID" --db "$DB" \
  --target-ref "$COMMITTED_REF" --output docs/adaptive-stage-selection.md
sensemaking-skills semantic adaptive-render --repository "$ID" --db "$DB" \
  --target-ref "$COMMITTED_REF" --output docs/adaptive-stage-selection.md --check
```

The generated view states the current and historical selections beside the
inputs, with an Adaptive Assessment & Stage-Routing Brief for each current
selection (or the gap, for a selection recorded before the diagnostics existed). It omits its own enclosing commit ID; commit it, rebuild the index for
the resulting revision and check again. No automatic routing, scoring or hidden
controller is introduced. A selection is a declared delegated judgment, not
semantic truth, owner ratification, implementation authority or evidence of
beneficiary value.

After a major pivot (`return-upstream`, `reconsider-alternative`, or a change of
the next milestone), also regenerate and `--check` the
[owner decision brief](forward-logical-causal-v1.md#owner-decision-brief) and
present its options and choice points in the PR or final response. Present
them to the owner before merging when the pivot changes product identity, design
direction or roadmap priority without a prior explicit owner selection.

## Check for consequences outside the index

Before reusing the selected move, compare its reconsideration condition with the living brief, results of ordinary use and new evidence, including work completed since the last record. With two indexed commits, use `semantic decision-replay --repo . --repository ID --before-db OLD_DB --before-ref OLD_SHA --after-db NEW_DB --after-ref NEW_SHA --handoff-only`. A retained selection crossing changed evidence is flagged for review. Open the relevant files and decide whether the condition actually applies. If truncated, inspect the complete Git diff. With only one revision inspect the original decision and current evidence directly.

A clean replay cannot rule out changed circumstances. It compares committed snapshots under docs/normal-use, docs/development-brief.md and .sensemaking/evidence. Check other product surfaces and owner instructions separately. Preserve historical owner words when retiring an exercised recommendation. Update the affected decision and projections before handing off new priorities.

## Responsibility register and reconsideration

When `.sensemaking/register/developmental-responsibilities.json` exists, inspect
open (`authorized`, `in_progress`, `reopened`, `blocked`) responsibilities and
their `reconsideration_conditions` alongside `devstate` and `forward_stage`
records before selecting the next move. Use read-only
`sensemaking-skills semantic responsibility-query --state in_progress,blocked,reopened --json`
when convenient to avoid repeating fulfilled work or overlooking a blocked or
reopened commitment. When new evidence confirms, contradicts, or makes a
responsibility dispensable, run `sensemaking-skills semantic responsibility-impact --id <ID> --json`
to trace affected upstream/downstream commitments and linked continuity records
before choosing `execute`, `reconsider-alternative`, or `return-upstream`. Both
queries return mechanical filtering/reachability only; semantic selection and
prioritization remain with the active agent.

