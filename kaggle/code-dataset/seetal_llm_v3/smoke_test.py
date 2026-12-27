"""
Runnable smoke test for SEETAL-LLM v3.
Run: python3 smoke_test.py
"""

from __future__ import annotations

import torch

from .bridge import grow_model
from .model import SeetalConfig, SeetalLLM
from .train import TrainConfig, compute_bpb, compute_lr


def main() -> None:
    torch.manual_seed(0)

    # 1. Dense + QK-Norm + MTP + NTK RoPE
    cfg = SeetalConfig(
        vocab_size=256,
        dim=64,
        layers=2,
        heads=4,
        kv_heads=2,
        hidden=128,
        max_seq_len=32,
        qk_norm=True,
        rope_scale_type="ntk",
        rope_scale_factor=2.0,
        mtp_tokens=2,
    )
    model = SeetalLLM(cfg)
    x = torch.randint(0, cfg.vocab_size, (2, 16))
    y = torch.randint(0, cfg.vocab_size, (2, 16))
    out = model(x, targets=y, return_diagnostics=True)
    assert out["logits"].shape == (2, 16, cfg.vocab_size)
    assert torch.isfinite(out["loss"])
    assert "entropy" in out["diagnostics"]
    print("[OK] Dense + QK-Norm + MTP + NTK RoPE | params:", model.count_parameters())

    # 2. Sparse MoE + Sliding Window Attention
    moe_cfg = SeetalConfig(
        vocab_size=256,
        dim=64,
        layers=2,
        heads=4,
        kv_heads=2,
        hidden=96,
        max_seq_len=32,
        mlp_type="moe",
        num_experts=4,
        top_k_experts=2,
        sliding_window=8,
    )
    moe = SeetalLLM(moe_cfg)
    moe_out = moe(x, targets=y)
    assert torch.isfinite(moe_out["loss"])
    assert float(moe_out["aux_loss"].item()) > 0.0
    print("[OK] Sparse MoE + Sliding Window | params:", moe.count_parameters())

    # 3. OWN-TECH #1: Entropy-gated adaptive loop (inference)
    loop_cfg = SeetalConfig(
        vocab_size=256,
        dim=64,
        layers=2,
        heads=4,
        kv_heads=2,
        hidden=128,
        max_seq_len=32,
        entropy_gated_loops=True,
        entropy_threshold=0.0,  # force extra loop to verify path
        max_adaptive_loops=3,
    )
    loop_model = SeetalLLM(loop_cfg).eval()
    with torch.no_grad():
        lout = loop_model(x[:, :8], return_diagnostics=True)
    assert lout["diagnostics"]["loops_used"] == 3
    print("[OK] OWN-TECH #1 Entropy-Gated Loop | loops_used:", lout["diagnostics"]["loops_used"])

    # 4. KV-cached generation + OWN-TECH #3 confidence trace
    gen, ents = model.generate(x[:1, :4], max_new_tokens=6, temperature=0.0, return_confidence=True)
    assert gen.shape == (1, 10)
    assert ents is not None and len(ents) == 6
    print("[OK] KV-cached generate + entropy trace | shape:", tuple(gen.shape))

    # 5. Uncapped Net2Net growth via bridge.py
    big_cfg = SeetalConfig(
        vocab_size=512,
        dim=128,
        layers=4,
        heads=4,
        kv_heads=2,
        hidden=256,
        max_seq_len=64,
        qk_norm=True,
        mtp_tokens=2,
    )
    grown = grow_model(model, big_cfg)
    assert grown.count_parameters() > model.count_parameters()
    gout = grown(x, targets=y)
    assert torch.isfinite(gout["loss"])
    print("[OK] bridge.py Net2Net growth | new params:", grown.count_parameters())

    # 6. WSD schedule + BPB metric
    tcfg = TrainConfig(max_steps=100, schedule="wsd", lr=3e-4, min_lr=3e-5, avg_bytes_per_token=2.2)
    lr_mid = compute_lr(50, tcfg)
    lr_end = compute_lr(99, tcfg)
    bpb = compute_bpb(3.2311, tcfg.avg_bytes_per_token)
    assert lr_mid == 3e-4 and lr_end < lr_mid and bpb is not None
    print(f"[OK] WSD lr_mid={lr_mid:.2e} lr_end={lr_end:.2e} | BPB={bpb:.3f}")

    print("ALL SEETAL-LLM v3 SMOKE TESTS PASSED.")


if __name__ == "__main__":
    main()
