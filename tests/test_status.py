"""status.py — poora status ek jagah."""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load():
    spec = importlib.util.spec_from_file_location("status", os.path.join(ROOT, "status.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class TestStatus(unittest.TestCase):
    def test_build_sections(self):
        s = _load().build(run_tests=False)
        for k in ("training", "data", "agents", "smartness", "tests", "system"):
            self.assertIn(k, s)
        self.assertIn("rounds", s["training"])
        self.assertIn("next_dataset", s["training"])

    def test_text_report(self):
        st = _load()
        rep = st.text_report(st.build())
        for w in ("SEETAL STATUS", "TRAINING", "DATA", "AGENTS", "SMARTNESS", "TESTS", "SYSTEM"):
            self.assertIn(w, rep)


if __name__ == "__main__":
    unittest.main()
