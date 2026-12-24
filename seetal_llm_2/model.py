"""model.py — SEETAL-LLM-2 ka PyTorch transformer.

v1 (NumPy) se kya naya:
  + RoPE (rotary position embedding) — v1 me seekha hua position embedding tha
  + GQA (grouped-query attention)     — v1 me MHA tha
  + SwiGLU (gated MLP)                — v1 me plain GELU MLP tha
  + KV cache (incremental decode)     — v1 me har token par poora forward
  + weight tying (embed = lm_head)    — params bachte hain
  + torch.compile support (optional)

Reference: Radford et al. 2019 (GPT-2), Su et al. 2021 (RoPE, arXiv:2104.09864),
Shazeer 2020 (GLU variants, arXiv:2002.05202), Ainslie et al. 2023 (GQA,
arXiv:2305.13245).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import torch
import torch.nn as nn
import torch.nn.functional as F

# torch CPU threads — 24 Dec 2026 dobara naapa:
#   1 CPU par model step: threads 1 = 40ms, 2 = 46ms, 4 = 53ms
#   -> 1 CPU par zyada threads OVERHEAD hai, dheema.
#   (Pehla naap "threads 4 tez" ek stuck node process ki wajah se galat tha —
#     woh 58.8% CPU kha raha tha, kill kiya.)
# Ab cpu_count ke hisaab se: 1 CPU -> 1 thread.
import os as _os
_cpus = _os.cpu_count() or 1
if torch.get_num_threads() != _cpus:
    try:
        torch.set_num_threads(_cpus)
    except Exception:
        pass


@dataclass
class ModelConfig:
    vocab_size: int = 2000
    dim: int = 128
    layers: int = 4
    heads: int = 4
    kv_heads: int = 2
    hidden: int = 256            # SwiGLU ke andar ka dimension
    max_seq_len: int = 128
    rope_theta: float = 10000.0
    dropout: float = 0.0
    tie_weights: bool = True
    # QK-Norm (24 Dec 2026 research — IMU-1 arXiv:2602.02522):
    # Q aur K ko per-head RMS-normalize karo -> attention logits bounded,
    # softmax saturate nahi hota, activation kurtosis girta hai.
    # Paper: sabse bada individual architectural gain (-0.63% train loss).
    qk_norm: bool = False
    # MLP ka type — "swiglu" (default, v1/v2) ya "relu2"
    # (modded-nanogpt speedrun: ReLU² — ReLU ka square, gate nahi)
    mlp: str = "swiglu"
    # Looped transformer (GLM-5.4, BabyLM 2026): wahi blocks kai baar —
    # naye params nahi, zyada "soch". 1 = normal, 2 = do baar.
    loops: int = 1

    def __post_init__(self):
        if self.dim % self.heads != 0:
            raise ValueError(f"dim {self.dim} heads {self.heads} se divide nahi hota")
        if self.kv_heads <= 0 or self.heads % self.kv_heads != 0:
            raise ValueError("heads % kv_heads == 0 hona chahiye")


class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x):
        rms = x.pow(2).mean(-1, keepdim=True).add(self.eps).sqrt()
        return x / rms * self.weight


def rope_cache(max_seq: int, head_dim: int, theta: float, device=None):
    """cos/sin cache — (max_seq, head_dim). RoPE ke liye."""
    freqs = 1.0 / (theta ** (torch.arange(0, head_dim, 2, device=device).float() / head_dim))
    t = torch.arange(max_seq, device=device).float()
    ang = torch.outer(t, freqs)                      # (T, head_dim/2)
    return ang.cos(), ang.sin()


def apply_rope(x, cos, sin):
    """x: (B, H, T, D). cos/sin: (T, D/2) — caller ne T ke liye slice kar diya."""
    x1, x2 = x[..., ::2], x[..., 1::2]
    c, s = cos.unsqueeze(0).unsqueeze(0), sin.unsqueeze(0).unsqueeze(0)
    out = torch.empty_like(x)
    out[..., ::2] = x1 * c - x2 * s
    out[..., 1::2] = x1 * s + x2 * c
    return out


class Attention(nn.Module):
    """GQA + RoPE + optional KV cache."""

    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.heads = cfg.heads
        self.kv_heads = cfg.kv_heads
        self.head_dim = cfg.dim // cfg.heads
        self.q_proj = nn.Linear(cfg.dim, cfg.heads * self.head_dim, bias=False)
        self.k_proj = nn.Linear(cfg.dim, cfg.kv_heads * self.head_dim, bias=False)
        self.v_proj = nn.Linear(cfg.dim, cfg.kv_heads * self.head_dim, bias=False)
        self.o_proj = nn.Linear(cfg.dim, cfg.dim, bias=False)
        self.qk_norm = bool(getattr(cfg, "qk_norm", False))
        if self.qk_norm:
            self.q_norm = RMSNorm(self.head_dim)
            self.k_norm = RMSNorm(self.head_dim)

    def forward(self, x, cos, sin, cache=None, return_cache=False):
        B, T, D = x.shape
        q = self.q_proj(x).view(B, T, self.heads, self.head_dim).transpose(1, 2)
        k = self.k_proj(x).view(B, T, self.kv_heads, self.head_dim).transpose(1, 2)
        v = self.v_proj(x).view(B, T, self.kv_heads, self.head_dim).transpose(1, 2)

        if self.qk_norm:
            # per-head RMS norm — softmax saturation se bachao
            q = self.q_norm(q)
            k = self.k_norm(k)

        # RoPE — cache ho to offset se position
        # BUG THA: cos[:T] liya tha -> cache me purani position aa jaati thi.
        offset = cache[0].shape[2] if cache is not None else 0
        c = cos[offset:offset + T]
        s = sin[offset:offset + T]
        q = apply_rope(q, c, s)
        k = apply_rope(k, c, s)

        if cache is not None:
            k = torch.cat([cache[0], k], dim=2)
            v = torch.cat([cache[1], v], dim=2)
        new_cache = (k, v)

        rep = self.heads // self.kv_heads
        kk = k.repeat_interleave(rep, dim=1) if rep > 1 else k
        vv = v.repeat_interleave(rep, dim=1) if rep > 1 else v

        Tq, Tk = T, kk.shape[2]
        att = F.scaled_dot_product_attention(q, kk, vv, is_causal=(Tq == Tk))
        if Tq != Tk:      # cache ke saath causal mask
            m = torch.tril(torch.ones(Tq, Tk, dtype=torch.bool, device=x.device),
                           diagonal=Tk - Tq)
            att = F.scaled_dot_product_attention(q, kk, vv, attn_mask=m)

        out = att.transpose(1, 2).contiguous().view(B, T, D)
        out = self.o_proj(out)
        return (out, new_cache) if return_cache else out


class SwiGLU(nn.Module):
    def __init__(self, dim: int, hidden: int):
        super().__init__()
        self.gate = nn.Linear(dim, hidden, bias=False)
        self.up = nn.Linear(dim, hidden, bias=False)
        self.down = nn.Linear(hidden, dim, bias=False)

    def forward(self, x):
        return self.down(F.silu(self.gate(x)) * self.up(x))


class ReLU2MLP(nn.Module):
    """ReLU² — modded-nanogpt speedrun ka MLP (gate nahi, ek hi up)."""

    def __init__(self, dim: int, hidden: int):
        super().__init__()
        self.up = nn.Linear(dim, hidden, bias=False)
        self.down = nn.Linear(hidden, dim, bias=False)

    def forward(self, x):
        return self.down(F.relu(self.up(x)).square())


class Block(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.norm1 = RMSNorm(cfg.dim)
        self.attn = Attention(cfg)
        self.norm2 = RMSNorm(cfg.dim)
        if getattr(cfg, "mlp", "swiglu") == "relu2":
            self.mlp = ReLU2MLP(cfg.dim, cfg.hidden)
        else:
            self.mlp = SwiGLU(cfg.dim, cfg.hidden)

    def forward(self, x, cos, sin, cache=None, return_cache=False):
        if return_cache:
            h, new_cache = self.attn(self.norm1(x), cos, sin, cache, return_cache=True)
        else:
            h, new_cache = self.attn(self.norm1(x), cos, sin, cache), None
        x = x + h
        x = x + self.mlp(self.norm2(x))
        return (x, new_cache) if return_cache else x


class SEETAL2(nn.Module):
    def __init__(self, cfg: ModelConfig):
        super().__init__()
        self.cfg = cfg
        self.embed = nn.Embedding(cfg.vocab_size, cfg.dim)
        self.blocks = nn.ModuleList([Block(cfg) for _ in range(cfg.layers)])
        self.norm = RMSNorm(cfg.dim)
        self.lm_head = nn.Linear(cfg.dim, cfg.vocab_size, bias=False)
        if cfg.tie_weights:
            self.lm_head.weight = self.embed.weight

        cos, sin = rope_cache(cfg.max_seq_len, cfg.dim // cfg.heads, cfg.rope_theta)
        self.register_buffer("cos", cos, persistent=False)
        self.register_buffer("sin", sin, persistent=False)

        self.apply(self._init)
        # residual projection ko chhota init (GPT-2 trick)
        for name, p in self.named_parameters():
            if name.endswith("o_proj.weight") or name.endswith("down.weight"):
                nn.init.normal_(p, mean=0.0, std=0.02 / math.sqrt(2 * cfg.layers))

    @staticmethod
    def _init(m):
        if isinstance(m, nn.Linear):
            nn.init.normal_(m.weight, mean=0.0, std=0.02)
            if m.bias is not None:
                nn.init.zeros_(m.bias)
        elif isinstance(m, nn.Embedding):
            nn.init.normal_(m.weight, mean=0.0, std=0.02)

    def n_params(self):
        seen, total = set(), 0
        for p in self.parameters():
            if id(p) not in seen:
                seen.add(id(p)); total += p.numel()
        return total

    def forward(self, ids, targets=None):
        B, T = ids.shape
        if T > self.cfg.max_seq_len:
            raise ValueError(f"seq {T} > max_seq_len {self.cfg.max_seq_len}")
        x = self.embed(ids)
        for _ in range(self.cfg.loops):
            for blk in self.blocks:
                x = blk(x, self.cos, self.sin)
        x = self.norm(x)
        logits = self.lm_head(x)
        if targets is None:
            return logits
        loss = F.cross_entropy(logits.reshape(-1, logits.size(-1)),
                               targets.reshape(-1))
        return logits, loss

    def forward_with_cache(self, ids, cache=None):
        """Incremental — cache ke saath. (logits, new_cache)"""
        B, T = ids.shape
        x = self.embed(ids)
        new_caches = []
        for _ in range(self.cfg.loops):
            for i, blk in enumerate(self.blocks):
                # BUG THA: cache[i] — loops>1 me dono loop wahi index lete.
                # Sahi: new_caches ki lambai = (loop*blocks + i).
                c = None if cache is None else cache[len(new_caches)]
                x, nc = blk(x, self.cos, self.sin, c, return_cache=True)
                new_caches.append(nc)
        x = self.norm(x)
        return self.lm_head(x), new_caches

    @torch.no_grad()
    def generate(self, ids, max_new_tokens=32, temperature=1.0, top_k=None):
        """KV cache ke saath generate."""
        ids = ids.clone()
        if ids.shape[1] >= self.cfg.max_seq_len:
            return ids
        logits, cache = self.forward_with_cache(ids)
        for _ in range(max_new_tokens):
            nxt_logits = logits[:, -1, :] / max(temperature, 1e-6)
            if top_k:
                v, _ = torch.topk(nxt_logits, min(top_k, nxt_logits.size(-1)))
                nxt_logits[nxt_logits < v[:, [-1]]] = float("-inf")
            probs = F.softmax(nxt_logits, dim=-1)
            nxt = torch.multinomial(probs, num_samples=1)
            ids = torch.cat([ids, nxt], dim=1)
            if ids.shape[1] >= self.cfg.max_seq_len:
                break
            logits, cache = self.forward_with_cache(nxt, cache)
        return ids

    @torch.no_grad()
    def forward_adaptive(self, ids, entropy_threshold=2.0, max_loops=None):
        """Entropy-gated loop — apna idea (OWN-TECH ①).

        Pass 1 chalao -> har token ki entropy naapo.
        Agar sequence ki mean entropy threshold se zyada ho -> ek aur loop.
        Confident sequence: 1 pass (sasta). Mushkil: 2 pass (zyada soch).
        Returns: (logits, passes_used)
        """
        if not hasattr(self, "_logits_from_x"):
            pass
        x = self.embed(ids)
        passes = 0
        max_loops = max_loops or self.cfg.loops
        for _ in range(max_loops):
            for blk in self.blocks:
                x = blk(x, self.cos, self.sin)
            passes += 1
            logits = self.lm_head(self.norm(x))
            # per-token entropy (nats)
            p = torch.softmax(logits, dim=-1)
            ent = -(p * p.clamp_min(1e-12).log()).sum(-1)     # (B, T)
            if float(ent.mean()) < entropy_threshold:
                break
        return logits, passes

    def save(self, path):
        torch.save({"cfg": self.cfg.__dict__, "state": self.state_dict()}, path)

    @classmethod
    def load(cls, path):
        d = torch.load(path, map_location="cpu", weights_only=False)
        m = cls(ModelConfig(**d["cfg"]))
        m.load_state_dict(d["state"])
        return m


__all__ = ["ModelConfig", "SEETAL2", "RMSNorm", "Attention", "SwiGLU", "ReLU2MLP",
           "Block", "rope_cache", "apply_rope"]
