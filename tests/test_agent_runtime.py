"""agent_runtime.py — DAG order, cycle, resume, failure."""
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import agent_runtime as ar  # noqa: E402


class TestRuntime(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mktemp(suffix=".json")

    def tearDown(self):
        for p in (self.tmp, self.tmp + ".tmp"):
            if os.path.exists(p):
                os.unlink(p)

    def test_topo_order(self):
        plan = [
            {"id": "c", "fn": "f", "deps": ["a", "b"]},
            {"id": "a", "fn": "f", "deps": []},
            {"id": "b", "fn": "f", "deps": ["a"]},
        ]
        order = ar.topo_order(plan)
        self.assertEqual(order.index("a"), 0)
        self.assertLess(order.index("b"), order.index("c"))

    def test_cycle_raises(self):
        plan = [{"id": "a", "fn": "f", "deps": ["b"]},
                {"id": "b", "fn": "f", "deps": ["a"]}]
        with self.assertRaises(ar.PlanError):
            ar.topo_order(plan)

    def test_missing_dep_raises(self):
        plan = [{"id": "a", "fn": "f", "deps": ["zzz"]}]
        with self.assertRaises(ar.PlanError):
            ar.topo_order(plan)

    def test_run_and_resume_skips_done(self):
        calls = []

        def f(p, d):
            calls.append(p.get("x"))
            return p.get("x", 0) * 2

        rt = ar.AgentRuntime({"f": f}, state_path=self.tmp)
        plan = [{"id": "a", "fn": "f", "deps": [], "params": {"x": 2}},
                {"id": "b", "fn": "f", "deps": ["a"], "params": {"x": 5}}]
        st = rt.run(plan)
        self.assertEqual(st["a"]["result"], 4)
        self.assertEqual(st["b"]["result"], 10)
        self.assertEqual(len(calls), 2)

        # dobara chalao -> resume: koi node dobara nahi chala
        rt2 = ar.AgentRuntime({"f": f}, state_path=self.tmp)
        rt2.run(plan)
        self.assertEqual(len(calls), 2)

    def test_failure_saved_and_retried(self):
        state = {"fail": True}

        def flaky(p, d):
            if state["fail"]:
                raise RuntimeError("boom")
            return "ok"

        rt = ar.AgentRuntime({"flaky": flaky}, state_path=self.tmp)
        plan = [{"id": "a", "fn": "flaky", "deps": []}]
        with self.assertRaises(RuntimeError):
            rt.run(plan)
        self.assertEqual(rt.state["a"]["status"], "failed")
        self.assertIn("boom", rt.state["a"]["error"])
        # saved state file me bhi
        self.assertIn("failed", open(self.tmp, encoding="utf-8").read())

        state["fail"] = False
        rt2 = ar.AgentRuntime({"flaky": flaky}, state_path=self.tmp)
        st = rt2.run(plan)
        self.assertEqual(st["a"]["status"], "done")
        self.assertEqual(st["a"]["result"], "ok")

    def test_unknown_fn(self):
        rt = ar.AgentRuntime({}, state_path=self.tmp)
        with self.assertRaises(ar.PlanError):
            rt.run([{"id": "a", "fn": "nope", "deps": []}])
        self.assertEqual(rt.state["a"]["status"], "failed")


if __name__ == "__main__":
    unittest.main()
