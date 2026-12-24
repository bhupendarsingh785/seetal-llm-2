"""
SEETAL-LLM v3 — Uncapped function-preserving model growth (Net2Net / zero-padding).

Lets you grow an existing checkpoint to a larger:
- vocab_size
- dim
- layers (appends identity-initialized residual blocks)
- hidden (SwiGLU / expert intermediate width)
- heads / kv_heads
- max_seq_len (via RoPE dynamic cache)

So scaling never starts from zero.
"""

from __future__ import annotations

import warnings
from typing import Dict

import torch

from .model import SeetalConfig, SeetalLLM


def _copy_overlap(dst: torch.Tensor, src: torch.Tensor) -> None:
    if dst.ndim != src.ndim:
        raise ValueError(f"Rank mismatch: dst {dst.shape} vs src {src.shape}")
    slices = tuple(slice(0, min(d, s)) for d, s in zip(dst.shape, src.shape))
    dst[slices].copy_(src[slices])


def grow_model(src_model: SeetalLLM, dst_cfg: SeetalConfig) -> SeetalLLM:
    """
    Creates a larger SeetalLLM initialized from `src_model` weights.
    Extra dimensions are zero-padded; extra transformer layers have zero-initialized
    output projections (`o_proj`, `w_down`) so new layers initially act as pure identity
    residual passes, preserving the source model's function closely at step 0.
    """
    src_cfg = src_model.cfg
    if dst_cfg.vocab_size < src_cfg.vocab_size:
        raise ValueError("dst_cfg.vocab_size must be >= src_cfg.vocab_size")
    if dst_cfg.dim < src_cfg.dim:
        raise ValueError("dst_cfg.dim must be >= src_cfg.dim")
    if dst_cfg.layers < src_cfg.layers:
        raise ValueError("dst_cfg.layers must be >= src_cfg.layers")
    if dst_cfg.hidden < src_cfg.hidden:
        raise ValueError("dst_cfg.hidden must be >= src_cfg.hidden")

    # 24 Dec 2026 — exact preservation ke liye head_dim aur GQA n_rep same rehne chahiye.
    # head_dim badle -> RoPE freq badalti hai; n_rep badle -> head->kv mapping badalta hai.
    if dst_cfg.head_dim != src_cfg.head_dim:
        warnings.warn(
            f"grow_model: head_dim {src_cfg.head_dim} -> {dst_cfg.head_dim} — "
            "RoPE frequencies change, so logits are NOT exactly preserved. "
            "Grow heads/kv_heads along with dim to keep head_dim same.",
            stacklevel=2,
        )
    if (dst_cfg.heads // dst_cfg.kv_heads) != (src_cfg.heads // src_cfg.kv_heads):
        warnings.warn(
            f"grow_model: GQA n_rep {src_cfg.heads // src_cfg.kv_heads} -> "
            f"{dst_cfg.heads // dst_cfg.kv_heads} — head->kv mapping changes, "
            "logits are NOT exactly preserved. Grow kv_heads with heads.",
            stacklevel=2,
        )

    dst_model = SeetalLLM(dst_cfg)
    src_sd: Dict[str, torch.Tensor] = src_model.state_dict()
    dst_sd: Dict[str, torch.Tensor] = dst_model.state_dict()

    with torch.no_grad():
        # Copy overlapping weights for shared components
        for key, dst_tensor in dst_sd.items():
            if key in src_sd:
                if dst_tensor.shape == src_sd[key].shape:
                    dst_tensor.copy_(src_sd[key])
                else:
                    dst_tensor.zero_()
                    _copy_overlap(dst_tensor, src_sd[key])
            elif key.startswith("blocks."):
                # Newly added layer -> make residual outputs zero so it starts as identity
                parts = key.split(".")
                layer_idx = int(parts[1])
                if layer_idx >= src_cfg.layers:
                    if key.endswith("o_proj.weight") or key.endswith("w_down.weight"):
                        dst_tensor.zero_()

        # BUG FIX (24 Dec 2026): RMSNorm dim growth.
        # Zeros pad karne se rms chhota ho jata hai: rms_new = rms_old*sqrt(d1/d2)
        # -> output sqrt(d2/d1) guna bada. Copied weight ko sqrt(d1/d2) se scale
        # karo (v2 bridge jaisa) — warna logits diff ~0.24-0.36.
        for name, param in dst_model.named_parameters():
            if "norm.weight" in name:
                if name in src_sd and param.shape != src_sd[name].shape:
                    d1 = int(src_sd[name].shape[0])
                    d2 = int(param.shape[0])
                    param.fill_(1.0)
                    _copy_overlap(param, src_sd[name])
                    param[:d1] *= (d1 / d2) ** 0.5

        if dst_cfg.tie_weights:
            if not src_cfg.tie_weights:
                warnings.warn(
                    "grow_model: src tie_weights=False, dst tie_weights=True — "
                    "lm_head weight tok_emb se tie ho jayega, logits preserve nahi honge.",
                    stacklevel=2,
                )
            dst_model.lm_head.weight = dst_model.tok_emb.weight

    return dst_model


# ---------------------------------------------------------------------------
# v2 -> v3 bridge (24 Dec 2026) — "ekikrit": v2 ke checkpoint v3 me chalein.
# v2 = seetal_llm_2. Naam alag hain (embed->tok_emb, norm1->attn_norm,
# mlp.gate->mlp.w_gate) aur v2 ka RoPE interleaved hai, v3 ka half-split —
# isliye q_proj/k_proj ke rows per-head permute karne padte hain.
# ---------------------------------------------------------------------------

def _interleaved_to_halfsplit(weight: torch.Tensor, head_dim: int) -> torch.Tensor:
    """(n_heads*head_dim, dim) ke rows ko [even, odd] kram me badlo (per head)."""
    n = weight.shape[0] // head_dim
    w = weight.view(n, head_dim, -1)
    perm = torch.cat([torch.arange(0, head_dim, 2), torch.arange(1, head_dim, 2)])
    return w[:, perm, :].reshape(-1, w.shape[-1]).contiguous()


def state_v2_to_v3(state: Dict[str, torch.Tensor], dst_cfg: SeetalConfig) -> Dict[str, torch.Tensor]:
    """v2 state_dict -> v3 state_dict (naam + RoPE permutation)."""
    out: Dict[str, torch.Tensor] = {}
    for k, v in state.items():
        if k == "embed.weight":
            nk = "tok_emb.weight"
        elif k.endswith(".norm1.weight"):
            nk = k[: -len(".norm1.weight")] + ".attn_norm.weight"
        elif k.endswith(".norm2.weight"):
            nk = k[: -len(".norm2.weight")] + ".mlp_norm.weight"
        elif k.endswith(".mlp.gate.weight"):
            nk = k[: -len(".mlp.gate.weight")] + ".mlp.w_gate.weight"
        elif k.endswith(".mlp.up.weight"):
            nk = k[: -len(".mlp.up.weight")] + ".mlp.w_up.weight"
        elif k.endswith(".mlp.down.weight"):
            nk = k[: -len(".mlp.down.weight")] + ".mlp.w_down.weight"
        else:
            nk = k
        if k.endswith(".attn.q_proj.weight") or k.endswith(".attn.k_proj.weight"):
            v = _interleaved_to_halfsplit(v, dst_cfg.head_dim)
        out[nk] = v
    return out


def v2_config_to_v3(cfg_v2: Dict[str, object], **over) -> SeetalConfig:
    """v2 ModelConfig dict -> v3 SeetalConfig."""
    mlp = str(cfg_v2.get("mlp", "swiglu"))
    if mlp != "swiglu":
        raise ValueError(f"v2 mlp={mlp!r} ka v3 me conversion nahi (v3: swiglu/moe)")
    kw = dict(
        vocab_size=int(cfg_v2["vocab_size"]), dim=int(cfg_v2["dim"]),
        layers=int(cfg_v2["layers"]), heads=int(cfg_v2["heads"]),
        kv_heads=int(cfg_v2["kv_heads"]), hidden=int(cfg_v2["hidden"]),
        max_seq_len=int(cfg_v2["max_seq_len"]), rope_theta=float(cfg_v2["rope_theta"]),
        dropout=float(cfg_v2.get("dropout", 0.0)),
        tie_weights=bool(cfg_v2.get("tie_weights", True)),
        qk_norm=bool(cfg_v2.get("qk_norm", False)),
    )
    kw.update(over)
    return SeetalConfig(**kw)


def load_v2_into_v3(path: str, **over) -> SeetalLLM:
    """v2 checkpoint (seetal_llm_2 ka model.pt) ko v3 model me load karo."""
    ckpt = torch.load(path, map_location="cpu", weights_only=False)
    cfg = v2_config_to_v3(ckpt["cfg"], **over)
    model = SeetalLLM(cfg)
    model.load_state_dict(state_v2_to_v3(ckpt["state"], cfg))
    return model
