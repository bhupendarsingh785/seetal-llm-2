"""tests/test_world_model.py — latent world model (JEPA-style next-state predictor)."""
import os
import sys
import unittest

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from world_model import LatentWorldModel, encode  # noqa: E402


def _seq(n=40):
    out = []
    for t in range(n):
        f = np.zeros((64, 64), np.float32)
        x = 2 + 4 * (t % 12)
        f[20:44, x:x + 16] = 1.0
        out.append(f)
    return out


class TestWorldModel(unittest.TestCase):
    def test_encode_shape(self):
        e = encode(np.zeros((32, 32, 3), np.float32))
        self.assertEqual(e.shape, (256,))

    def test_fit_and_predict_shape(self):
        m = LatentWorldModel(ridge=1e-2).fit(_seq(20))
        p = m.predict(encode(_seq(1)[0]))
        self.assertEqual(p.shape, (256,))
        self.assertTrue(np.isfinite(p).all())

    def test_beats_baseline(self):
        fr = _seq(40)
        m = LatentWorldModel(ridge=1e-2).fit(fr[:30])
        self.assertLess(m.predict_error(fr[30:]), LatentWorldModel.baseline_error(fr[30:]))

    def test_deterministic(self):
        fr = _seq(20)
        a = LatentWorldModel(ridge=1e-2).fit(fr).predict(encode(fr[0]))
        b = LatentWorldModel(ridge=1e-2).fit(fr).predict(encode(fr[0]))
        self.assertTrue(np.allclose(a, b))
