"""golden/ eval set — cases valid hain aur eval pass hota hai."""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

CASES = os.path.join(ROOT, "golden", "cases.jsonl")


class TestGolden(unittest.TestCase):
    def test_cases_valid(self):
        ids = set()
        n = 0
        for line in open(CASES, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            c = json.loads(line)
            n += 1
            self.assertIn(c["kind"], ("prompt", "plugin", "knowledge"))
            self.assertTrue(c["id"] and c["tag"] and c["input"] is not None and c["expect"])
            self.assertNotIn(c["id"], ids)
            ids.add(c["id"])
        self.assertGreaterEqual(n, 8)

    def test_eval_passes(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "eval_golden.py")],
                           capture_output=True, text=True, timeout=300, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout[-300:] + r.stderr[-200:])
        self.assertIn("100%", r.stdout)


if __name__ == "__main__":
    unittest.main()
