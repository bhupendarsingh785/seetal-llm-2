"""tests/test_reward.py — RLVR verifier (reward)."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import reward as R  # noqa: E402


class TestReward(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(R.reward("preːm", "preːm"), 1.0)

    def test_contains(self):
        self.assertEqual(R.reward("उत्तर: preːm है", "preːm"), 1.0)

    def test_number_match(self):
        self.assertEqual(R.reward("value 1.37 hai", "1.37 units"), 0.5)

    def test_zero(self):
        self.assertEqual(R.reward("कुछ और", "preːm"), 0.0)

    def test_group_advantages(self):
        a = R.group_advantages([1.0, 0.0, 0.0, 1.0])
        self.assertAlmostEqual(sum(a), 0.0, places=6)
        self.assertAlmostEqual(a[0], 1.0, places=2)

    def test_group_constant(self):
        self.assertEqual(R.group_advantages([0.5, 0.5]), [0.0, 0.0])


class TestEvalHarness(unittest.TestCase):
    def test_eval_script_exists(self):
        self.assertTrue(os.path.exists(os.path.join(ROOT, "scripts", "eval_model.py")))

    def test_shabdawali_big(self):
        import json as _j
        n = sum(1 for l in open(os.path.join(ROOT, "data", "hindi-shabdawali.jsonl"), encoding="utf-8") if l.strip())
        self.assertGreater(n, 10000)


class TestGrpoScript(unittest.TestCase):
    def test_grpo_exists_and_imports(self):
        p = os.path.join(ROOT, "scripts", "grpo.py")
        self.assertTrue(os.path.exists(p))
        src = open(p, encoding="utf-8").read()
        self.assertIn("group_advantages", src)
        self.assertIn("seq_logprob", src)
