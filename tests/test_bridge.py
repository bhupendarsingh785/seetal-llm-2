"""test_bridge.py — v1 -> v2 model growth (zero-padding bridge)."""
import os
import tempfile
import unittest

import numpy as np
import torch

from seetal_llm_2.bridge import expand, read_v1, grow_config


def fake_v1(path, vocab=50, d=16, heads=2, kv=1, layers=1, hidden=24, max_len=8):
    """v1-format npz banao (same keys/shapes as seetal-llm)."""
    rng = np.random.default_rng(0)
    p = {
        "tok_emb": rng.normal(0, 0.05, (vocab, d)).astype("float32"),
        "wout": rng.normal(0, 0.05, (vocab, d)).astype("float32"),
        "nf_g": np.ones(d, dtype="float32"),
    }
    dh = d // heads
    for i in range(layers):
        k = f"L{i}."
        p[k + "n1_g"] = np.ones(d, dtype="float32")
        p[k + "n2_g"] = np.ones(d, dtype="float32")
        p[k + "wq"] = rng.normal(0, 0.05, (d, heads * dh)).astype("float32")
        p[k + "wk"] = rng.normal(0, 0.05, (d, kv * dh)).astype("float32")
        p[k + "wv"] = rng.normal(0, 0.05, (d, kv * dh)).astype("float32")
        p[k + "wo"] = rng.normal(0, 0.05, (heads * dh, d)).astype("float32")
        p[k + "w1"] = rng.normal(0, 0.05, (d, hidden)).astype("float32")
        p[k + "w3"] = rng.normal(0, 0.05, (d, hidden)).astype("float32")
        p[k + "w2"] = rng.normal(0, 0.05, (hidden, d)).astype("float32")
    p["_meta"] = np.array([vocab, d, heads, kv, layers, max_len], dtype=np.int64)
    np.savez_compressed(path, **p)
    return path


class TestBridge(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.v1 = fake_v1(os.path.join(self.tmp.name, "v1.npz"))

    def tearDown(self):
        self.tmp.cleanup()

    def test_read_v1_meta(self):
        meta, w = read_v1(self.v1)
        self.assertEqual(meta["d_model"], 16)
        self.assertEqual(meta["n_layers"], 1)
        self.assertIn("tok_emb", w)

    def test_grow_config_doubles(self):
        meta, w = read_v1(self.v1)
        cfg = grow_config(meta, w)
        self.assertEqual(cfg.dim, 32)
        self.assertEqual(cfg.heads, 4)
        self.assertEqual(cfg.kv_heads, 2)
        self.assertEqual(cfg.layers, 2)
        self.assertEqual(cfg.hidden, 64)

    def test_expand_runs_and_is_bigger(self):
        m = expand(self.v1)
        self.assertGreater(m.n_params(), 0)
        ids = torch.randint(0, 50, (2, 6))
        with torch.no_grad():
            logits = m(ids)
        self.assertEqual(tuple(logits.shape), (2, 6, 50))
        self.assertTrue(torch.isfinite(logits).all())

    def test_extra_layer_is_identity(self):
        """Naya layer identity hona chahiye — o_proj aur down zero."""
        m = expand(self.v1)
        blk = m.blocks[-1]
        self.assertTrue(torch.all(blk.attn.o_proj.weight == 0))
        self.assertTrue(torch.all(blk.mlp.down.weight == 0))

    def test_no_extra_layers(self):
        m = expand(self.v1, layers_extra=0)
        self.assertEqual(len(m.blocks), 1)


if __name__ == "__main__":
    unittest.main()
