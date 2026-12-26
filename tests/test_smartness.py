"""SMARTNESS INTELLIGENCE CORE — 9 capabilities, loop, record, metrics."""
import importlib.util
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load():
    spec = importlib.util.spec_from_file_location("smartness", os.path.join(ROOT, "smartness.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestSmartness(unittest.TestCase):
    def setUp(self):
        self.s = _load()
        self.tmp = tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False)
        self.tmp.close()
        self.s.LOG = self.tmp.name

    def tearDown(self):
        os.unlink(self.tmp.name)

    def test_nine_caps(self):
        self.assertEqual(len(self.s.CAPS), 9)
        letters = "".join(c[0] for c in self.s.CAPS)
        self.assertEqual(letters, "SMARTNESS")

    def test_loop_order(self):
        self.assertEqual(self.s.LOOP[0], "UNDERSTAND")
        self.assertEqual(self.s.LOOP[-1], "IMPROVE")
        self.assertEqual(len(self.s.LOOP), 9)

    def test_record_and_metrics(self):
        self.s.record("t1", "d1", "ev", 0.9, "ok")
        self.s.record("t2", "d2", "ev", 0.5, "fail")
        self.s.record("t2", "d3", "ev", 0.6, "fail")
        m = self.s.metrics()
        self.assertEqual(m["total"], 3)
        self.assertEqual(m["failures"], 2)
        self.assertIn("t2", m["error_recurrence"])
        self.assertAlmostEqual(m["success_rate"], 0.333, places=2)

    def test_rules_present(self):
        self.assertGreaterEqual(len(self.s.RULES), 6)
        self.assertTrue(any("verification" in r for r in self.s.RULES))

    def test_check_text(self):
        t = self.s.check_text()
        self.assertIn("SMARTNESS", t)
        self.assertIn("VERIFY", t)


if __name__ == "__main__":
    unittest.main()
