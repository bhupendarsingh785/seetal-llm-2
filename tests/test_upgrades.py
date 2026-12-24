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


class TestDeterminism(unittest.TestCase):
    def test_same_seed_same_init(self):
        from seetal_llm_2.model import SEETAL2, ModelConfig
        c = ModelConfig(vocab_size=64, dim=32, layers=1, heads=4, kv_heads=2,
                        hidden=64, max_seq_len=16)
        torch.manual_seed(3); a = SEETAL2(c)
        torch.manual_seed(3); b = SEETAL2(c)
        x = torch.randint(0, 64, (1, 5))
        with torch.no_grad():
            self.assertTrue(torch.allclose(a(x), b(x)))

    def test_training_reduces_loss_on_fixed_batch(self):
        """Chhote fixed batch par train -> loss girna chahiye."""
        from seetal_llm_2.model import SEETAL2, ModelConfig
        torch.manual_seed(0)
        c = ModelConfig(vocab_size=32, dim=32, layers=1, heads=4, kv_heads=2,
                        hidden=64, max_seq_len=8)
        m = SEETAL2(c)
        x = torch.randint(0, 32, (2, 8))
        with torch.no_grad():
            _, l0 = m(x, x)
        opt = torch.optim.AdamW(m.parameters(), lr=3e-3)
        for _ in range(30):
            opt.zero_grad(); _, l = m(x, x); l.backward(); opt.step()
        with torch.no_grad():
            _, l1 = m(x, x)
        self.assertLess(float(l1), float(l0))


class TestReLU2(unittest.TestCase):
    def test_forward_and_cache(self):
        from seetal_llm_2.model import SEETAL2, ModelConfig
        torch.manual_seed(0)
        c = ModelConfig(vocab_size=64, dim=32, layers=2, heads=4, kv_heads=2,
                        hidden=64, max_seq_len=32, mlp="relu2")
        m = SEETAL2(c).eval()
        x = torch.randint(0, 64, (1, 12))
        with torch.no_grad():
            full = m(x)
            _, cc = m.forward_with_cache(x[:, :8])
            step, _ = m.forward_with_cache(x[:, 8:], cc)
        self.assertTrue(torch.allclose(step, full[:, 8:], atol=1e-5, rtol=1e-5))

    def test_relu2_has_fewer_params_than_swiglu(self):
        from seetal_llm_2.model import SEETAL2, ModelConfig
        kw = dict(vocab_size=64, dim=32, layers=1, heads=4, kv_heads=2,
                  hidden=64, max_seq_len=16)
        a = SEETAL2(ModelConfig(**kw, mlp="swiglu")).n_params()
        b = SEETAL2(ModelConfig(**kw, mlp="relu2")).n_params()
        self.assertLess(b, a)


class TestLoops(unittest.TestCase):
    """Looped transformer (OWN-TECH ①) — weight-tied, same params."""

    def _cfg(self, loops):
        from seetal_llm_2.model import ModelConfig
        return ModelConfig(vocab_size=64, dim=32, layers=2, heads=4, kv_heads=2,
                           hidden=64, max_seq_len=32, loops=loops)

    def test_same_params_different_output(self):
        from seetal_llm_2.model import SEETAL2
        torch.manual_seed(0)
        a = SEETAL2(self._cfg(1)); b = SEETAL2(self._cfg(2))
        self.assertEqual(a.n_params(), b.n_params())
        x = torch.randint(0, 64, (1, 8))
        with torch.no_grad():
            self.assertFalse(torch.allclose(a(x), b(x)))

    def test_cache_matches_full_loops2(self):
        from seetal_llm_2.model import SEETAL2
        torch.manual_seed(1)
        m = SEETAL2(self._cfg(2)).eval()
        x = torch.randint(0, 64, (1, 12))
        with torch.no_grad():
            full = m(x)
            _, c = m.forward_with_cache(x[:, :8])
            step, _ = m.forward_with_cache(x[:, 8:], c)
        self.assertTrue(torch.allclose(step, full[:, 8:], atol=1e-5, rtol=1e-5))

    def test_adaptive_returns_passes(self):
        from seetal_llm_2.model import SEETAL2
        torch.manual_seed(2)
        m = SEETAL2(self._cfg(2)).eval()
        x = torch.randint(0, 64, (1, 8))
        logits, passes = m.forward_adaptive(x, entropy_threshold=0.0)
        self.assertEqual(passes, 2)          # threshold 0 -> hamesha loop
        logits2, passes2 = m.forward_adaptive(x, entropy_threshold=99.0)
        self.assertEqual(passes2, 1)         # threshold badi -> ek pass
        self.assertEqual(tuple(logits.shape), tuple(logits2.shape))
