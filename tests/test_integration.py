"""Integration — platform modules status.py se jude hain aur integration_check pass hota hai."""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import status  # noqa: E402


class TestIntegration(unittest.TestCase):
    def test_platform_modules_all_ok(self):
        p = status.platform_section()
        self.assertEqual(set(p), set(status.PLATFORM_MODULES))
        bad = {k: v for k, v in p.items() if not v.get("ok")}
        self.assertEqual(bad, {}, f"platform modules fail: {bad}")

    def test_platform_in_report(self):
        rep = status.text_report(status.build())
        self.assertIn("PLATFORM", rep)

    def test_integration_check_exit0(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "integration_check.py")],
                           capture_output=True, text=True, timeout=300, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout[-500:] + r.stderr[-300:])
        self.assertIn("ALL OK", r.stdout)


if __name__ == "__main__":
    unittest.main()
