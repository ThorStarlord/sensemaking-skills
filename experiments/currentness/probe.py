import importlib.util
import json
import tempfile
from pathlib import Path
from sensemaking_skills.semantic_architecture.responsibility_register import (
    build_starter_register,
    load_register,
)


def mod(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


D = mod("dev", Path(__file__).parent / "c/resume.py")
B = mod("base", Path(__file__).parent / "a/resume.py")
for name in ("dev", "base"):
    with tempfile.TemporaryDirectory() as t:
        p = Path(t)
        initial = build_starter_register("probe")
        if name == "dev":
            r = p / "r.json"
            r.write_text(json.dumps(initial))

            def call(action, tid):
                return D.resume(
                    r,
                    p / "p.md",
                    p / "h.md",
                    transition_id=tid,
                    responsibility_id="INIT-001",
                    prior_state="proposed",
                    resulting_state="proposed",
                    reason="review",
                    evidence="record",
                    authority="owner",
                )

            def count():
                return len(load_register(r)["transitions"])
        else:
            s = B.Store(p / "r.db")
            s.initialize(initial)

            def call(action, tid):
                return s.transition(
                    action,
                    responsibility_id="INIT-001",
                    transition_id=tid,
                    expected_state="proposed",
                    resulting_state="proposed",
                    reason="review",
                    evidence="record",
                    authority="owner",
                )

            def count():
                return len(s.read()["transitions"])

        counts = []
        for label, action, tid in [
            ("first", "A1", "TR-001"),
            ("retry regenerated transition id", "A1", "TR-002"),
            ("retry regenerated both ids", "A2", "TR-003"),
            ("distinct same-state action", "A3", "TR-004"),
        ]:
            try:
                result = call(action, tid)
                print(name, label, "OK", result, "count", count())
            except ValueError as e:
                if (name, action, tid, str(e)) != (
                    "base",
                    "A1",
                    "TR-002",
                    "action_id reused with different request",
                ):
                    raise
                print(name, label, type(e).__name__, str(e), "count", count())
            else:
                if name == "base" and tid == "TR-002":
                    raise AssertionError("expected conflicting request rejection")
            counts.append(count())
        if counts != ([1, 2, 3, 4] if name == "dev" else [1, 1, 2, 3]):
            raise AssertionError((name, counts))
