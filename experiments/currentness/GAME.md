# Can the playtester still read a score after a rematch?

A returning SDK developer can try keeping the same score reader across rounds,
even when two cleanup paths fire for the previous round. The inherited author
comparison passed locally but only considered new Python functions. Here an
existing TypeScript function changed. Listing new exports misses this opportunity.

From OhMyGame 3e2b825 with EXP pointing to this experiment directory run

    python -B "$EXP/authoring.py" HEAD^ packages/game-sdk/src/playtest.ts test/multiplayer-client.test.ts

Observed one draft. The guard pattern and a bridge mention in the test file
are leads only. Inspect both revisions before use. In authorized disposable
copies of each revision save the output beside playtest.ts as rematch.mjs
and run node rematch.mjs (Node 24). Look for round two with two points in
both runs of the new version and a missing delayed score on the old version.
If both revisions already work, discard the novelty claim.

Only static history inspected. From this directory run
python -B -m unittest test_authoring test_rematch for synthetic execution.
The old model failed the delayed comparison and the guarded model passed
including normal cleanup and disabled playtesting. This depends on persistent
controls keeping the same bridge alive. The actual multiplayer caller creates
a fresh callback. This is an internal SDK design option for a new game loop,
not an observed multiplayer bug or a public game API. Next try a real round
restart with concurrent exit handlers before proposing integration.
