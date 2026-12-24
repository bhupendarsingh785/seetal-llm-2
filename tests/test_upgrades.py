"""test_upgrades.py — QK-Norm, WSD schedule, weight averaging (24 Dec 2026)."""
import unittest

import torch

from seetal_llm_2.model import SEETAL2, ModelConfig
from seetal_llm_2.train import lr_at, ema_state


def cfg(**kw):
    d = dict(vocab_size=64, dim=32, layers=2, heads=4, kv_heads=2,
             hidden=64, max_seq_len=32)
    d.update(kw)
    return ModelConfig(**d)


class TestQKNorm(unittest.TestCase):
    def test_forward_and_cache(self):
        torch.manual_seed(0)
        m = SEETAL2(cfg(qk_norm=True)).eval()
        x = torch.randint(0, 64, (1, 12))
        with torch.no_grad():
            full = m(x)
            _, c = m.forward_with_cache(x[:, :8])
            step, _ = m.forward_with_cache(x[:, 8:], c)
        self.assertTrue(torch.allclose(step, full[:, 8:], atol=1e-5, rtol=1e-5))

    def test_causal(self):
        torch.manual_seed(0)
        m = SEETAL2(cfg(qk_norm=True)).eval()
        x = torch.randint(0, 64, (1, 10))
        with torch.no_grad():
            y1 = m(x)
            x2 = x.clone(); x2[:, 5:] = (x2[:, 5:] + 3) % 64
            y2 = m(x2)
        self.assertTrue(torch.allclose(y1[:, :5], y2[:, :5], atol=1e-5))

    def test_qk_norm_adds_params(self):
        a = SEETAL2(cfg(qk_norm=False)).n_params()
        b = SEETAL2(cfg(qk_norm=True)).n_params()
        self.assertGreater(b, a)

    def test_default_is_off(self):
        self.assertFalse(ModelConfig().qk_norm)


class TestSchedules(unittest.TestCase):
    def test_wsd_shape(self):
        total = 1000
        # warmup ke baad stable = 0.55 * base
        self.assertAlmostEqual(lr_at(500, total, 1.0, 50, "wsd"), 0.55)
        # aakhir me decay -> chhota
        self.assertLess(lr_at(999, total, 1.0, 50, "wsd"), 0.55)
        self.assertGreater(lr_at(999, total, 1.0, 50, "wsd"), 0.0)

    def test_cosine_ends_small(self):
        self.assertLess(lr_at(999, 1000, 1.0, 50, "cosine"), 0.01)

    def test_ema_state(self):
        a = {"w": torch.tensor([0.0, 2.0]), "n": torch.tensor([1])}
        b = {"w": torch.tensor([2.0, 4.0]), "n": torch.tensor([1])}
        out = ema_state([a, b])
        self.assertTrue(torch.allclose(out["w"], torch.tensor([1.0, 3.0])))
        self.assertEqual(out["n"].dtype, torch.int64)


if __name__ == "__main__":
    unittest.main()
