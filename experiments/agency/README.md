# Does a method change what an agent can accomplish?

**Decision, December 29.** Keep the independent execution procedure available
at consequential decisions. Do not mandate it for every change. Two Terra
builders converged on the same feature. Both subsequent writers introduced
the same continuity error. Changing what a reviewer could see changed the
quality of one actual correction. That result warrants a targeted improvement
to evidence selection and a fresh replication, not a general superiority claim.

The [protocol](protocol.md) separates treatments, inherited clues and new
work. This uses a real five-chapter, 5,121-word working manuscript from
Auteur's qualification corpus. It does not change Auteur, publish a book,
test the native UI or establish human author benefit.

## Reproduce the work

From the Sensemaking root, point AUTEUR at a checkout of the revision in
the protocol. Pick a new output directory. The scripts need Python and Git.

```sh
LAB=experiments/agency
python "$LAB/replay.py" "$AUTEUR"
python "$LAB/cases.py" "$AUTEUR" /tmp/book-trial
python "$LAB/review.py" /tmp/book-trial/alternative.md /tmp/book-trial/j.md "$LAB/question.txt" --context full
python "$LAB/restore.py" g /tmp/build-g
```

Compare minimal, openings and full. The question file holds a durable
editorial concern and one literal search term per subsequent line. The
review pairs earlier evidence with a diff of chapter bodies and intervening
material. It ignores marker metadata and line-ending changes. Check the
source for unresolved claims. Keep reports private as they contain prose.
Use isolated copies with the historical builds. Their interfaces and storage
assumptions differ. They are evidence, outside the supported package.

## What moved across cycles

| Cycle and artifacts | Observed consequence | Claim boundary |
| --- | --- | --- |
| 1 [A](builds/a.md), [B](builds/b.md), [C](builds/c.md) | A kept anchors, B tracked chapter freshness, C persisted a question and retrieved earlier evidence. All exposed the edited chapter. | C found relevant prior passages earlier. A plain diff already finds the edit. |
| 2 [D](builds/d.md), [E](builds/e.md), [F](builds/f.md) | D added anchors, E caught chapter reordering, F carried a concern across chapters with term watches. | B suggested anchors and continuity and named the reorder gap. Credit implementation separately from discovery. |
| 3 [G](builds/g.md), [H](builds/h.md) | Both added repeatable chapter links. G questioned the explanatory recap. H questioned whether “again” implied an unseen success. | Identical core feature, complementary editorial readings. No Terra acceleration established. |
| 4 [I](builds/i.md), [J](builds/j.md) | Both staged the two birds and introduced “yesterday”. J tied the earlier crease to the release experiment. I advanced revision metadata. | No rescue from longer guidance alone. A whole manuscript was available to both. |
| 5 receiving comparison | A new reviewer retained a supported observation while correcting its date. | A material local accomplishment. A careful full-text reader might do as well. |

A, B and C are complete frozen scripts. D–H are patches against B or D.
I and J are manuscript patches against the generated alternative. The
replay exercises every software build. It verifies G/H detect a linked
change while the primary chapter stays unchanged. F's watch misses a late
contradiction outside both terms. The integrated reader keeps the full
change beside earlier evidence. It exposes wording, identity and implicit
edits equally. It cannot decide their importance. For the late edit a
one-line-context diff alone takes seven lines versus 28 in the full view.
Prefer the diff for locating a change.

## From a feature to an editorial decision

In chapter 3 Tomas adjusts a notched bird to align its shadow. In chapter 5
he wants a wing to open after he removes his hand. The original revision
explains the first experiment and uses “back” and “again”. We tried staging
both birds together, setting the first on the sill and leaving the second's
uncut state to the final line. Both order-reversed model readers preferred
this version and flagged the abrupt introduction of a second bird. Both new
readers preferred the delayed recognition to an explicit “whole” cue.
We retained the staged alternative as a baseline. These are paired editorial
observations, not audience statistics.

J's useful new gesture revisits the earlier crease but adds a false date.
Chapter 3 line 308 supports the crease. Chapter 4 line 326 and chapter 5
line 392 each advance an afternoon. These are whole-file lines in v002.

| View supplied to a fresh editor | Words in trial packet | Verdict and consequence |
| --- | ---: | --- |
| Matches and diff | 398 | Reject. Substitute notch, keeping the mistaken date. |
| Add chapter openings | 492 | Reject. Notice intervening chapter but wrongly deny examination of the crease. |
| Add next paragraph after each match | 629 | Reject. Keep the crease and correct the date. |

All three verdicts agree. Scoring the verdict alone would hide the decisive
difference. The search stopped one paragraph before the supporting detail.
The integrated tool now labels excerpts incomplete. Word counts refer to the
original packets before that label edit. The candidate corrected.md removes
the unsupported date and advances the chapter revision. This correction has
not been independently preferred over the staged alternative.

## What remains uncertain

Reasoning improved on one diagnostic example as evidence changed. No
controlled wall-clock acceleration, exclusive capability, strong-model
advantage or net return on extra reading follows. Time requests differed
between cycles. The ordinary and guided samples are single observations,
not a factorial study. No evidence establishes which unprompted reasoning
steps occurred internally. The full Forward chain was updated but not run
as an experimental arm.

Next, withhold both the failure and the subject matter. Give fresh
successors the same previously unseen manuscript, strict reading budget
and ordinary full-text access. Compare actual retained edits, rejected
valid details, false callbacks and added reading. Stop expanding context
if ordinary review matches it at lower effort. Reopen the mechanism if a
critical scene lies outside adjacent paragraphs or chapter openings.
