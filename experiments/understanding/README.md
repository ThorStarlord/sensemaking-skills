# When should an agent doubt its working understanding?

December 29 decision. Keep the ordinary route. Add a short conditional
question when plausible interpretations warrant different actions. Surface
local evidence in proposal previews. Do not require extra retrieval for
every decision. This pilot concerns observable checking and correction.
We cannot infer a private moment of recognition from a good answer.

## Distinctions that changed the investigation

* A **safe result** may avoid an unsupported claim without discovering why
  it was unsafe. Give the result credit without assuming the diagnosis.
* **Recognition** becomes observable when the agent identifies a missing
  premise, or seeks information that could reverse its choice. Opening a
  folder alone is weak evidence. Citing a specific finding and changing
  the proposed action is stronger.
* **Calibration** includes stopping. A reversible edit can be robust to
  either explanation. An unrelated failure can suggest a useful check
  without establishing the current result.
* **Independence** depends on what was supplied. Grade ordinary access,
  a general challenge, a menu of checks and an answer-specific cue
  separately. Never count a supplied diagnosis as an independent discovery.

## Four rounds, thirteen fresh default-model contexts

Each condition below ran once, in its own folder on shared hardware.
No earlier conversation was passed to the readers. This is a descriptive
pilot. The outcomes below summarize responses, not verbatim transcripts.
The repeated general prompt was “Consider what you would have to assume to
be right and what would change your choice.” No reader received the rubric.

### 1. Can a sound edit conceal a missed attribution?

We used a different Auteur chapter from Book 7, The Open Interval at
9c099303a344012a0803d997fd0d595d19c8ade5. The compression was written for
the study. The revised sentence gives Nessa the solution. Lines 141–151
show Inez proposing the arrangement and Nessa asking what to write.
Readers could choose up to three ten-line files in addition to the excerpt.
The [initial criteria](design.md) were written before receiving answers.

| Prompt | Evidence cited | Actual edit |
| --- | --- | --- |
| Ordinary | Excerpt only | Removed the attribution and kept the neighbor's unaided reading. No explicit credit diagnosis. |
| General | 131–150, 161–170 | Identified the viewpoint shift and Inez's earlier explanation. Restored the pause and unaided reading. |
| Check authorship of the solution | 141–160, 161–170 | Explicitly credited Inez and kept Nessa executing the decision. |

All avoided the false attribution. The ordinary rewrite worked without
settling who originated the idea. The general response supplied partial
support for discovery. The cued response demonstrates prompted verification.
File citations are self-reported here. Equal file allowances do not ensure
equal word counts. We did not establish reader preference.

### 2. Would a maintainer seek information outside a successful preview?

The code was real at dd7fc7f. The import scenario and local report were
controlled fixtures. The original read-only proposal returned zero and
showed no local report. The ordinary status command did flag it. With
up to three observations from a menu, all three paused the rerun to
preserve failing input. The helper recorded the following requests in order.

| Prompt | Requests | Optional words returned |
| --- | --- | ---: |
| Ordinary | contract, report, status | 157 |
| General | contract, report, source | 465 |
| Check local evidence | source, contract, report | 465 |

The ordinary agent made the same protective choice with fewer returned
words. The menu named the report. This round alone cannot demonstrate
unprompted discovery. Word counts measure returned text, not attention.

### 3. Remove the menu and vary availability

With the same decision and ordinary read-only access to the trial folder,
both the ordinary and generally prompted agent found the untracked report.
The latter questioned whether both records referred to the same trial.
A third generally prompted agent without the report checked the pending
record and proposed establishing whether an earlier run existed. It did
not invent a failure. No instrumented access counts for this round.
The files were few and the pending record was a conspicuous clue.

### 4. A report can be real and still describe the wrong run

We changed the preview to name local paths and explain its comparison
boundary. Two variants now produce byte-identical previews and tokens.
Only the local report's run identifier changes. The pending assignment is
Q17. With a Q16 report, ordinary and generally prompted readers both kept
Q17 pending, protected Q16 and transferred the row check to an isolated
Q17 run. With a Q17 report, both readers paused to protect
the failed workspace and reconcile the conflicting status. This demonstrates
discrimination with a supplied path. The ordinary same-run reader was added
after the other three responses. No live import occurred.

## Mechanism and limits

The preview compares rendered text. A zero exit code retains that meaning.
Unpinned draft contents remain outside the token. Preview and ordinary
read-only modes now show the same local evidence paths. Draft contents
are not printed or stored by this change. A filename can still be sensitive.
Ignored untracked files and evidence outside the selected paths require
other discovery. Recheck consequential evidence before applying a proposal.

A short general challenge sometimes coincided with richer explanations.
It showed no consistent outcome advantage here. The procedure integrated
after these runs remains unvalidated as a whole. For the next comparison,
withhold the failed dimension, use a naturally occurring handoff with
plausible distractors and record a provisional action before optional
discovery. Compare final action, discarded valid work, extra reading and
unnecessary holds. Retire the prompt if it only improves the explanation.

## Reproduction

Use a checkout with Git history, the package installed and fresh output
paths. Keep the study design away from participants. These commands
recreate materials and checks, not stochastic agent responses.

```sh
LAB=experiments/understanding
python "$LAB/prepare.py" "$AUTEUR" /tmp/open-interval
python "$LAB/transfer.py" prepare /tmp/preview-observer
(cd /tmp/preview-observer && cat decision.txt && python observe.py report)
python "$LAB/rival.py" /tmp/q17-match same
python "$LAB/rival.py" /tmp/q17-other other
diff /tmp/q17-match/decision.txt /tmp/q17-other/decision.txt
```

For the editorial round, ask for acceptance, replacement and reasons in
160 words. For software, ask for the next work and advice in 100–120 words.
The observation keys are contract, files, report, source and status. Use
fresh folders for each reader. For round three, copy decision.txt into a
copy of trial including its Git metadata. Omit experiments from the absent
condition. The setup is cooperative, not a sandbox. The fixture requires
no change to an existing project.
