import unittest
import tempfile
import pathlib
import subprocess
import json
from arm import run, triggers


class Replay(unittest.TestCase):
    def test_timing(self):
        with tempfile.TemporaryDirectory() as d:

            def git(*args):
                subprocess.run(
                    [
                        "git",
                        "-C",
                        d,
                        "-c",
                        "user.name=Tester",
                        "-c",
                        "user.email=t@example.invalid",
                        *args,
                    ],
                    check=True,
                )

            git("init", "-q")
            root = pathlib.Path(d)
            pack = root / ".sensemaking/knowledge/items.json"
            pack.parent.mkdir(parents=True)
            for n in range(3):
                (root / "a.py").write_text(str(n))
                pack.write_text(
                    json.dumps(
                        {
                            "claims": []
                            if n == 0
                            else [
                                dict(
                                    id="a",
                                    kind="alternative",
                                    attributes=dict(
                                        continuity_v1=dict(
                                            reconsider_when="If file:a.py changes."
                                        )
                                    ),
                                )
                            ]
                        }
                    )
                )
                git("add", ".")
                git("commit", "-qm", str(n))
                if n == 1:
                    self.assertEqual(run(d, 2)["matched_changes"], 0)
            report = run(d, 2)
            self.assertEqual(report["matched_changes"], 1)
            self.assertEqual(report["candidates"][0]["commit"], report["head"])

    def test_ignore_other_references(self):
        item = dict(
            kind="opportunity",
            id="o",
            attributes=dict(revisit_when="symbol:a.py#foo file:b.py:line:1 file:c.py."),
        )
        self.assertEqual(
            list(triggers({"claims": [item]})), [("opportunity", "o", {"c.py"})]
        )
