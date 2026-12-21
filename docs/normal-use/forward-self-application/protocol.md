# Forward self-application: protocol

Written and committed before any run. Subject revision: `ae6f330b`.
Commissioned by the owner on 2026-12-21 with ordinary decisions delegated.

## Question

Does an agent using the Forward Skills, or the Skills plus accumulated records,
produce a more useful development direction for this product than the same agent
working from the source alone? What does the exercise reveal that is worth building?

## Conditions

All arms use the same model (Sonnet 5.6), objective, output contract, tools and
cost cap. Each arm is a separate headless session in its own directory, without
user memory, user Skills or access to the real checkout.

| Arm | Can read | Working method |
| --- | --- | --- |
| A baseline | Product source, tests, user docs, ADRs, product strategy, owner statements | Its own. `skills/` is described as product source |
| B Skills | Same as A | Installed Skill set, starting at `using-sensemaking` |
| C Skills and continuity | Whole repository except local agent instructions | As B, told that prior records exist and may be wrong |
| D integrated | Whole repository, local instructions, built index, semantic CLI | As C, plus Adaptive selection |

A and B do not see: Forward views, owner brief, `STATUS.md`, roadmaps,
`docs/normal-use`, explorations, campaigns, research, candidate, archive,
`artifacts`, `experiments`, or `.sensemaking` other than the owner commitment record.

## Output

`FORWARD.md`, at most 1,800 words, identical headings, no mention of method.
`PROCESS.md` records the method separately and is withheld from reviewers.

## Evaluation

Blinded reviewers get the reports under random labels plus a source snapshot.
They check decisive claims against source, then score 0 to 4 on: owner intent,
explanatory understanding, generativity, product design, architecture, roadmap
actionability, uncertainty handling, and factual accuracy. They name what each
report found that the others missed, and what is false.
They also give one overall ranking.

## Decision rules fixed in advance

- With at most two runs per arm, results are descriptive. No arm is declared
  better unless its lowest score beats the other arm's highest score for every
  reviewer. Even then the claim is limited to this repository and model.
- The increment to build must be reproduced against current source by the
  maintainer, change what a user or agent can do, be exercised through ordinary
  use, and fit one PR. More methodology prose does not qualify by itself. This
  is the guard against self-application validating itself.
- Changes to product identity are returned to the owner as proposals.
- A negative or null result is reported with the same prominence.

## Budget and stops

At most 8 arm runs and 3 reviews. Per-run cost cap: 3 USD at list price. Stop
adding runs when plan usage passes 60 percent of the five-hour window.

## Known limits

The baseline can read Skill text because Skills are the product, so the A/B
contrast measures installation and invocation, not exposure. ADRs and product
strategy carry earlier conclusions into every arm. Reviewers share a vendor with
the authors. The person designing the exercise is also an agent working on the product.
