"""bridge.py — seetal-llm (v1, NumPy) aur seetal-llm-2 (v2, PyTorch) ko jodta hai.

Arjun: *"dono llm ko connect rakh taki ek baada llm ban jaye"*

## Idea — model growth (zero-padding)

v1 ke weights ko **pad** karke v2 banao: dim 64 -> 128, heads 4 -> 8,
kv_heads 1 -> 2, layers 3 -> 4, hidden 176 -> 192.

Agar padding theek se ki jaye to v2 ka output **v1 ke barabar** aata hai
(function-preserving growth — Net2Net idea, Chen et al. 2016
arXiv:1511.05641). Uske baad v2 ko aage train karo — v1 ka seekha hua
kho nahi jaata.

## Kya-kya dhyaan

1. **RoPE convention alag hai** — v1 half-split (Llama style: pairs
   (i, i+d/2)), v2 interleaved (pairs (2i, 2i+1)). Isliye q/k ke
   head_dim rows ko permute karna padta hai.
2. **RMSNorm** — zeros add karne se rms sqrt(2) se chhota ho jaata hai,
   isliye norm ka weight 1/sqrt(2) se scale karna padta hai.
3. **SwiGLU order** — v1 me `a=w1` (linear), `b=w3` (swish). v2 me
   `gate` swish hota hai, `up` linear -> w3 -> gate, w1 -> up.
4. **Weight layout** — v1 `h @ wq` (in, out); torch Linear (out, in) -> .T.
5. **Extra layer** — o_proj aur down ko zero -> block identity.
"""
from __future__ import annotations

import numpy as np
import torch

from seetal_llm_2.model import SEETAL2, ModelConfig


def read_v1(path):
    """v1 ka npz checkpoint padho -> (meta, weights)."""
    d = np.load(path)
    mt = d["_meta"]
    meta = {
        "vocab_size": int(mt[0]), "d_model": int(mt[1]), "n_heads": int(mt[2]),
        "n_kv_heads": int(mt[3]), "n_layers": int(mt[4]), "max_len": int(mt[5]),
    }
    w = {k: d[k] for k in d.keys() if k != "_meta"}
    return meta, w


def _hidden_from_weights(w):
    return int(w["L0.w1"].shape[1])


def _perm_half_to_interleaved(dh):
    """v1 (half-split) -> v2 (interleaved) ka index map."""
    half = dh // 2
    p = []
    for i in range(half):
        p.append(i)
        p.append(i + half)
    return p


def grow_config(meta, w, layers_extra=1):
    d = meta["d_model"]
    dh = d // meta["n_heads"]
    hd = _hidden_from_weights(w)
    hidden = ((hd + 63) // 64) * 64
    return ModelConfig(
        vocab_size=meta["vocab_size"],
        dim=2 * d, heads=2 * meta["n_heads"], kv_heads=2 * meta["n_kv_heads"],
        layers=meta["n_layers"] + layers_extra, hidden=hidden,
        max_seq_len=meta["max_len"], tie_weights=False)


def expand(v1_path, layers_extra=1):
    """v1 checkpoint -> v2 SEETAL2 (function-preserving growth)."""
    meta, w = read_v1(v1_path)
    cfg = grow_config(meta, w, layers_extra)
    m = SEETAL2(cfg)
    sd = m.state_dict()

    d = meta["d_model"]
    dh = d // meta["n_heads"]
    L = meta["n_layers"]
    P = _perm_half_to_interleaved(dh)
    inv_sqrt2 = 2 ** -0.5

    with torch.no_grad():
        # embedding + lm_head (tie nahi — v1 me wout alag hai)
        sd["embed.weight"].zero_()
        sd["embed.weight"][:, :d] = torch.from_numpy(w["tok_emb"].astype("float32"))
        sd["lm_head.weight"].zero_()
        sd["lm_head.weight"][:, :d] = torch.from_numpy(w["wout"].astype("float32"))

        # final norm — 1/sqrt(2) scale (zeros se rms badalta hai)
        sd["norm.weight"].zero_()
        sd["norm.weight"][:d] = torch.from_numpy(w["nf_g"].astype("float32")) * inv_sqrt2

        for i in range(L):
            p = f"L{i}."
            pre = f"blocks.{i}."
            # norms
            for nm, key in (("norm1.weight", "n1_g"), ("norm2.weight", "n2_g")):
                sd[pre + nm].zero_()
                sd[pre + nm][:d] = torch.from_numpy(w[p + key].astype("float32")) * inv_sqrt2

            wq = torch.from_numpy(w[p + "wq"].astype("float32")).T   # (out,in)
            wk = torch.from_numpy(w[p + "wk"].astype("float32")).T
            wv = torch.from_numpy(w[p + "wv"].astype("float32")).T
            wo = torch.from_numpy(w[p + "wo"].astype("float32")).T

            # q_proj: v1 heads -> v2 heads 0..h-1, head_dim permuted
            q = torch.zeros_like(sd[pre + "attn.q_proj.weight"])
            for h in range(meta["n_heads"]):
                for k in range(dh):
                    q[h * dh + k, :d] = wq[h * dh + P[k], :]
            sd[pre + "attn.q_proj.weight"].copy_(q)

            # k_proj: v1 ka 1 kv head -> v2 kv head 0 (permuted)
            kk = torch.zeros_like(sd[pre + "attn.k_proj.weight"])
            for k in range(dh):
                kk[k, :d] = wk[P[k], :]
            sd[pre + "attn.k_proj.weight"].copy_(kk)

            # v_proj: no rotation -> no perm
            vv = torch.zeros_like(sd[pre + "attn.v_proj.weight"])
            vv[:dh, :d] = wv[:dh, :]
            sd[pre + "attn.v_proj.weight"].copy_(vv)

            # o_proj: (dim, heads*dh) — v1 wo.T top-left
            o = torch.zeros_like(sd[pre + "attn.o_proj.weight"])
            o[:d, :d] = wo
            sd[pre + "attn.o_proj.weight"].copy_(o)

            # SwiGLU: v1 w1=linear(a) -> up ; w3=swish(b) -> gate ; w2 -> down
            g = torch.zeros_like(sd[pre + "mlp.gate.weight"])
            g[:w[p + "w3"].shape[1], :d] = torch.from_numpy(w[p + "w3"].astype("float32")).T
            sd[pre + "mlp.gate.weight"].copy_(g)

            u = torch.zeros_like(sd[pre + "mlp.up.weight"])
            u[:w[p + "w1"].shape[1], :d] = torch.from_numpy(w[p + "w1"].astype("float32")).T
            sd[pre + "mlp.up.weight"].copy_(u)

            dn = torch.zeros_like(sd[pre + "mlp.down.weight"])
            dn[:d, :w[p + "w2"].shape[0]] = torch.from_numpy(w[p + "w2"].astype("float32")).T
            sd[pre + "mlp.down.weight"].copy_(dn)

        # extra layers -> identity (o_proj = 0, down = 0)
        for i in range(L, cfg.layers):
            pre = f"blocks.{i}."
            sd[pre + "attn.o_proj.weight"].zero_()
            sd[pre + "mlp.down.weight"].zero_()

    m.load_state_dict(sd)
    return m


__all__ = ["read_v1", "grow_config", "expand"]
