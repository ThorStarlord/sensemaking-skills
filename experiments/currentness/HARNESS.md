# Can I preserve prompt identity through a local restart?

A returning SDK developer can now try a prompt-only replay adapter using the
original blocks and a persisted action ID. The inherited authoring and rematch
tests passed but the authoring command emitted nothing here. A new function
search misses changes to existing methods and checkpoint fields.

From study-harness at 7e668b20 with EXP set to this experiment directory,
using Python with Pydantic 2, run

    draft=$(mktemp)
    python -B "$EXP/authoring.py" fbcfe7ef python/sdk/src/deepseek_harness/api.py python/sdk/tests/test_session_continuity.py > "$draft"
    cat "$draft"

Review first. In a trusted SDK checkout run

    PYTHONPATH=python/sdk/src python -B "$draft"

Observed one draft identifying three additions. HEAD as base emitted nothing.
The real Python SDK serialized and reloaded two synthetic completed checkpoints.
Two calls per identity reached the mocked request boundary with the expected
key, session and blocks. An ordinary prompt omitted metadata. Blank or missing
keys and command receipts were rejected before sending. No runtime launched.

This detector targets those SDK declarations and uses a checkpoint loader
mention as a weak relevance filter. It assumes unchanged original blocks.
The completed snapshots are offline fixtures only. Do not resend completed
work. Session.run stores identity but routes via session/query. The keyed
method uses session/prompt. An ACP cache in the same range does not establish
that the SDK runtime honors this key. Next trace a lost acknowledgement
after a keyed first send against an isolated counting peer. Two executions
for one settled prompt disprove duplicate suppression. Until verified, keep
the adapter offline. Concurrent retries and server restarts remain open.
