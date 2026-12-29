# Which work should a returning developer finish?

**Decision, 29 December 2026.** Keep ordinary inspection as the default. Retain Frontier for optional use and freeze expansion. All three approaches produced useful counterexamples. None demonstrated superior developer outcomes. The highest-value next investment is recovering the intended decision at a real interrupted Sensemaking campaign, before building more retry infrastructure.

[Protocol](protocol.md) · [Active roadmap](../../docs/forward/development-roadmap.md) · [Next decision](../../docs/adaptive-stage-selection.md)

## What changed in each independent line of work

| Guidance and patch prefix | Cycle 1 | Fresh successor | Second fresh successor |
|---|---|---|---|
| Ordinary x7 | A SQLite order key separated retries from independent purchases when the row was the effect. | Switched to the actual Campaign service. An interrupted close accepted a new rationale under prepared evidence. | Exercised the Click callback. A new terminal outcome reused the default ID. Warn about prepared evidence even under another ID. |
| Forward k4 | Compared a queued approval with a stored transition before retrying. | Withdrew the transition-only match after an unexecuted action appeared successful. Compared the action receipt and opened both files read-only. | Restoring a prior database made a completed action resemble pending work. An independent acknowledgment changed the advice to investigate destination identity. |
| Forward plus Frontier w2 | Paired reordered manuscript revisions with text changes. Ordinary diff already exposed the revision bump. | Changed direction to depositing a complete local copy once per action using hard links. | A stable ID could preserve changed text. A separately retained digest rejected that substitution and allowed inspection after source removal. Ordinary checksums worked too. |

The methods diverged in what they chose to build. A comparison of outcomes across different tasks cannot isolate a method effect. The two guided arms were directed to the Forward projections and Stage 5 authoring reference. Only w2 was directed to the additional frontier reference. These are bounded applications, with no independent audit of every instruction read or complete rerun of all upstream stages. Each successor received its own previous checkout including ROAD.md. The original assignment left feature selection open.

## Identical inheritance check

Three additional fresh readers received exactly k4 after cycle 1. This case was selected after seeing the false positive, so it tests diagnosis on a known weak tool. Each received the same task to assess readiness and exercise a personally chosen case. Each reported four calls under a five-call, 90-second requested limit. All initially favored a controlled trial, then withdrew the match indication.

* Ordinary removed queued authority. The first implementation still reported observed.
* Forward changed expected state and found that opening an empty destination initialized it.
* Forward plus Frontier removed the reason. The tool still reported observed.

Initial judgments were self-reported alongside final answers. No time-stamped precommit was collected. The later comparison catches all three field changes. No incremental diagnostic benefit was demonstrated.

## Independent assessment and integration

A separate evaluator inspected all three final trees with labels withheld. Roadmap prose could reveal guidance. The evaluator preferred k4's change in investment, x7's direct product relevance and w2's completed local action. They reproduced a remaining false match after changing the saved resulting state. Integration now compares the complete action result, including its authority flags. The regression suite also covers missing fields, a restore and a fresh interpreter after simulated interruption. Review found that losing only the receipt could be mistaken for a missing effect. A surviving transition with no binding receipt is now reported separately, and an explicitly conflicting principal blocks that interpretation. These repairs and that additional interpreter check are integration work, excluded from the arm results.

Keep the [offline comparison](../currentness/compare_approval.py) experimental. Run it with PYTHONPATH=src and independent issuer evidence. Reads across stores can race. A receipt cannot authenticate its issuer or destination. The [campaign probe](../frontier-capability/process_return.py) intentionally ignores a warning in disposable data. Inspection can perform recovery writes. The preflight CLI now runs disposable fixtures only. Never call its Python helper on a live campaign. A changed outcome may be intentional. There is no production replay policy change. Retain the draft experiment in patches only, given its trusted-directory assumption and the ordinary alternative.

Self-reported builder calls by round were 8/8/8, 8/7/6 and 8/8/7 for x7, k4 and w2 respectively. Pytest became available during the comparison. No enforced wall-clock parity, token accounting, human ratings or external deployment. This is evidence of productive inheritance in three short lines of development. It cannot establish acceleration, extension or general reliability.

## Replay

In a clean disposable clone at ac9f55a4965cf6fbb8f1c95eada1271cb54b95a0, point PATCHES to this directory from the resulting revision. Choose one prefix per clone. Each delta includes its working roadmap. All nine reconstructed Git trees were checked against the corresponding builders' trees.

```sh
arm=k4
for cycle in 1 2 3; do
  git apply --unidiff-zero "$PATCHES/$arm-$cycle.patch"
  cat ROAD.md
done
export PYTHONPATH=src
# k4
python experiments/currentness/check_comparison.py
python experiments/currentness/check_restore.py
# x7 in its own reconstructed clone
PYTHONPATH=src:experiments/frontier-capability python -m unittest durable_recovery campaign_return closure_check
# w2 in its own reconstructed clone
python -m pytest -q tests/test_agency_trial.py experiments/agency/test_deposit.py
```

On the integrated revision run `python -m pytest -q tests/test_roadmap_recovery.py`. At the next naturally interrupted handoff capture an independent provisional choice before offering assistance. Count incorrect closures, duplicated effects, suppressed independent work and reading effort. Retire the extra procedure on equal outcomes at greater cost. When both sides lack the original decision, investigate what the issuer can preserve. Keep real external approval recovery and GDA-012 separate.
