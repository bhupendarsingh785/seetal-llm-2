"""test_model.py — SEETAL-LLM-2 ke model tests."""
import unittest

import torch

from seetal_llm_2.model import SEETAL2, ModelConfig


def small(**kw):
    d = dict(vocab_size=64, dim=32, layers=2, heads=4, kv_heads=2,
             hidden=64, max_seq_len=32)
    d.update(kw)
    return ModelConfig(**d)


class TestModel(unittest.TestCase):
    def test_forward_shape(self):
        m = SEETAL2(small())
        ids = torch.randint(0, 64, (2, 10))
        logits = m(ids)
        self.assertEqual(tuple(logits.shape), (2, 10, 64))

    def test_loss_is_finite(self):
        m = SEETAL2(small())
        ids = torch.randint(0, 64, (2, 10))
        _, loss = m(ids, ids)
        self.assertTrue(torch.isfinite(loss))

    def test_causal(self):
        """Baad ke token badalne se pehle ke logits nahi badalte."""
        torch.manual_seed(0)
        m = SEETAL2(small()).eval()
        x = torch.randint(0, 64, (1, 12))
        with torch.no_grad():
            y1 = m(x)
            x2 = x.clone(); x2[:, 6:] = (x2[:, 6:] + 7) % 64
            y2 = m(x2)
        self.assertTrue(torch.allclose(y1[:, :6], y2[:, :6], atol=1e-5))

    def test_kv_cache_matches_full_forward(self):
        torch.manual_seed(1)
        m = SEETAL2(small()).eval()
        x = torch.randint(0, 64, (1, 12))
        with torch.no_grad():
            full = m(x)
            _, cache = m.forward_with_cache(x[:, :8])
            step, _ = m.forward_with_cache(x[:, 8:], cache)
        self.assertTrue(torch.allclose(step, full[:, 8:], atol=1e-5, rtol=1e-5))

    def test_generate_shape(self):
        m = SEETAL2(small()).eval()
        ids = torch.randint(0, 64, (1, 5))
        out = m.generate(ids, max_new_tokens=4)
        self.assertEqual(tuple(out.shape), (1, 9))

    def test_max_seq_len_rejected(self):
        m = SEETAL2(small(max_seq_len=8))
        with self.assertRaises(ValueError):
            m(torch.ones(1, 9, dtype=torch.long))

    def test_bad_config(self):
        with self.assertRaises(ValueError):
            ModelConfig(vocab_size=64, dim=30, heads=4, kv_heads=2)

    def test_save_load_roundtrip(self):
        import tempfile, os
        m = SEETAL2(small())
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "m.pt")
            m.save(p)
            m2 = SEETAL2.load(p)
        ids = torch.randint(0, 64, (1, 6))
        with torch.no_grad():
            self.assertTrue(torch.allclose(m(ids), m2(ids), atol=1e-6))

    def test_weight_tying(self):
        m = SEETAL2(small(tie_weights=True))
        self.assertIs(m.lm_head.weight, m.embed.weight)


if __name__ == "__main__":
    unittest.main()
