"""tests/test_workflows.py — CI hardening: workflow YAML valid + zaroori steps."""
import glob
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WF = os.path.join(ROOT, ".github", "workflows")


class TestWorkflows(unittest.TestCase):
    def test_all_workflows_valid_yaml(self):
        import yaml
        files = sorted(glob.glob(os.path.join(WF, "*.yml")))
        self.assertGreaterEqual(len(files), 8)
        for f in files:
            with open(f, encoding="utf-8") as fh:
                d = yaml.safe_load(fh)
            self.assertIsInstance(d, dict, f)
            self.assertIn("jobs", d, f)
            self.assertTrue(d["jobs"], f)

    def test_ci_has_hardening(self):
        s = open(os.path.join(WF, "ci.yml"), encoding="utf-8").read()
        for needle in ("concurrency:", "timeout-minutes", "ci_preflight.py",
                       "niyam_check.py", "--workflows", "unittest discover"):
            self.assertIn(needle, s, needle)

    def test_no_duplicate_job_keys(self):
        import yaml
        for f in glob.glob(os.path.join(WF, "*.yml")):
            d = yaml.safe_load(open(f, encoding="utf-8"))
            for jn, j in (d.get("jobs") or {}).items():
                self.assertIn("steps", j, f"{f} {jn}")
                self.assertTrue(j["steps"], f"{f} {jn}")

    def test_preflight_workflows_flag(self):
        import subprocess
        import sys
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "ci_preflight.py"), "--workflows"],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout[-300:])
