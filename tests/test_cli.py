import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from engine.model import ROOT


class Integration(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def cli(self, *args, code=0):
        p = subprocess.run([sys.executable, "-I", "-B", ROOT / "aegis.py", *args],
                           cwd=self.root, capture_output=True, text=True)
        self.assertEqual(p.returncode, code, p.stderr)
        return json.loads(p.stdout) if p.stdout else None

    def test_real_fix_and_recovery(self):
        source = self.root / "total.py"
        source.write_text("def total(xs): return 0")
        s = self.cli("plan", "Fix broken sum", "--criterion", "sum of two numbers equals five",
                     "--criterion", "empty input returns zero")
        goal = s["goal"]["id"]
        args = ["--", sys.executable, "-c"]
        test = "from total import total; assert total([2,3]) == 5"
        self.cli("start", goal, "baseline")
        self.cli("check", goal, "baseline", *args, "from total import total; assert total([2,3]) == 0")
        self.cli("start", goal, "implement")
        self.cli("check", goal, "implement", *args, test, code=1)
        self.cli("retry", goal, "implement", "replace constant with actual addition")
        self.cli("start", goal, "implement")
        source.write_text("def total(xs): return sum(xs)")
        self.cli("recover", goal, "inspected partial change")
        self.cli("check", goal, "implement", *args, test)
        self.cli("start", goal, "regression")
        negative = "from total import total; assert total([]) == 0"
        self.cli("check", goal, "regression", *args, negative)
        self.cli("start", goal, "verify")
        self.cli("check", goal, "verify", *args, test)
        final = self.cli("check", goal, "verify", "--index", "2", *args, negative)
        self.assertEqual(final["outcome"], "achieved")
        self.assertEqual(self.cli("insights")["verified_intents"], {"fix": 1})
        self.cli("retry", goal, "implement", "changed input contract")
        self.assertEqual(self.cli("status", goal)["outcome"], "inconclusive")

    def test_lessons_are_opt_in(self):
        for _ in range(2):
            s = self.cli("plan", "Add export option")
            self.cli("failed", s["goal"]["id"], "implement", "Missing baseline")
        plain = self.cli("plan", "Add export option")
        self.assertNotIn("baseline", plain["tasks"])
        learned = self.cli("plan", "Add export option", "--learn")
        self.assertIn("baseline", learned["tasks"])
        self.assertIn("regression", learned["tasks"])
        self.assertTrue((self.root / ".aegis/.gitignore").is_file())

    def test_misdirected_record(self):
        plan = self.cli("plan", "Fix a defect")
        original = self.root / ".aegis" / (plan["goal"]["id"] + ".json")
        saved = original.read_bytes()
        (original.parent / "gother.json").write_bytes(saved)
        self.cli("start", "gother", "baseline", code=2)
        self.assertEqual(original.read_bytes(), saved)

    def test_command_not_run_before_ready(self):
        s = self.cli("plan", "Build a mobile app")
        self.cli("check", s["goal"]["id"], "verify", "--", sys.executable,
                 "-c", "open('UNEXPECTED','w')", code=2)
        self.assertFalse((self.root / "UNEXPECTED").exists())
        self.cli("show", "../x", code=2)
