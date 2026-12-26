"""Unified agent (agent.py) — CLI, night split (val leak band), kaggle parse."""
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(rel):
    path = os.path.join(ROOT, rel)
    spec = importlib.util.spec_from_file_location(os.path.basename(rel)[:-3], path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestUnifiedAgent(unittest.TestCase):
    def test_help(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "agent.py"), "--help"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        for cmd in ("night-step", "night-collect", "kaggle", "status"):
            self.assertIn(cmd, r.stdout)

    def test_unknown_command(self):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "agent.py"), "bogus"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_night_split_no_leak(self):
        ns = _load("scripts/night_step.py")
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.txt")
            lines = [f"line {i}" for i in range(100)]
            open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")
            tr, va = ns.make_split("dummy", p)
            t = set(open(tr, encoding="utf-8").read().splitlines())
            v = set(open(va, encoding="utf-8").read().splitlines())
            self.assertTrue(v)
            self.assertFalse(t & v, "val lines train me nahi honi chahiye")
            self.assertEqual(len(t) + len(v), 100)

    def test_kernel_state(self):
        ka = _load("kaggle/agent.py")
        self.assertEqual(ka._kernel_state('singh7850/x has status "KernelWorkerStatus.ERROR"'), "ERROR")
        self.assertEqual(ka._kernel_state("KernelWorkerStatus.COMPLETE"), "COMPLETE")
        self.assertEqual(ka._kernel_state(""), "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
