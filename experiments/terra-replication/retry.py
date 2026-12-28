"""Exercise the shipped register, with no writes outside a temporary target."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from sensemaking_skills.semantic_architecture.responsibility_register import (
    init_continuity_workspace,
    record_transition,
)


def exercise(pinned):
    with TemporaryDirectory() as directory:
        root = Path(directory)
        init_continuity_workspace(root, repository="trial")
        register = root / ".sensemaking/register/developmental-responsibilities.json"
        params = dict(
            responsibility_id="INIT-001",
            resulting_state="exercised",
            reason="Exercise trial",
            evidence="local test",
            authority="trial only",
            output_path=root / "docs/developmental-responsibilities.md",
            history_output_path=root / "docs/developmental-history.md",
        )

        def submit(action):
            return record_transition(
                register, transition_id=action if pinned else None, **params
            )["transition_id"]

        first = submit("TR-901")
        prior = register.read_bytes()
        try:
            retry = submit("TR-901")
        except ValueError as exc:
            if register.read_bytes() != prior:
                raise
            retry = str(exc)
        distinct = submit("TR-902")
        return (
            first,
            retry,
            distinct,
            len(json.loads(register.read_bytes())["transitions"]),
        )


if __name__ == "__main__":
    for pinned in (False, True):
        print(pinned, exercise(pinned))
