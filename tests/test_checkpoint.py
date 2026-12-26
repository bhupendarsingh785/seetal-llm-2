"""v3 checkpoint — atomic save + RNG/scaler state + load (26 Dec 2026 fix)."""
import os
import sys
import tempfile
import unittest

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_v3 import SeetalConfig, SeetalLLM  # noqa: E402
from seetal_llm_v3.train import TrainConfig, load_checkpoint, save_checkpoint  # noqa: E402

BASE = dict(vocab_size=64, dim=32, layers=2, heads=4, kv_heads=2,
            hidden=64, max_seq_len=64)


class DummyScaler:
    def state_dict(self):
        return {"scale": 123.0}


class TestCheckpoint(unittest.TestCase):
    def setUp(self):
        self.m = SeetalLLM(SeetalConfig(**BASE))
        self.opt = torch.optim.AdamW(self.m.parameters(), lr=1e-3)
        self.tc = TrainConfig(max_steps=10)

    def test_atomic_save_and_state(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "model.pt")
            torch.manual_seed(7)
            save_checkpoint(p, self.m, self.opt, 5, self.tc, scaler=DummyScaler())
            self.assertTrue(os.path.exists(p))
            self.assertFalse(os.path.exists(p + ".tmp"))     # atomic: tmp hata
            ck = torch.load(p, map_location="cpu", weights_only=False)
            self.assertEqual(ck["step"], 5)
            self.assertIn("rng_state", ck)
            self.assertIn("optimizer_state", ck)
            self.assertEqual(ck["scaler_state"], {"scale": 123.0})

    def test_rng_state_restores_stream(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "model.pt")
            torch.manual_seed(7)
            save_checkpoint(p, self.m, self.opt, 1, self.tc)
            ck = torch.load(p, map_location="cpu", weights_only=False)
            torch.set_rng_state(ck["rng_state"])
            a = torch.rand(3)
            torch.manual_seed(7)
            b = torch.rand(3)
            self.assertTrue(torch.equal(a, b))

    def test_load_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "model.pt")
            save_checkpoint(p, self.m, self.opt, 3, self.tc)
            m2, ck = load_checkpoint(p, torch.device("cpu"))
            self.assertEqual(ck["step"], 3)
            for k, v in self.m.state_dict().items():
                self.assertTrue(torch.equal(v, m2.state_dict()[k]), k)


if __name__ == "__main__":
    unittest.main()
