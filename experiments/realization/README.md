# Carry one capability across agent changes

[Commission and comparison rules](protocol.md) · [Candidate](../../skills/using-sensemaking/references/realizing-capabilities.md) · [Selected outcome](goal.json)

A returning agent can now replay the inherited action, try a new behavior without recording it, repair the foundation and append a further action without replacing the goal. Try `python relay.py resume` here with pytest installed. This exercises the editor scenario in temporary projects across fresh processes. The saved marker means the check once passed. Replay determines whether it still works.

## Continue from this checkout

Use a trusted local project, reviewed repeatable Python checks and one writer. Review the goal, progress and **all executed code** before replay. These are real subprocesses with your permissions. Even probe can have side effects. Do not use untrusted branches, production credentials or live writes. The files are editable, not authenticated. Keep them under review together. File digests catch accidental changes to checks, not changes in meaning, dependencies or coordinated edits.

1. For a new project copy relay.py and supply a goal.json like this one. Select acceptance checks in order with a beneficiary-facing description. Run `python relay.py select` once. Keep progress.json with the work.
2. On return run `python relay.py resume`. Repair stale capabilities first. A changed implementation that still delivers the behavior is acceptable. A modified check requires explicit review.
3. After the selected actions work, add one reviewed check to the end of goal.json. Run `python relay.py extend new.py`. The tool replays the earlier work and refuses a changed goal, reordered actions or rewritten checks. It records no new success.
4. Use `python relay.py probe new.py`. Observe why the behavior is absent before building. If already green, determine whether this is an existing ability or a weak test. Implement the missing behavior and run `python relay.py advance new.py` followed by resume in another session. Review the actual result before declaring completion.

A passing unrelated script outside the selection is rejected. A person can still select an irrelevant check. Reconsider the goal explicitly if it becomes invalid. Keep the previous record and use a separate selection for a revised commitment.

## What the four builders actually did

| Condition | Initial construction | Fresh successor |
|---|---|---|
| Ordinary | Pinned check files, tracked source changes and reported multiple broken behaviors | Added append for a new failing check after completing the initial plan. Manually edited the saved record once to bootstrap this operation. Four checks replayed. |
| Candidate | Replayed prior actions and blocked the proposed action on a broken foundation | Added probe without advancing history. Fixed stale bytecode in its test fixture. Both original actions replayed and the third test exercised probe. |

Both original tools were called Relay. The guided handoff left the check contents mutable. The ordinary tool could attempt a new action despite a broken prerequisite. Neither demonstrated superior sustained agency. Retain the candidate as optional. The integrated experiment uses content checks, prerequisite blocking, extension and probe. It drops the requirement for a source hash change, which rewards meaningless edits, and avoids treating an arbitrary failure exit as proof of a missing capability. No new canonical repository store or public skill was added.

To replay either line, use a disposable clone at 236c0528 and apply the matching prefix patches in order with `git apply --unidiff-zero`. For guided use the candidate reference from this revision. In lab run `python relay.py resume`. One trailing space in the ordinary handoff was normalized. Sessions shared a filesystem and had requested call caps, without metered effort or independent blind assessment. Distinct working improvements demonstrate inheritance. They do not establish causation, human usefulness or general extension.

## External exercise

On DeepSeek Harness fbcfe7ef31b2f7f76ff85cb461a545f5eb223b0e, use an isolated copy of .github/review-ownership and apps/desktop/src/client/WelcomePage.tsx. With Pygments installed, copy transfer/goal.json and both transfer/*check.py files to the copy root. Run relay.py from there with select, advance line_check.py and probe explain_check.py. The existing classifier identified shipped code and the missing preview failed. Copy transfer/explain.py to the root, advance explain_check.py and resume. The new command distinguished the real WelcomePage component from a constructed test path. All 12 upstream attribution tests passed. The preview reports path eligibility only. No Harness changes were published. This was a transfer by the integrating agent, not independent adoption.

## Next outstanding action

At the next authorized interrupted Sensemaking campaign, use a disposable copy. Have a successor develop a way to distinguish the original decision from a valid replacement, preserving ordinary inspection and independent effects. Compare against ordinary notes on identical traces. A digest cannot establish intent. Keep GDA-015 open until repeated consequential use, and GDA-012 separate.
