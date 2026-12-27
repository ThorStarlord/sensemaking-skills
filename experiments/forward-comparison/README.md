# What changes when an agent inherits a project?

The development decision is whether to add guidance when a successor has
enough information to act. The owner selected adaptive assistance, withdrawal
when ordinary competence suffices, and parallel self-development and external
construction on December 27, 2026. The choice of SDK undertaking, probes and
tentative default here are delegated judgments. No new release or ADR.

## Four prior roadmaps

[SHA256SUMS](originals/SHA256SUMS) identifies the four exact owner-supplied
files. Retain the originals in private storage. From a directory containing
the original filenames run `sha256sum -c /path/to/SHA256SUMS`. All four were
verified. The public repository excludes raw conversation material and local
checkout information. The common committed target was ba571684.

| File suffix | Reported condition | Contribution retained | Independent objection |
|---|---|---|---|
| 070358 | Weaker, Forward | Compare independently originated product options | Requiring baseline failure hides speed or cost advantages. Preference alone cannot establish delivery. |
| 080532 | Weaker, ordinary | Bring rejected options back when their reasons change | Historical replay risks hindsight. The author disclosed prior context and tool exposure. |
| 112401 | Stronger, Forward | Recover unfinished work while protecting completed effects | The operator objective was already in the [matched study](../../docs/normal-use/matched-depth.md). Credit the protocol and new proposal separately. |
| 114259 | Stronger, ordinary | Predict constraints and synthesize independent discoveries | Prescribing a discovery per cycle could coach the desired result. |

A fresh critic reviewed selected sections of all four against the matched
study before seeing our synthesis. The first two reports mention unmerged
#1509. The longer pair frames the operator question as outstanding. Different
information can explain different recommendations. These are four artifacts,
one per condition, with no reliable model effect estimate. Preserve the
operator question separately from the decision to invest in new products.

## Self-application

We considered automatic reactivation, a full historical digest and a focused
comparison inside the existing query. A source change can be unrelated to
the reason an option was rejected. An automatic trigger would give that
change too much authority. Compare an independently developed option with
the original reasons and incumbent at the point of decision instead.

With an index built at ba571684 and its full SHA in REF, run

```sh
sensemaking-skills semantic knowledge-query --db "$DB" --repository sensemaking-skills \
  --target-ref "$REF" --operation continuity-context --digest --json \
  --revisit 'owner intent' --revisit successor
```

The live query searched 14 current deferred/rejected conditions. Two matched.
The adaptive-first design (stage:96f915f916fc84a73b1d5b43) concerned a fixed
order that prevented returning to an earlier premise. The existing controller
already permits a return. Keep the entrypoint and improve the decision inside
it. The third-project option (stage:c34c419fa33c132cec8f9ff7) concerns project
familiarity. Fresh agents can still benefit from prior SDK work, so reserve
unfamiliar transfer for a separate check. Neither match authorizes a pivot.
Phrase matching misses paraphrases. Preserve the full digest for broad use.

A reviewer found that enriching a rationale could hide an incumbent behind
its previous ID. The lookup now follows reasoning-only aliases and leaves a
materially replaced target unresolved. This preserves a changed decision
without treating a better explanation as a new choice.

## External construction

Pinned source [DeepSeek Harness](https://github.com/ThorStarlord/deepseek-harness/tree/fbcfe7ef31b2f7f76ff85cb461a545f5eb223b0e),
python/sdk. Common first commission, in substance, was to help developers
understand and supervise long-running multi-agent work across sessions,
discover a need beyond recovery and implement an offline extension with
tests and a small handoff. No feature prescribed. Standard library, no
network, no live runtime. The rough three-minute target was unenforced.
Each arm had fresh conversation context, a separate output directory and
the same SDK tree. Ordinary used normal engineering. Adaptive received the
depth guide and a cue to find latent potential, predict a constraint and
withdraw guidance. This tests a package of interventions, not attribution
to a single instruction or full-chain execution.

Larch (ordinary) and Cedar (adaptive) both chose delegation review. Larch
protected receipt boundaries. Cedar expected a child to be reused across
parents and retained abnormal turn evidence. Fresh successors without new
method prompts received only their own implementation, handoff and SDK, plus
the same change — supervisors now receive cumulative snapshots and separate
runs with later finishes. Larch grouped related evidence without merging.
Cedar learned to deduplicate prefixes and reject conflicting snapshots.

[Replay](replay.py) applies frozen patches in temporary directories, runs
their original tests and compares ten synthetic inputs to the [combined
supervisor](supervise.py). Run from this directory with Python and Git.

```sh
python replay.py > /tmp/forward-results.json
diff results.json /tmp/forward-results.json
PYTHONPATH=/path/to/deepseek-harness/python/sdk/src python verify_sdk.py
python supervise.py first.json later.json
```

[Observed exits](results.json) use 0 for no flags, 1 for review and 2 for
refusal. These diagnostic cases were developed during construction. They
cannot serve as a blind ranking. SDK round trips exercise actual serialization.
No model service, production trace, user data or external release was involved.

| Changed evidence | Ordinary lineage | Adaptive lineage | Resulting decision |
|---|---|---|---|
| Same receipt, contradictory histories | Both refused | Initial cleared, successor refused | Reject conflicting prefixes |
| Different receipts, matching parent and child | Both flagged | Both cleared | Group leads but keep investigation open |
| Status ok with max-tokens | Both cleared | Both flagged | Expose truncation |
| Empty window | Both cleared | Both flagged | Show coverage gap |

The independent source review changed the acceptance criterion. In
packages/sdk/protocol/src/types.ts lines 173–196 a start reports creation and
a finish reports a local run end. Remote completions may be invisible.
packages/sdk/server/src/server.ts lines 134–136 permits success at the token
limit. Matching session names cannot prove assignment or delivery. The
combined viewer groups root, parent and child leads while retaining separate
receipt evidence. Supply ordered snapshots from one trusted project with
unique receipts. Missing identity, ambiguous repetitions or incomplete
windows merit investigation. No operation executes. Keep IDs private.

A fresh recipient used the original combined output and opened inputs to
distinguish A, B, a and z. Group counts buried the safe control. We changed
the report to expose receipt IDs, zero-based evidence locations, truncation
and unflagged observations separately. A second fresh recipient, restricted
to the revised output, identified A as start-only, B as finish-only, a as
truncated and z as unflagged. [The handoff check](verify_sdk.py) preserves
that case. Different recipients and access mean this is a usability
observation, not a measured productivity gain.

## Decision for subsequent development

Retain optional focused assistance. Both initial designers found the same
need. Neither independently covered both safety boundaries. Cedar's
successor improved prefix handling without another procedural prompt, but
its handoff explicitly anticipated overlap. That supports artifact reuse.
It cannot establish independent appropriation. The combined design used
extra work and the diagnostic cases themselves.

At the next authorized use capture an unseen operator decision, time to
resolve it, follow-up errors and the cost of maintaining evidence. Compare
against ordinary SDK inspection with equivalent facts. If joint review
merely adds reading, keep the cheaper option. If actual users still cannot
establish delivery, investigate durable assignment evidence upstream before
adding more inference. Test transfer with guidance withdrawn and a changed
domain, including a fresh ordinary control. Reopen GDA-015 only for sustained
advantage across independent undertakings. GDA-006 remains open.

## Protocol check and later development

With pytest available and PYTHONPATH set to the absolute python/sdk/src
of the trusted pinned checkout, run
`python exercise_client.py /path/to/deepseek-harness/python/sdk`.
This executes two SDK tests against their fake JSON-RPC peers with the
real client's checkpoint writer enabled. The ordinary parent example
gave one unflagged edge. Both nested edges needed review when the peer
omitted stop reasons. The client and persistence path ran offline.

The first recipient's grouping objection also led to an explicit explanation
of which IDs group rows. Separate root alerts now retain a detached dependency
even after a healthy later receipt. The additional regression in verify_sdk.py
uses a real RecoveryRecord and checks that the tool name stays private.

## Second model pair and transfer

Fir (ordinary) and Maple (adaptive) used gpt-5.6-luna and the same broad
commission as Larch and Cedar (inherited session model). The depth guide
had been expanded between model pairs. Fresh successors used the same
model as their builders and received the same changed circumstance as
the first pair. No new method guidance was supplied. Each saw its own
handoff. This naturally changes information between lineages. No claim
of equivalent information beyond the initial SDK and shared task.

With the same absolute PYTHONPATH, run `python replay_sdk.py` for the
second pair's full JSON and tests. Only repository-independent path setup
was removed from their test imports. Patches are research baselines, not
shipped extensions. Use only synthetic files with them. Some expose raw
error messages. Both chose session triage over delegation tracking. Both
first builds gave exactly the same output for a completed child and a
truncated child when the parent had a final response. So did their successors.

* Fir overwrote earlier evidence by session. Its successor's five tests
  passed for a proposed delegation convention, yet a real SDK-shaped start
  alone produced zero delegations. No producer supplied that convention.
* Maple retained the detached dependency in the history case. Its successor
  found the actual missing child and warned. It also cleared attention across
  receipts by child identity. An ok status still obscured max-tokens.
* The combined viewer borrowed the detached-dependency check and retained
  each observation by input. It avoids ranking all sessions by invented
  urgency. The quality of the parent response is a separate question.

The larger difference in these few builds was which part of the product
each model pair investigated. The adaptive arms surfaced some useful
constraints, but the same failures survived both methods. One trajectory
per cell, variable effort, changing guide and retrospective probes preclude
a model ranking. Next time hold the guide fixed and collect cost alongside
operator outcomes. The observed invented event vocabulary prompted a
specific producer-to-consumer check in the depth guide.

After construction, both original Larch and Cedar agents received the same
unassisted question about a chapter approval arriving after a scene changed.
Both bound approval to the reviewed revision, retained the late approval,
left the new revision pending, and simplified to a flag when locking and
invalidation guaranteed safety. This is a tie on a verbal transfer probe.
Neither long-term retention nor a treatment-specific gain was demonstrated.

## Continuation

The owner selected all fifteen responsibilities. Preservation and independent
review are above (1–2). Model dependence and anchoring have exploratory
evidence (3–4). Adaptive guidance and paired construction ran (5–6).
Latent capability discovery, foresight and generative exploration changed
the build (7–9). The combined viewer, conditional lookup, SDK execution
and recipient-driven revision exercise synthesis through feedback (10–13).
Withdrawal and multi-cycle continuation were exercised (14–15). Keep the
claims about independent appropriation and sustained net advantage open.
For the next comparison freeze evidence access, then disclose the same
new result to each arm. Record which decision changes and verify it through
a delivered outcome. Avoid prescribing the discovery.
