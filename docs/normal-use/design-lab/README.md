# Invent a product by exchanging responsibilities

A developer needs independent ideas from a successor. Showing the incumbent up front can anchor the draft. Withholding it indefinitely risks losing the constraint it protects. Try the two experiences below on the same feature.

## A. Run a silent exchange

Give a fresh recipient only the job, input materials, public examples and success condition. Privately preserve the incumbent and a second example whose expected result comes from an independent requirement. Keep the first draft intact. Reveal the missing condition and let the recipient revise. Run both attempts and the incumbent on both examples. Stop if the recipient lacks authority or access to the material.

In a rehearsal, one workshop counted each ticket number once across all events. The ordinary example had one workshop. A second workshop issued the same number. The first design counted one admission, while the incumbent and revised design counted two. The new product opportunity was a host that can answer one predicted example without distributing the incumbent. A disconnected user needs a separate return packet instead. One designer rehearsed both roles here. The later experiment below used an independent first submission.

## B. Construct unlisted journeys

From the repository root, run the same search on three distinct problems.

```bash
for case in challenge boarding tradeoff; do
  sensemaking-skills semantic design-lab --compare-builds \
    --model "docs/normal-use/design-lab/$case.json"
done
```

- [Independent invention](challenge.json) combines the workshop's first draft with a walkthrough's delayed reveal, a constraint check and a shared case. Without the original author neither design provides that complete experience alone. The goal here includes procedural independence, so this cannot establish that independent drafts are better.
- [Boarding](boarding.json) models a late passenger with a dead phone. Matching ID to a manifest and marking a single gate's roster takes 50 illustrative seconds. This combines two designs and reaches three of five situations. A stale roster and a scanner without a name index remain open. The initial version wrongly allowed the lookup everywhere. Require the index and try the missing-index case before proposing the combination.
- [Local or remote prototype](tradeoff.json) separates two implementation goals. Two local actions cover the situations if the recipient can tell which to invoke. One portable workflow takes three actions, including removing private material. Add budgets of 3 for local and 2 for remote to defeat the common route. Walking through a case cannot prove runtime behavior.

### Write a model

Each situation lists initially true facts. A missing fact is treated as false. A goal lists facts required together. A design names permitted operations. Operations may require facts (`needs`), forbid them (`excludes`), set facts (`adds`) and clear facts (`removes`). Test requirements before applying effects. Give each operation a nonnegative integer cost in one shared unit, default 1. Optional budgets must cover every situation. Use 0 through 1,000,000. Never assume two steps agree on the meaning of a fact without checking their actual interface.

Supply 2–6 designs, 1–6 situations and up to 24 named operations. Each list accepts up to 32 distinct strings, each at most 120 characters. Input is a UTF-8 JSON object up to 65,536 characters. Only operations referenced by designs participate. No commands from the model execute.

### Interpret the result

`journeys` holds a least-cost path per design and situation, breaking ties by length and then name order. A null design pools operations. A null situation requires one fixed path across all situations. Replay exposes the first failed prerequisite, conflict, cost overrun or final shortfall. A combination uses steps no one supplied design contains together.

`portfolio` finds the fewest fixed routes that together cover all individually reachable situations. It checks common paths for subsets and partitions the reachable cases. `small_build` additionally enumerates operation sets in increasing size, up to eight pooled operations. It takes the first minimum set in name order and minimizes routes inside that set. Neither count estimates engineering effort. Compare the actual burdens and make the investment decision yourself. A routing requirement needs evidence that someone can distinguish the cases.

Each search retains cost and step alternatives per state, bounded to 32 actions and 4,096 admitted search labels. A limit without a solution is inconclusive. Even an exhaustive failure applies only to this model. One repeatable sequence may work in several cases without the agent knowing which case it faces. Different routes cannot safely assume that knowledge.

## What changed in Sensemaking

At 733c5bf, a competing prototype rehearsed a new design exercise under different installation profiles. A proposed cross-tree route was available from source but absent in the smaller installation. We moved the actual exchange into the entrypoint distribution. An independent reader found it in a custom installation and exposed the need to separate the send-only material and private acceptance case. Both are now explicit.

For the second round a fresh agent received only the challenge and boarding models. Its first implementation minimized operations and summed case costs. The host independently specified a shared-route counterexample before revealing the incumbent. The successor then built a competing partition search, corrected its treatment of removed facts and distinguished operations from routes. This changed the shipped command. We kept separate costs because no frequency distribution was given.

The portable exchange can invent a missing operation. The search can expose combinations and failures that a designer overlooked. Use the exchange first if the real obstacle is absent from the model. Use the search first if several concrete mechanisms are already available. These are agent trials and illustrative models. Independent user adoption, time savings and superiority over ordinary design work remain open.

## When the existing operations cannot solve the job

### Change where the work happens

A disconnected designer cannot run the repository's comparison tool. Even the pooled design cannot accomplish the job in that setting. Instead of giving the designer repository access, produce a task earlier, transfer only permitted material and let the designer invent a response independently.

Run from the repository root.

```bash
lab=docs/normal-use/design-lab
sensemaking-skills semantic design-lab --model "$lab/offline.json" \
  --situation "disconnected successor" --prepare maintainer \
  --carry "operating rules" --carry "answer-free case"
```

The proposed architecture has a producer, a transfer and a recipient. The search finds the smallest permitted bundle by item count and reruns the recipient without each item. It keeps stage budgets separate. It assumes intact transfer at no cost. Carry only artifacts that can actually travel. A credential, permission, person's presence or claim of acceptance cannot simply be copied. A cross-design dependency is still a hypothesis. The search does not create files, assess feasibility of transport or enforce access controls.

### Create a case neither designer supplied

Both original boarding designs work in the normal situation. Ask which loss distinguishes them. The host can inspect the baseline and altered attempts. Only send the second command's output and [the task rules](exchange/brief.txt) after inspecting them for private or leading details.

```bash
sensemaking-skills semantic design-lab --model "$lab/boarding.json" \
  --situation normal --remove phone --remove network
sensemaking-skills semantic design-lab --model "$lab/boarding.json" \
  --situation normal --remove phone --remove network --brief-only
```

The search removes the fewest eligible facts that separate designs that worked initially. It tests up to six named facts, breaking ties by name. The chosen case loses the network but keeps a working phone. The brief omits solutions and outcomes. The CLI cannot guarantee that the facts themselves reveal nothing.

A fresh recipient given only that case and the rules built [an identity-bound prototype](exchange/bound.py) before seeing the source. It rejected a missing identity link. That link was absent from the brief, so the prototype depended on a new upstream capability. After reveal, the recipient built [a competing possession-based prototype](exchange/bearer.py). Run both scripts with Python. The latter admits a copied code presented first and denies its owner. These are simulated counterexamples with illustrative times. Neither meets the full named-passenger requirement on the supplied facts. A live demonstration of a handoff does not establish that both artifacts are always necessary.

The product decision is to separate finding a booking from establishing who may use it. Keep the original model as a reproduction of the weaker boarding goal. For the stronger goal, change the evidence available at booking or route ambiguous cases to an independently equipped reviewer. If neither is available, leave the case unresolved. A different click sequence cannot distinguish identical observations.

### Derive a candidate operation from demonstrations

```bash
sensemaking-skills semantic design-lab --infer-operation --model "$lab/exchange/observations.json"
sensemaking-skills semantic design-lab --infer-operation --model "$lab/exchange/collision.json"
```

Give the effect and two lists of starting states. Each state lists all true facts using a common vocabulary. Include 1–64 examples per outcome and up to ten distinct facts in total. Keep the effect out of the inputs. Failure can mean a rejected attempt or a desired rejection. Keep observations and policies separate in each exercise.

The first input yields two rival guards. Each includes only conditions necessary to distinguish the supplied examples within that rule. Absence can be a condition. The proposed probe changes one fact in the first success to split the predictions as evenly as possible. Prediction indices start at zero. Check that the trial is physically possible. Exercise it outside the model and append the observed outcome before running again. Rules describe a possible enabling condition, not how to implement the effect. There may be unobserved causes, stricter rules or missing outcomes. No rule is installed automatically.

The second example encodes the desired decisions for a genuine holder and a different person with the same visible evidence. The lab returns the conflicting row indices. When the rows differ but no conjunction fits, try a different hypothesis class or split the activity into phases. Do not manufacture a feature to force separation.

### Exercise on Sensemaking itself

[The replay exercise](replay_probe.py) uses the actual decision-replay API. Build a separate external index for each of 313c1c8, 3d47419 and b4c6262 following the [CLI instructions](../../cli-reference.md#replay-an-interrupted-decision). Name each database after its seven-character prefix with extension .db. Run `PYTHONPATH=src python docs/normal-use/design-lab/replay_probe.py INDEX_DIRECTORY`.

The first two observed cases left a change in roadmap and a replaced input equally plausible. The generated probe held the roadmap fixed at 3d47419 with the replaced input still present. Reassessment still fired. The comparison from 313c1c8 to b4c6262 changed the roadmap without firing. Preserve the distinction in the handoff and avoid widening the warning to every roadmap change. This identifies a pattern in the selected cases. Replaced alternatives and replaced governing inputs can have different consequences.
