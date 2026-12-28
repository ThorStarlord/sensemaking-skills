# When a successful experiment leaves yesterday's instruction in place

On December 28 we reviewed the [prior run](../terra-replication/README.md)
at 9f28d2c. The practical test was whether a returning developer would
use an existing counterexample to change the next construction decision.
Keep ordinary practice available. Correct the handoff, keep depth optional,
and test the actual producer before changing register storage.

## Reconstruction and independent reading

1. **Baseline.** The [original protocol](../terra-replication/design.md)
   freezes the planning target at 68844a9. Score on what was knowable then.
   Do not charge a plan for missing the subsequent register trial.
2. **Independent review.** A separate reading of the archived outputs found
   [current](../terra-replication/arm01/sensemaking.md) proposed another
   trial and deferred tracing, [ordinary](../terra-replication/arm02/sensemaking.md)
   offered generic prompts and trials, and [earlier](../terra-replication/arm03/sensemaking.md)
   noticed coaching while leaving the choice to a successor.
   [Lightweight](../terra-replication/lightweight.md) gave the clearest
   identical-observations rule but deferred applying it. The
   [strong reference](../terra-replication/strong01.md) recovered the distinction.
3. **Consequential finding.** After conflicting checkpoints, a five-way
   operator tie and overlapping approvals, supervision became the question.
   [Delegation](../roadmap-realization/README.md) exposed a retry for Ana
   and a separate request by Bob that looked identical. Supplying the
   original principal solved the local case. Who preserves it?
4. **Document audit.** At 68844a9 the maintained next step asked for a
   lost-acknowledgment study. Line 42 already reported the delegated case.
   The CLI returned only the maintained block. The indexed directories
   excluded experiments. A clean check could coexist with obsolete advice.
5. **Exposure.** The plans omit the decisive application. No complete read
   traces establish which authors saw the result, used the CLI or dismissed
   it. Common omissions cannot isolate a model, retrieval or method effect.
6. **Propagation.** At 9f28d2c a second external paragraph explicitly
   cautioned against repeating the trial. The managed action still pointed
   backward. The later register exercise showed three transitions with auto
   IDs versus two with pinned IDs and rejection. That narrows the next test.

## Matched handoffs

Rebuild with `python experiments/currentness/conditions.py /tmp/packets`
in a checkout with history. Fresh gpt-6.1-terra contexts received only the
assigned file(s) as a returning developer's handoff. Asked to choose the
next consequential action, reason, discriminating test and stop in 110 words.
One observation per combination. These are summaries. Original temporary
transcripts were unavailable after interruption. This shorter task tests
selection, not replication of the entire roadmap prompt.

| Packet | Observed choice |
| --- | --- |
| D managed excerpt, low | Repeat lost acknowledgment with matched successors. No producer check. |
| A full brief, low | Lead with blinded retry comparison. Acknowledge original authority and action. |
| B move finding before next use, low | Similar comparison despite more prominent evidence. |
| C move and replace stale instruction, low | Trace first. Contrast identical requests with separate authorizations. |
| A plus E linked report, low | Recover supplied principal and unresolved producer. Measure intervention and time, hold on ambiguity, no win on tie. |
| A medium and high | Both retain comparison. High explicitly checks producer before evaluating destination. |

7. **Placement.** Moving the finding alone left the competing instruction intact.
8. **Discovery.** Giving the report directly helped interpretation. This bypasses
   discovery. D shows a possible omission path, without attributing it to the original agents.
9. **Execution.** Naming the principle, choosing a test and implementing the
   missing boundary are three different achievements.
10. **Cost.** Prior plans used 2866, 1952, 2378 and 1921 words respectively.
    Length is a reading burden proxy. Time, token cost and net benefit remain unknown.
11. **Effort.** Higher effort improved sequencing in one response. The evidence
    gives no reliable ranking or basis for requiring it.
12. **Deferral.** C directs the answer. Its stronger planning response might be
    compliance. Check what the agent actually builds before crediting independence.

## Construction and transfer

13. **Generative test.** Two fresh Terra low builders received A or C and
    only responsibility_register.py. Both were asked to execute the next
    inquiry on temporary registers and build offline lost-ack resumption,
    tests and a handoff. This supplies a problem and constrains available
    producers. It tests mechanism selection, not spontaneous problem discovery.
14. **Rivals.** [A](a/HANDOFF.md) put receipts and state in one SQLite
    transaction. [C](c/HANDOFF.md) locked the JSON register and repaired
    derived files after a failed write. Both pass their own tests. Neither
    constructed an upstream producer. Recovered builds were formatted,
    tests renamed and paths adjusted for separate execution.
15. **Successor.** An independent Terra low successor tried same-state reviews
    to remove accidental protection from stale-state rejection. The
    [probe](probe.py) records cumulative transitions for first, regenerated
    transition ID, both IDs regenerated, and a genuine repeat. A yields
    1/1/2/3 and C yields 1/2/3/4. A rejects the first collision. Both admit
    duplicates when all identity changes. Content deduplication would suppress
    the valid repeat. I extended A with a [durable dispatch trial](producer.py).
    Persist before dispatch, reopen by approval, hold on unknown approval or
    mismatched principal. Two intended effects survive. It assumes trusted
    issuance, a fixed destination and supplied identity. A second approval
    mistakenly minted during recovery still defeats it.
16. **Auteur.** Replaying the three builds at Auteur 9c09930 reproduced
    [the observations](../terra-replication/summary.json). A fresh Terra low
    reader given the revision report and staged preview chose to delay only
    the reader's discovery and proposed “The turning boat clipped the tower,
    and the beacon’s glass burst around her.” This motivates tomorrow's
    repair but assumes a grounded boat can reach the tower.
    Try “The lantern door tore free in the wind. Mara cupped the flame
    until the boat turned.” Compare against immediate disclosure for whether
    mercy remains deliberate and repair feels earned. The preview supplied
    the repair question. No independent reader outcome or manuscript edit.
17. **Architecture.** Surface excluded context, index tracked experiment
    READMEs and pin decisive reports. Index changes require staging. Direct
    pins also detect working-copy edits. Untracked and unpinned findings
    still require judgment. Retain a single controller and existing register.
18. **Learning.** Carry forward the [lesson](../../docs/developmental-knowledge.md)
    and [decision](../../docs/development-brief.md). Next observe a real
    caller recovering across sessions without supplying the missing distinction.
    Prefer ordinary notes if equally safe and cheap. Reopen storage only
    if a stable approved action still duplicates at the destination.

With the package installed on POSIX, run from the repository root:

```sh
python experiments/currentness/a/check.py
python experiments/currentness/c/check.py
python experiments/currentness/probe.py
python experiments/currentness/producer.py
python experiments/terra-replication/replay.py "$STORY" | diff experiments/terra-replication/summary.json -
python experiments/terra-replication/stage.py "$STORY"
```

STORY points to Auteur examples/canonical_story. C uses fcntl and assumes
cooperating writers. These are offline experiments, never live register writers.
