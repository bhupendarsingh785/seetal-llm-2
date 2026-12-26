"""Harness 5 subsystems — files maujood hain aur valid hain (27 Dec 2026)."""
import json
import os
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["AGENTS.md", "progress.md", "feature_list.json", "init.sh", "verify.sh"]
STATUSES = {"done", "in_progress", "todo"}


class TestHarness(unittest.TestCase):
    def test_files_exist(self):
        for f in FILES:
            p = os.path.join(ROOT, f)
            self.assertTrue(os.path.isfile(p), f"{f} missing")
            self.assertGreater(os.path.getsize(p), 100, f"{f} khali hai")

    def test_agents_md_has_five_subsystems(self):
        t = open(os.path.join(ROOT, "AGENTS.md"), encoding="utf-8").read().lower()
        for word in ("instructions", "state", "verification", "scope", "session lifecycle"):
            self.assertIn(word, t)

    def test_feature_list_valid(self):
        d = json.load(open(os.path.join(ROOT, "feature_list.json"), encoding="utf-8"))
        feats = d.get("features", [])
        self.assertGreater(len(feats), 3)
        for f in feats:
            self.assertIn(f.get("status"), STATUSES)
            self.assertTrue(f.get("id") and f.get("title") and f.get("done_when"))
        inprog = [f for f in feats if f.get("status") == "in_progress"]
        self.assertLessEqual(len(inprog), 1, "ek waqt me ek hi feature in_progress")

    def test_shell_scripts_syntax(self):
        for f in ("init.sh", "verify.sh"):
            r = subprocess.run(["bash", "-n", os.path.join(ROOT, f)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, f"{f}: {r.stderr[:200]}")

    def test_verify_runs_golden_eval(self):
        t = open(os.path.join(ROOT, "verify.sh"), encoding="utf-8").read()
        self.assertIn("eval_golden.py", t)


if __name__ == "__main__":
    unittest.main()
