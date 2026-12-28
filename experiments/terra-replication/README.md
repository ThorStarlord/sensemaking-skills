# Terra low replication and continuation

**Decision.** Keep depth optional. For the next real decision use ordinary
work first, then consult the linked experiment that could overturn it.
Do not require the full chain or repeat the generic receipt exercise. The
frozen procedure and reconstruction limits are in [design](design.md).

| Fresh Terra run | Sensemaking words | Auteur words | What reached an operator |
|---|---:|---:|---|
| [Current Forward](arm01/sensemaking.md) | 2866 | 1293 | Scene inventory with source hashes and metadata |
| [Ordinary](arm02/sensemaking.md) | 1952 | 791 | Literal excerpt search with hashes |
| [Previous Forward](arm03/sensemaking.md) | 2378 | 1239 | Literal scene search with YAML diagnostics |
| [Depth guide only](lightweight.md) | 1921 | — | Planning control only |

Each primary arm used gpt-6.1-terra at low effort with fresh conversation
context. For Auteur the common goal was consequential revision across a
book, followed by an independently selected offline CLI over canonical_story.
The three builds are preserved separately. Initial replay adjustments included formatting, test entry
names and a path containment guard on arm03 (see design.md for subsequent review corrections).
There was no historical controller change. Loading the entrypoint does not
prove the changed references were used. Tool budgets and reference exposure
were not controlled. The target contains its own guidance. Reviewers could
infer treatment from the reports. No formal Forward ratification.

## What changed the next decision

A separate critic preferred 01's explicit choice between clarification and
automatic retry. 03 offered a useful trigger for reconsidering architecture.
02 independently proposed a consequential return. All three overlooked
the latest finding in the [preceding trial](../roadmap-realization/README.md).
A fresh uncoached successor given 01 and the live brief recovered that
finding. Its [producer trace](successor/HANDOFF.md) explains why SDK
receipts alone leave action authority unknown. The inspector always holds.
It cannot establish operational benefit.

We therefore exercised an actual local effect in the shipped responsibility
register. [Retry](retry.py) submits, loses the acknowledgment, resubmits
and makes a distinct intentional transition. Allocated IDs yield three
transitions. Reusing TR-901 rejects the duplicate without changing the
register and TR-902 succeeds. Prefer an explicit stable ID for this bounded
case. After a collision compare the stored intent before proceeding.
Rejection does not prove prior success. Concurrent writers, delegation,
partial projection failure and remote delivery remain open.

## Auteur

A separate reviewer preferred [03's creative alternative](arm03/auteur.md)
and [02's protection of ambiguity](arm02/auteur.md). Neither search
preserved the changed path when the ledger became implicit. The first
ordinary invocation also required an extra term. For the comparison both
searches received ledger. The current inventory retained the path but
could not interpret the edit. See the [five observations](summary.json)
per build. Each returned to baseline without editing any story file.

A fresh Terra successor received the two searches and the observed miss.
Its [comparison](revision/README.md) recovers the omitted passage. It
queued six later files for both a minor wording change and a reversal.
This motivated [a tailored staging preview](stage.py) that puts the
earlier setup, two alternatives, original, refusal and next morning together.
Changing when Mara learns the truth alters her choice. Changing when the
reader learns it can preserve conscious mercy. A fresh agent reader chose
the second option and criticized the mechanical flashback and unexplained
repair. We revised the reveal around the spent match and retained repair as
a question. No human preference, accepted rewrite or general literary
judgment follows. The preview is specific to this example and hashes five
normalized passages. Check against the prior fingerprint before relying on it.

## Transfer and limits

We transferred the identity question to OhMyGame. Reusing the same callback
after cleanup and invoking the old disposer again removed the new snapshot.
[The disposable correction](cleanup.patch) makes each disposer single-use.
An unassisted agent raised overlapping registrations instead. Promotion of
a second callback would change the existing first-wins behavior, so we did
not adopt it. The test exercises a module, not a running game. Neither
external repository was modified.

This is a short sequence of builds and returns. It does not establish
longitudinal advantage, learned independence, a model ranking or a causal
effect of Forward. Continue only on actual receiving evidence. For the
next author trial compare time to identify the moral consequence and
whether the author retains or revises the choice after reading later
scenes. If the ordinary review is equally useful, keep it.

## Reproduction

Use a trusted local checkout, installed Sensemaking, Python 3.11+, PyYAML
and Node 24. Run these commands from this directory. Use only local copies
of the public fixtures. CLI reports can contain manuscript text.

```sh
for d in . arm01 arm02 arm03 revision successor; do (cd "$d" && python -m unittest check); done
python retry.py
python replay.py "$STORY" > /tmp/terra-summary.json
diff summary.json /tmp/terra-summary.json
python stage.py "$STORY"
python stage.py "$STORY" --check "$PREVIOUS_FINGERPRINT"
node transfer.mjs "$GAME/packages/game-sdk/src/playtest.ts"
```

STORY is Auteur's examples/canonical_story. GAME is the OhMyGame root.
The final command is expected to fail on the pinned original. Copy the
TypeScript file into the same relative path under a temporary directory,
apply cleanup.patch there with patch -p1, then rerun on the copy.
