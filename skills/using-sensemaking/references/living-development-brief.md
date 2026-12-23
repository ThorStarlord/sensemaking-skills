# Living long-horizon development brief

For substantial sustained development, deliver an inspectable account of the current bet and maintain it through use. Start from the existing program document where possible. Otherwise use docs/development-brief.md when repository writes are authorized or return the brief inline. Give the owner a short decision summary and access to the detail by default. On request show the full account, the immediate implementation slice or just the executive view. All views use the same evidence.

## Read before choosing

At entry, compare the most recent owner instruction, governing decisions, actual product, prior brief and later results. Explain any conflict at the top. A generated roadmap can faithfully reproduce a recommendation already exercised. Preserve the source and show the intervening evidence. Never edit a generated view by hand or let a working judgment ratify itself.

## Make the reasoning inspectable

Use the following relationships as questions. Combine them, use domain language and link existing evidence. Omit irrelevant detail. No prescribed heading count, scoring ritual or parallel record store.

- Whose intended accomplishment governs? Distinguish owner commitments, delegation, inference and unresolved tension. Explain the product, domain mechanism and present limitation through a real beneficiary episode.
- What observation led to a discovery or idea? What causal hypothesis would make it valuable? What could instead explain the observation? Turn the idea into a possibility someone could experience. Reconsider who acts or what becomes possible. Follow a serious alternative through its different experience, architecture, costs and failure conditions.
- Which possibility became a proposal, which decision selected it and under whose authority? What did it displace? Describe dependent transformations across now, next and later, with a pivot signal. Distinguish proposed work from realized capability, tested behavior and accepted value.
- How will the next responsibility actually be built? Identify current inputs, affected components, state transitions, boundaries, failure recovery, reversible rollout and a whole-use check. Leave distant implementation open where learning could change it.

## Include a visible feedback section

For each consequential uncertainty, connect a prediction to the cheapest informative construction or comparison. Name the evidence source, rival, observation time, contrary result and decision that result would change. Separate immediate correctness from task experience, product consequence and later independent reuse. Mark unavailable signals pending. Proxy results cannot settle human preference.

After material use, record expectation versus observation, limits, revised understanding, changed or retained decision and the next test. Update the roadmap and implementation consequences in the same pass. If results disagree, reopen the responsible assumption. Preserve a rejected path only with a credible reopening condition. Ordinary work can supply the experiment without a separate protocol.

## Test the handoff

Before interruption or completion, leave the next agent a reproducible starting point, the strongest contrary evidence, outstanding risks and what remains delegated. On return, test the inherited bet against current sources before continuing. A successor should be able to explain what changed, perform the next action and say what would reverse it without the original conversation. Repair the missing connection if they cannot. Writing the brief alone never discharges construction or evaluation.

## When successive cycles are individually green

Choose an output that one cycle claims the next can use. Follow that actual output through the receiving interaction. Check what survives interruption before commitment and what remains after commitment. If the second test supplies its own substitute input, identify that seam as untested until exercised. Record which input was simulated and which part of the path actually ran.

For example, an agent demonstrated that a writer could save a review. A successor demonstrated that an existing warning could guide revision. Only submitting a specific warning, reopening the work and choosing that same warning tested the connection. Whether it improved the writing still requires separate judgment.

When an old receipt says fail and a later run succeeds, keep the historical result and point directly to the corrected run, code revision and remaining limitation. Explain the status in one current summary so that a successor need not guess which account governs.

## When rival designs make the same promise

Construct the consequential difference in the work. Ask an independent recipient to infer the earlier choice from what happens later and explain where either choice fits. Change a premise and let the recipient carry the result forward. Preserve an ambiguity if it is the intended experience. Check the reason for a match before preferring a path.

When helpful, use `semantic consequence --work WORK.json` to separate a public reader packet from private intent. The JSON object has a question and two to six paths, each with earlier, later and intent strings. Return only the completed return object via `--review ANSWER.json` with the same work. Treat changed inputs as a new trial. Without the tool, shuffle the two lists separately and keep a private key. Record what changed in the resulting work and leave adoption with the authorized consumer.

## Maintain the receiving decision

Choose the mode from the commission. A request to discuss or inspect returns the
brief inline. Strict read-only takes precedence even if the checkout is writable.
Assessment with documentation updates the existing brief and authorized knowledge
and projections only. Authorized sustained development maintains them at material
changes and before handoff. Neither mode grants permission to publish or ratify.
If the project has a different canonical program document, maintain it in place
using the same reasoning. Do not create a competing summary.

1. Recover the actual governing statement, current stage and selection, last
   experiment and relevant alternatives. Inspect later revisions, open work,
   original sources and the actual consumer. Classify a responsibility as still
   needed, changed, realized, superseded or unnecessary. Separate construction,
   use and beneficiary judgment. Reopen the earliest invalid premise even when
   generated views pass. A branch is not a release.
2. Keep something if forgetting it could change a future action, interpretation,
   authority boundary or experiment. Preserve the source, consequence and what
   would reverse the judgment. Keep a negative result with its conditions.
   Drop resolved logistics, repeated logs, raw conversations and secrets. For
   each removed live reference, explain consequential retirement in the change
   paragraph or transition. Keep historical evidence discoverable through Git
   and the existing source records. Never silently erase a competing decision.
3. If meaning changed, use the Steward lifecycle for the affected existing
   records. Link the successor to the prior state, observations, displaced
   possibility and return condition. Reconsider deferred and rejected options
   when their premises change. Distinguish direct statements, delegated choices,
   proposals and unresolved conflicts. Route a missing ratification to the owner
   queue. ADRs govern architecture. Check the indexed snapshot and regenerate
   affected projections before refreshing the brief. A working interpretation
   may disagree with a view if it names the discrepancy and leaves it open.
4. Give the receiver a concrete action with inputs, affected interfaces,
   recovery, expected signal, cheaper rival and reversal. Verify that the next
   interaction uses the actual output. Challenge the inherited bet with a changed
   premise. Record what changed the work even if the comparison favored the note.

### Optional local check for the standard path

With the package installed, run `python -B -m sensemaking_skills.development_brief`
from the target root (or add `--repo PATH`). It reads docs/development-brief.md,
reports changed or missing selected inputs and returns 1 for review, 0 for
matching pins or 2 for invalid input. It also fingerprints Git index entries
under docs/normal-use, .sensemaking/evidence and .sensemaking/knowledge so a new
tracked result can reopen an unchanged plan. Inspect the diff against the last
brief commit, including staged and untracked work. A match says nothing about
other unlisted work,
semantic validity or acceptance. Check the Git delta and run indexed decision
replay where available. Without the package follow the same steps manually.

For a material update prepare a temporary JSON object outside the repository.
Each field below is one paragraph except sources. Adapt the substance to the
project. Keep ordinary prose around the managed section. Example:

```json
{
  "intent": "The editor requested an unsigned correction. Attribution remains open.",
  "previous": "We expected removing the name to protect the source.",
  "observed": "The published duty roster still identifies one person by hour.",
  "change": "Separate retracting the false claim from publishing a replacement.",
  "alternative": "Revisit a factual replacement if the source consents.",
  "next": "Preview both in a copy, reopen it and discard on unintended disclosure.",
  "test": "Ask an independent reader who can be identified. Prefer the shorter edit if equivalent.",
  "sources": ["docs/disclosure-trial.md"]
}
```

Use actual tracked repository paths. Include decisive implementation, negative
evidence and typed source packs where relevant. Existing roadmap, adaptive and
owner views are included automatically. Review what the preview would retire.
The preview exits 1 for a proposed change. After checking its substance, supply
its Preview SHA256 in the authorized operation:

```sh
python -B -m sensemaking_skills.development_brief --proposal < "$PROPOSAL"
python -B -m sensemaking_skills.development_brief --mode assessment --expect "$PREVIEW" --proposal < "$PROPOSAL"
python -B -m sensemaking_skills.development_brief
```

For sustained work use `--mode development`. Both writes only replace the
marked section of the brief or initialize it. The check binds the proposed
content, selected sources and prior document together. If they move, reconsider
before retrying. Inspect the diff, including preserved manual content. Keep
the summary concise and point to the source for detailed hypotheses, experiment
conditions, implementation and history. No parallel semantic store is needed.


## Layered developmental understanding

The managed receiving section is an entry point, not the complete brief. Maintain
the surrounding program account in place, with linked authoritative sources:
executive decision and conflicts; owner intent and domain/product understanding;
actual and possible product states; rival futures and causal mechanisms;
architecture and developmental horizons; immediate implementation; experiments
and feedback; consequential learning and history. Use links rather than duplicate
generated projections. Refresh the affected layers when meaning changes, even
if the receiving paragraph or fingerprints still match. Do not claim the optional
maintenance command verifies those layers. Read-only use returns the proposed
changes without writing. A missing layer is consequential only if it impairs
understanding, choice, construction or reception.

## Independent evidence tracks and cumulative accomplishment

Do not make an unavailable beneficiary judgment in one domain a prerequisite
for independent investigation in another. Preserve the creative receiving gate
for artistic claims; pursue authorized software development concurrently.
If a persisted selection conflicts with a later owner instruction, surface the
conflict and use the existing Steward and independent Forward review lifecycle
before replacing the projection. Do not silently rewrite the generated view.

For comparative work freeze equivalent source information, including warnings
and negative findings, before allocating treatments. Record actual model,
resources, authority, contamination, outputs and missing observations. Allow
ordinary practice to select its own method and both arms to originate product
possibilities. Compare actual receiving accomplishments, not document volume.
Carry a real predecessor output into a changed circumstance; assess whether
the successor challenges, transforms and realizes it. Measure reconstruction
effort and avoid claiming superiority when ordinary practice is equivalent.
Retain evidence that changes a future choice, including discarded alternatives
with reopening conditions. Cross-project transfer requires a demonstrated
mechanism in the receiving domain, not a verbal analogy. Independent adoption
requires a fresh recipient and actual use; same-context work is not independent.
