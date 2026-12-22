# One Auteur feature, two independent builds • 22 December 2026

**Decision under delegation.** Stop after this pair. Keep ordinary notes as the default for comparable local interface work. Neither candidate is ready to ship unchanged. No independent human preference was collected. This observation does not settle long-horizon benefit or change ADR 0038.

## Commission and comparison

The owner authorized one comparison and delegated operational choices. I chose a friction reported in Auteur's [three-chapter run](https://github.com/ThorStarlord/auteur/blob/9c099303a344012a0803d997fd0d595d19c8ade5/experiments/t4-step1-native-route-20261220/README.md). The pinned product already displayed file paths. Copying full instructions was available. Could a writer transfer the exact request path alone at both handoffs, retain the existing complete message, and recover if copying failed?

Two fresh agents each received a separate checkout at 9c099303, up to 12 shell calls and four minutes for construction, one attempt, no coaching, network, publishing or live projects. Both received the same feature text.

> In Beginner, help a writer copy just the exact request file path for Scene Realization and Chapter N planning to their agent. Which prior behavior must remain available through the change? Build and test.

- [Lime](https://github.com/ThorStarlord/auteur/commit/5d236cbc236ea10d12a7c5242a9ed287edfac0d3) could consult ordinary Markdown decision notes, without the typed knowledge or tooling. It reported finding no matching note. Eleven calls, 41 insertions and three deletions including 13 test lines.
- [Plum](https://github.com/ThorStarlord/auteur/commit/175cb4b8f167fa04d3b756ad97f93b592d011161) received the Sensemaking entrypoint and CLI from a1234eb3. The local skills copy matched the source byte for byte and skill-compat reported COMPATIBLE. Twelve calls including CLI availability, 100 insertions and one deletion including 76 test lines.

This compares access and independent uptake. Neither agent demonstrated a particular prior decision changing its implementation. Token cost and future maintenance time were unmeasured. A separate reviewer saw the two implementations without the arm key and narrowly preferred Lime for writers, crediting Plum for stronger behavioral tests and explicit chapter dispatch. That judgment preceded the delayed denial test. The reviewer was an agent.

## What changed the decision

Both copied a path containing spaces, accents, markup characters and quotes. Both preserved full copying, hid a withdrawn scene request and copied the new plan after Chapter 2 changed to 3. Neither changed the author acceptance workflow. Only Lime selected the visible path automatically on immediate clipboard denial. Plum instructed the writer to select it.

With permission pending, replacing Chapter 3 with 4 displaced the original target. Lime still reported a successful selection while the selection was empty. Plum gave a manual recovery instruction beside a different request. Before adoption, bind feedback to the clicked request and suppress stale fallback actions when its identity changes. Recheck the displayed value as well as whether the element is connected. Keep the complete handoff available.

This failure surfaced in an independent exercise after both builds froze. Count it against both. It makes a source-only preference insufficient for adoption. The next investment for similar work is a switching test under delayed permission, ahead of more decision metadata.

## Reproduce the comparison

Use Python Playwright with Chromium. Pass three trusted checkout directories at the pinned commits above to [replay.py](replay.py). Supply `--chromium PATH` for a local browser binary. The harness loads each real Beginner page and application handlers, exposes their private state, makes the test panel visible and injects synthetic requests. It intercepts network requests and simulates clipboard resolution and rejection. It exercises the DOM in Chromium, without writing an actual book or using a system clipboard.

```sh
python replay.py /path/to/base /path/to/lime /path/to/plum
```

On the base the three path checks were false while both Chapter message checks, Scene message and withdrawal were true. Both candidates returned true on all seven. For the stable and replaced runs respectively, Lime returned the exact path and an empty selection. Plum returned two empty selections. Read the status text alongside the selection.

Run the shared checks from each Auteur checkout.

```sh
node --test tests/*.mjs
PYTHONPATH=src python -m pytest -q -o addopts='' tests/test_beginner_chapter_generation_handoff.py tests/test_beginner_scene_realization_handoff.py tests/test_t4_native_route_regressions.py
```

The Node suite passed 341 of 342 on each revision. The same Studio Quick Draft simulation failed on an undefined value at trim. The separate candidate tests passed (Lime's workspace module 48/48, Plum's new Node-backed Python test 1/1). The counts cover different surfaces and cannot rank the candidates.

The shared Python selection initially passed 38/42 per revision. Rerunning the four failures with Chromium available recovered the same three served browser checks each time. The remaining seed-blueprint setup request returned HTTP 422 on all three revisions (41/42 cumulative). The baseline failures remain open. No hosted CI or release qualification ran.

Independent review of the replay led to comparing each copied Chapter message against its full textarea value. All six runs passed that stronger check. The fetched candidate trees matched the staged test trees (Lime 5de6c745, Plum 071a4cd1).
