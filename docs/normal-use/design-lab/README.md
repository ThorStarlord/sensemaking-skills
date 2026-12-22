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
