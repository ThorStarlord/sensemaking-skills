"""Exercise the pinned SDK's actual client against its own offline test peers."""

import json
import runpy
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from deepseek_harness import DeepSeekHarness
from supervise import review


def exercise(source):
    suite = runpy.run_path(str(source / "tests/test_client.py"))
    original = DeepSeekHarness.run
    for test in (
        "test_session_run_includes_subagent_finished_for_parent_session",
        "test_session_run_collects_nested_subagent_tree_without_polluting_root_events",
    ):
        with TemporaryDirectory() as directory:
            checkpoint = Path(directory) / "sample.json"

            def capture(self, *args, **kwargs):
                return original(self, *args, checkpoint_path=checkpoint, **kwargs)

            with patch.object(DeepSeekHarness, "run", capture):
                suite[test](Path(directory))
            report = review([json.loads(checkpoint.read_text(encoding="utf8"))])
            print(test, len(report["review"]), len(report["unflagged"]))
            if "nested" in test:
                assert {r["child"] for group in report["review"] for r in group} == {
                    "child",
                    "grandchild",
                }
            else:
                assert len(report["unflagged"]) == 1 and not report["review"]


if __name__ == "__main__":
    exercise(Path(sys.argv[1]))
