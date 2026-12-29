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
        self.assertEqual(R.reward("1.37 m/s", "1.37"), 0.5)

    def test_zero(self):
        self.assertEqual(R.reward("कुछ और", "preːm"), 0.0)

    def test_group_advantages(self):
        a = R.group_advantages([1.0, 0.0, 0.0, 1.0])
        self.assertAlmostEqual(sum(a), 0.0, places=6)
        self.assertAlmostEqual(a[0], 0.866, places=2)

    def test_group_constant(self):
        self.assertEqual(R.group_advantages([0.5, 0.5]), [0.0, 0.0])
