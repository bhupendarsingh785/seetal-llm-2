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


class TestCalibrationAndPlanner(unittest.TestCase):
    def setUp(self):
        self.s = _load()
        self.tmp = tempfile.NamedTemporaryFile(suffix=".jsonl", delete=False)
        self.tmp.close()
        self.s.LOG = self.tmp.name
        self.tmp2 = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self.tmp2.close()
        self.s.TASKS = self.tmp2.name

    def tearDown(self):
        os.unlink(self.tmp.name)
        os.unlink(self.tmp2.name)

    def test_calibration_brier_ece(self):
        # 2 ok + 2 fail, sab conf 0.9 -> brier = (2*0.01 + 2*0.81)/4 = 0.41, ece = |0.9-0.5| = 0.4
        self.s.record("t", "d", "e", 0.9, "ok")
        self.s.record("t", "d", "e", 0.9, "ok")
        self.s.record("t", "d", "e", 0.9, "fail")
        self.s.record("t", "d", "e", 0.9, "fail")
        c = self.s.calibration()
        self.assertEqual(c["n"], 4)
        self.assertAlmostEqual(c["brier"], 0.41, places=3)
        self.assertAlmostEqual(c["ece"], 0.4, places=3)
        self.assertEqual(c["buckets"][0]["n"], 4)

    def test_calibration_empty(self):
        c = self.s.calibration()
        self.assertEqual(c["n"], 0)
        self.assertIsNone(c["brier"])

    def test_corrupt_lines_counted(self):
        self.s.record("t", "d", "e", 0.5, "ok")
        with open(self.s.LOG, "a", encoding="utf-8") as fh:
            fh.write("not json at all\n")
            fh.write("{broken\n")
        rows, corrupt = self.s.load(return_errors=True)
        self.assertEqual(len(rows), 1)
        self.assertEqual(corrupt, 2)
        self.assertEqual(self.s.metrics()["corrupt_lines"], 2)

    def test_plan_and_step(self):
        t = self.s.plan("backend upgrade", ["audit", "fix", "test"])
        self.assertEqual(t["id"], 1)
        self.assertEqual(len(t["steps"]), 3)
        self.assertEqual(t["steps"][0]["status"], "pending")
        t2 = self.s.set_step(1, 2, "done")
        self.assertEqual(t2["steps"][1]["status"], "done")
        self.assertEqual(self.s.get_task(1)["steps"][1]["status"], "done")
        with self.assertRaises(ValueError):
            self.s.set_step(1, 9, "done")
        with self.assertRaises(ValueError):
            self.s.set_step(1, 1, "bogus")
        self.assertIsNone(self.s.get_task(99))
