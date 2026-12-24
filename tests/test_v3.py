"""test_v3.py — SEETAL-LLM v3 ke deep correctness tests.

24 Dec 2026: v3 zip (seetal-llm-v3.zip) ko check karte hue 2 bug mile the —
(1) KV-cache RoPE offset layer ke baad badal jata tha (one-token decode galat)
(2) bridge dim growth me RMSNorm weight scale nahi hota tha
Dono fix ho gaye; ye tests unhe wapas aane se rokte hain.
"""
import os
import sys
import unittest
import warnings

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_v3 import SeetalConfig, SeetalLLM, KVCache, grow_model  # noqa: E402
from seetal_llm_v3.bridge import state_v2_to_v3, v2_config_to_v3  # noqa: E402
from seetal_llm_v3.train import TrainConfig, compute_bpb, compute_lr  # noqa: E402

BASE = dict(vocab_size=64, dim=32, layers=2, heads=4, kv_heads=2,
            hidden=64, max_seq_len=64)


def cfg(**kw):
    d = dict(BASE)
    d.update(kw)
    return SeetalConfig(**d)


class TestV3Model(unittest.TestCase):
    def test_forward_and_loss(self):
        m = SeetalLLM(cfg()).eval()
        x = torch.randint(0, 64, (2, 10))
        out = m(x, targets=x, return_diagnostics=True)
        self.assertEqual(tuple(out["logits"].shape), (2, 10, 64))
        self.assertTrue(torch.isfinite(out["loss"]))
        self.assertIn("entropy", out["diagnostics"])

    def test_kv_cache_matches_full(self):
        """One-token decode == full pass (RoPE offset bug ka regression test)."""
        torch.manual_seed(0)
        m = SeetalLLM(cfg()).eval()
        x = torch.randint(0, 64, (1, 8))
        with torch.no_grad():
            full = m(x)["logits"]
            c = KVCache(m.cfg.layers)
            m(x[:, :4], kv_cache=c)
            outs = [m(x[:, i:i + 1], kv_cache=c)["logits"] for i in range(4, 8)]
            one = torch.cat(outs, dim=1)
        self.assertLess(float((full[:, 4:] - one).abs().max()), 1e-5)

    def test_sliding_window_mask(self):
        m = SeetalLLM(cfg(sliding_window=4)).eval()
        mask = m.blocks[0].attn._build_attn_mask(8, 8, torch.device("cpu"), torch.float32)
        allowed = mask[0, 0] > -1e30
        self.assertEqual(int(allowed[-1].sum()), 4)
        self.assertEqual(int(allowed[0].sum()), 1)

    def test_moe_aux_loss(self):
        m = SeetalLLM(cfg(mlp_type="moe", num_experts=4, top_k_experts=2)).eval()
        x = torch.randint(0, 64, (2, 8))
        out = m(x, targets=x)
        self.assertTrue(torch.isfinite(out["loss"]))
        self.assertGreater(float(out["aux_loss"]), 0.0)

    def test_entropy_gated_loops(self):
        m = SeetalLLM(cfg(entropy_gated_loops=True, entropy_threshold=0.0,
                          max_adaptive_loops=3)).eval()
        with torch.no_grad():
            out = m(torch.randint(0, 64, (1, 8)), return_diagnostics=True)
        self.assertEqual(out["diagnostics"]["loops_used"], 3)

    def test_mtp_loss_present(self):
        m = SeetalLLM(cfg(mtp_tokens=2)).eval()
        x = torch.randint(0, 64, (2, 12))
        out = m(x, targets=x)
        self.assertTrue(torch.isfinite(out["mtp_loss"]))
        self.assertGreater(float(out["mtp_loss"]), 0.0)

    def test_ntk_rope_runs(self):
        m = SeetalLLM(cfg(rope_scale_type="ntk", rope_scale_factor=2.0)).eval()
        out = m(torch.randint(0, 64, (1, 8)))
        self.assertTrue(torch.isfinite(out["logits"]).all())


class TestV3Bridge(unittest.TestCase):
    def _diff(self, **kw):
        torch.manual_seed(0)
        m0 = SeetalLLM(cfg()).eval()
        x = torch.randint(0, 64, (1, 8))
        g = grow_model(m0, cfg(**kw)).eval()
        with torch.no_grad():
            return float((m0(x)["logits"] - g(x)["logits"]).abs().max())

    def test_layers_growth_preserves(self):
        self.assertLess(self._diff(layers=3), 1e-5)

    def test_hidden_growth_preserves(self):
        self.assertLess(self._diff(hidden=96), 1e-5)

    def test_dim_growth_preserves_when_heads_kv_grow(self):
        # dim 32->48, heads 4->6, kv 2->3 (head_dim 8 aur n_rep 2 same)
        self.assertLess(self._diff(dim=48, heads=6, kv_heads=3), 1e-3)

    def test_head_dim_change_warns(self):
        torch.manual_seed(0)
        m0 = SeetalLLM(cfg()).eval()
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            grow_model(m0, cfg(dim=48))  # heads same -> head_dim 8->12
        self.assertTrue(any("head_dim" in str(x.message) for x in w))

    def test_nrep_change_warns(self):
        torch.manual_seed(0)
        m0 = SeetalLLM(cfg()).eval()
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            grow_model(m0, cfg(dim=48, heads=6))  # kv_heads 2 -> n_rep 2->3
        self.assertTrue(any("n_rep" in str(x.message) for x in w))


class TestV2ToV3Bridge(unittest.TestCase):
    def test_v2_to_v3_logits_match(self):
        """v2 (seetal_llm_2) state -> v3: naam + RoPE permutation sahi ho."""
        from seetal_llm_2.model import SEETAL2, ModelConfig as V2Config
        torch.manual_seed(0)
        cfg2 = V2Config(vocab_size=64, dim=32, layers=2, heads=4,
                        kv_heads=2, hidden=64, max_seq_len=32)
        m2 = SEETAL2(cfg2).eval()
        cfg3 = v2_config_to_v3(cfg2.__dict__)
        m3 = SeetalLLM(cfg3)
        m3.load_state_dict(state_v2_to_v3(m2.state_dict(), cfg3))
        m3.eval()
        x = torch.randint(0, 64, (1, 8))
        with torch.no_grad():
            a = m2(x)
            b = m3(x)["logits"]
        self.assertLess(float((a - b).abs().max()), 1e-4)

    def test_tie_weights_mismatch_warns(self):
        torch.manual_seed(0)
        m0 = SeetalLLM(cfg(tie_weights=False)).eval()
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            grow_model(m0, cfg(layers=3, tie_weights=True))
        self.assertTrue(any("tie_weights" in str(x.message) for x in w))


class TestNoDuplicates(unittest.TestCase):
    def test_no_duplicate_defs(self):
        """v2 aur v3 ek LLM hain — same def do jagah nahi hona chahiye."""
        import subprocess
        r = subprocess.run(
            [sys.executable, os.path.join(ROOT, "scripts", "check_duplicates.py")],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-500:])

    def test_shared_module_used(self):
        import seetal_llm_shared
        import seetal_llm_v3.model as m3
        import seetal_llm_2.model as m2
        self.assertIs(m3.RMSNorm, seetal_llm_shared.RMSNorm)
        self.assertIs(m2.RMSNorm, seetal_llm_shared.RMSNorm)
        self.assertIs(m3.SwiGLU, seetal_llm_shared.SwiGLU)
        self.assertIs(m2.SwiGLU, seetal_llm_shared.SwiGLU)


class TestSelfCheck(unittest.TestCase):
    def test_same_answers_zero_entropy(self):
        from seetal_llm_v3.selfcheck import semantic_entropy
        self.assertEqual(semantic_entropy(["5", "5", "5"]), 0.0)

    def test_numeric_normalisation(self):
        from seetal_llm_v3.selfcheck import semantic_entropy
        self.assertEqual(semantic_entropy(["5", "5.0", " 5 "]), 0.0)

    def test_all_different(self):
        import math
        from seetal_llm_v3.selfcheck import semantic_entropy
        self.assertAlmostEqual(semantic_entropy(["a", "b", "c"]), math.log(3), places=3)

    def test_uncertain_flag(self):
        from seetal_llm_v3.selfcheck import is_uncertain
        self.assertFalse(is_uncertain(["5", "5", "5"]))
        self.assertTrue(is_uncertain(["a", "b", "c"]))


class TestV3Train(unittest.TestCase):
    def test_wsd_schedule(self):
        t = TrainConfig(max_steps=100, schedule="wsd", lr=3e-4, min_lr=3e-5)
        self.assertAlmostEqual(compute_lr(50, t), 3e-4)
        self.assertLess(compute_lr(99, t), compute_lr(50, t))

    def test_bpb(self):
        b = compute_bpb(3.2311, 2.2)
        self.assertIsNotNone(b)
        self.assertGreater(b, 0)
        self.assertIsNone(compute_bpb(3.0, None))


if __name__ == "__main__":
    unittest.main()
