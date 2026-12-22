import runpy
import unittest
from pathlib import Path

compare = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                             "scripts/reconsider.py"))["reconsider"]
BASE = "def check(): return True\ndef use(): return check()\n"


class TestPremises(unittest.TestCase):
    def test_locality(self):
        result = compare(BASE, BASE + "# unrelated\n", ["check"])
        self.assertTrue(result["file_changed"])
        self.assertFalse(result["changes"])

    def test_bypass(self):
        new = BASE.replace("return check()", "return True")
        self.assertFalse(compare(BASE, new, ["check"])["changes"])
        self.assertIn("use", compare(BASE, new, ["check", "use"])["changes"])

    def test_unknown(self):
        for new in ["", BASE * 2, "def ?"]:
            self.assertEqual(compare(BASE, new, ["check"])["status"], "unknown")

    def test_decorator(self):
        self.assertIn("check", compare(BASE, "@cache\n" + BASE, ["check"])["changes"])

    def test_move_and_bypass_both_need_judgment(self):
        original = "def use(fresh): return bool(fresh)\n"
        moved = "def guard(x): return bool(x)\ndef use(fresh): return guard(fresh)\n"
        bypass = "def use(fresh): return True\n"
        outcomes = []
        for fixture in (original, moved, bypass):
            namespace = {}
            exec(fixture, namespace)
            outcomes.append([namespace["use"](flag) for flag in (False, True)])
        self.assertEqual(outcomes[0], outcomes[1])
        self.assertNotEqual(outcomes[0], outcomes[2])
        for fixture in (moved, bypass):
            self.assertEqual(compare(original, fixture, ["use"])["status"], "reconsider")
