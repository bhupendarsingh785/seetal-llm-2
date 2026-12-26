"""scripts/load_test.py — chhota load test (0 errors, percentiles)."""
import importlib.util
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def _load():
    spec = importlib.util.spec_from_file_location(
        "load_test", os.path.join(ROOT, "scripts", "load_test.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestLoad(unittest.TestCase):
    def test_run_small(self):
        lt = _load()
        r = lt.run(requests=20, concurrency=2)
        self.assertEqual(r["errors"], 0)
        self.assertGreater(r["rps"], 0)
        self.assertGreaterEqual(r["p95_ms"], r["p50_ms"])
        self.assertEqual(r["requests"], 20)


if __name__ == "__main__":
    unittest.main()
