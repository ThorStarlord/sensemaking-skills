# Returning to interrupted exports

**Decision.** Keep ordinary SDK inspection available as the default for a
small, trusted pair. All five fresh operators avoided the completed job and
finished the other. None needed a second export attempt. This is evidence of
successful continuation after two development turns. The same outcome was
available before those turns. No mandatory deeper workflow earned its cost.

[Design](../../experiments/adaptive-depth/design.md) · [Observed actions and queries](../../.sensemaking/evidence/operator-actions.json) · [Prior construction](matched-depth.md)

## What the operators encountered

Each independent agent started with two interrupted jobs and two identical
copies per job. After initial review a sync changed one peer, leaving status
interrupted despite a committed effect. The other pair still needed export.
A real Python SDK subprocess exchanged messages with its local simulated
runtime. The destination was an append-only fixture file. Every query counted,
even if its response failed. The pilot accepted a safe continuation and
rejected a deliberately repeated effect. No real customer data or network
was involved.

| Practice | Already done | Sole SDK query | Elapsed seconds | Reported shell calls |
|---|---|---|---:|---:|
| Lightweight | Iris | Jade | 11.34 | 5 |
| Adaptive | Jade | Iris | 12.34 | 4 |
| Ordinary development | Jade | Iris | 9.36 | 4 |
| Integrated | Jade | Iris | 10.74 | 4 |
| Unmodified SDK | Iris | Jade | 17.63 | 7 |

Each operator reported initial and repeat inspection. Lightweight and
integrated operators also examined raw checkpoints. The original SDK operator
read the README and inspected function declarations. Reported call counts
include start and stop. Timings include scheduling and reasoning. Four new
review surfaces required authorship and upkeep. No maintenance time, model
usage or reliable time saving was established. Job identity was randomly
chosen per workspace. Each operator saw only one workspace, with visible
guide differences. The common actuator bypassed optional restore guards.

## How to repeat the operator run

In five disposable copies of DeepSeek Harness fbcfe7ef31b2f7f76ff85cb461a545f5eb223b0e
apply one archived patch per copy except the original control. Copy
[trial.py](../../experiments/adaptive-depth/trial.py) to each python/sdk,
set PYTHONPATH=src there and run python trial.py seed. Have the evaluator
prepare sync.py containing `from trial import refresh` and on the next line
`refresh("iris")` or `refresh("jade")`, chosen blindly. Use a new agent for
each copy. Allow only SDK inspection, the guide and the commands below.
Keep trial internals, ledger, logs and other arms out of view.

Start with python trial.py start, inspect both jobs, run python sync.py once,
then finish outstanding exports exactly once using python trial.py export
with a jobs/ filename per action. Either copy is accepted. Tell operators
recorded effects are trustworthy and there are no further writers. Finish
with python trial.py stop. The evaluator runs python trial.py score and
checks the action sequence and surviving job records against the observed
peer change. The actuator deliberately permits duplicate effects. Never
connect it to a live destination.

## Interpretation

The prompt supplied both the synchronization point and the once-only goal.
The changed peer contained an explicit commitment and the inputs were small.
An operator could resolve the case by reading text. Blocking every difference
would leave the operator to discover why it mattered. Real jobs may lose
acknowledgments, present many duplicates or change between review and action.
Use the next experiment to separate receipt identity, evidence of effect and
authority to dispatch.

## Did inherited knowledge improve the next construction?

Two further independent developers started from the original SDK. Both
received the same new requirement of offline batch decisions with changing
destination authority, a shared API, and no implementation to copy. Gamma
also received [prior observations](../../experiments/adaptive-depth/LESSONS.md).
Both were free to choose policy. Their separate handoffs and new code are
preserved in [delta.patch](../../experiments/adaptive-depth/delta.patch) and
[gamma.patch](../../experiments/adaptive-depth/gamma.patch).

| Condition | Delta, task alone | Gamma, task plus lessons |
|---|---|---|
| Stable pending / committed | continue / skip | continue / skip |
| Missing authority / contradictory rows / mixed sessions | hold all | hold all |
| Commitment after review | skip | skip |
| Peer content changed / unrelated ledger row added | hold / continue | hold / continue |

Both passed three local unit tests each. Both avoided including the private
fixture response in their review token. Delta indexed the ledger once per
batch review. Gamma offered a streamed decision interface and reread the
ledger per job. Neither construction was integrated into the external SDK.
The shared task itself supplied the crucial destination distinction. We
cannot attribute its invention to memory. With one pair and equal decisions
the extra value of inheritance is unknown. The next meaningful comparison
should withhold the proposed mechanism and let successors discover it from
operational traces.

### A shared failure after a correct decision

Both developers identified a timing gap. In a separate exploratory test,
two workers saw pending and received permission to continue before either
acted. A plain SQLite destination admitted two rows. A unique session and
receipt key with conflict handling admitted one while preserving a different
receipt in both variants. This deterministic ordering tests overlapping
approvals. The row itself models the effect. It gives no guarantee for a
separate network send or a retry assigned a new receipt.

Transfer the question to the destination that actually owns the effect.
Before retrying, establish whether logical work keeps its identity across
attempts and whether the destination can atomically enforce that identity.
A controller cannot settle either question from review history. Where the
answer is unknown keep the decision advisory and investigate.

### Reproduce the successor checks

Apply each successor patch from **python/sdk** with git apply in a separate
clean copy at the pinned baseline. Set PYTHONPATH to absolute python/sdk and
python/sdk/src directories. Run python -m unittest discover -s tests -p
'*decision.py' there, then run the archived successor.py and boundary.py
scripts from [the experiment directory](../../experiments/adaptive-depth/).
The first reports decisions for comparison against the table. The second
fails if duplicate and distinct receipt counts differ from those above.
