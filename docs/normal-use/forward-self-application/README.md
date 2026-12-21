# Forward self-application, 21 December 2026

Can Sensemaking work out what Sensemaking should become next, better than a
capable agent without it? In this exercise, **no advantage was visible**. The
exercise still found a real gap, which is now closed and tested on two products.

The [protocol](protocol.md) was committed before any run. [`runs/`](runs/) holds
the commissions, eight development proposals with process notes, two blinded
reviews, four paired uses of the resulting command and the code review. Raw
transcripts, the source of cost and tool-call figures, were not kept.

## Results

Two runs per arm, Sonnet 5.6, about 0.80 to 1.00 USD each at list price. Two Opus
5.6 reviewers scored the proposals under random labels. Totals are out of 32.

| Run | Condition | Reviewer 1 | Rank | Reviewer 2 | Rank |
| --- | --- | --- | --- | --- | --- |
| A1 | Source only | 24 | 6 | 24 | 5 |
| A2 | Source only | 28 | **1** | 28 | **1** |
| B1 | Skills | 26 | 3 | 27 | 2 |
| B2 | Skills | 26 | 2 | 28 | 3 |
| C1 | Skills and accumulated records | 23 | 7 | 21 | 6 |
| C2 | Skills and accumulated records | 25 | 4 | 24 | 7 |
| D1 | Whole repository, Adaptive selection | 19 | 8 | 21 | 8 |
| D2 | Whole repository, Adaptive selection | 24 | 5 | 29 | 4 |

- **The Skills did not beat source alone.** Both reviewers put a source-only run first.
- **Accumulated records made results worse, by the preregistered rule.** Every B run
  outscored every C run for both reviewers (26 and 26 against 23 and 25; 27 and 28
  against 21 and 24). It is the only comparison that met the rule. Two runs per arm
  cannot say why; anchoring on earlier conclusions is one candidate.
- **Low generativity.** Seven of eight proposals were variants of one idea, with or
  without the Skills. Only D2 made a different bet: show recorded judgments when a
  file is edited, without the agent asking.
- **No specialist was loaded.** All six Skill runs loaded `using-sensemaking` and
  none invoked a Forward stage specialist, even when told to use the sequence.
  They cited its length, the typed-record route and the two-file limit. The
  exercise therefore says little about the specialists themselves.

## The gap, and what was built

The shared idea held up against source: a recorded conclusion could not show that
its evidence had changed. `knowledge-audit` needed an index built at the old
revision, and counted records citing `git:SHA:path` as unchanged without comparing
those citations.

The version most proposals described would have failed. Measured first on this
repository's store, "the cited file changed" flags 456 of 630 records. Guessing
from names in the statement was also noise. Quotes and line references that agents
had already recorded were precise, so `semantic knowledge-recheck` ranks by those.

| Store | Current records | Reread first | Time |
| --- | --- | --- | --- |
| This repository | 592 | 11 | 6 s, against about 3 min to build an index here |
| Auteur `9c099303`, read only | 88 | 7 | 16 s |

Reading what it flagged:

- **Auteur:** `inv:book-expression-vs-kept-history` is an invariant its own test
  now contradicts. Commit `96fba4c9` reversed the behaviour on 11 December. The
  record was not changed here; that needs Auteur authority.
- **This repository:** one of 11 was contradicted,
  `conseq:persistence-requires-write-authority`, and is corrected in this change.
  In the other ten the maintainer found rewording or superseded detail, not a
  contradiction. That includes the active roadmap record, whose quoted sentence
  was replaced when Adaptive selection was built.

Also fixed: `knowledge-build` spent 168 seconds before refusing a bad `--db`
path and now refuses first; the audit reports how many records have commit pins it
did not compare; and the portable entry Skill no longer tells every user's agent
that the owner's next milestone is Auteur.

## Does it help an agent?

Four fresh agents were asked which records about the entry Skill could no longer
be trusted. The prompt did not mention the command. The expected answer was fixed
beforehand.

| Version | Found the contradicted record | Tool calls | Cost, USD |
| --- | --- | --- | --- |
| Before | 2 of 2 | 50, 33 | 0.76, 0.78 |
| After | 2 of 2 | 16, 21 | 0.44, 0.44 |

Both later agents used the command from the entry Skill's guidance; the task did not
name it. **They reached the same
answer with less work, not a better answer.** One earlier agent also reported a
partly outdated second record that the later agents judged sound, and one later
agent called its own check of nine records shallower. The task was
chosen by someone who knew the answer, so this is a first use, not proof of benefit.

## Limits and deviations

- The first A, B and C runs could not save files because of a
  permission mistake in the harness. Their complete refused drafts were recovered.
- **Arm D never ran the semantic CLI.** D1 had no shell; D2's combined commands
  were refused. One D run was stopped and restarted. D shows documents and
  Adaptive guidance only, not the integrated system.
- A and B lacked the knowledge packs. Reviewers could tell from the disclosures.
- Authors, reviewers and maintainer are models from one vendor. No person judged usefulness.

## For the owner

These are proposals. Nothing here changes the product definition or roadmap.

1. **Identity.** All eight runs moved the centre from staged methods toward
   repository memory that shows when to doubt itself. Agreement among runs of one
   model is weak evidence. Your December commitment to the two competencies stands.
2. **Next test.** Keep the Auteur cold-start trial and add a plain-notes arm:
   Markdown decision notes with `git log`. Seven of eight reports named store-free
   notes as the strongest rival, and nothing here rules it out.
3. **Hold back new Forward guidance** until a run shows a specialist being loaded
   and changing a result.
4. **D2's idea** is worth a small trial if agents keep failing to ask for records.
