"""
SEETAL-LLM v3 — Modern, uncapped PyTorch Transformer architecture.

Direct evolution of seetal-llm-2:
- Preserves core v2 DNA: RMSNorm, RoPE, GQA, SwiGLU, KV cache, QK-Norm,
  tie_weights, and looped transformer depth.
- Adds frontier upgrades with zero hard-coded scaling caps:
  * Dynamic NTK / YaRN-ready RoPE scaling for arbitrary context lengths
  * PyTorch native SDPA (FlashAttention / Memory-Efficient on GPU)
  * Optional Sliding Window Attention mask for long contexts
  * Optional Sparse Mixture of Experts (MoE) with top-k routing, load-balancing
    auxiliary loss, and router z-loss
  * OWN-TECH #1: Entropy-Gated Adaptive Looping (extra depth only on hard tokens)
  * OWN-TECH #3: Predictive/Semantic-Entropy self-check helper
  * Optional Multi-Token Prediction (MTP) auxiliary heads
  * Optional activation checkpointing for very large models / contexts
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.checkpoint import checkpoint as grad_checkpoint


@dataclass
class SeetalConfig:
    # Core dimensions (no hard-coded upper limits)
    vocab_size: int = 2000
    dim: int = 128
    layers: int = 4
    heads: int = 4
    kv_heads: int = 2
    hidden: int = 256
    max_seq_len: int = 128

    # Normalization & stability
    norm_eps: float = 1e-6
    qk_norm: bool = True  # Best measured combo with WSD in v2 ablation
    tie_weights: bool = True
    dropout: float = 0.0
    resid_scale: float = 1.0

    # Rotary Position Embeddings (uncapped context extension)
    rope_theta: float = 10000.0
    rope_scale_type: str = "none"  # "none" | "linear" | "ntk"
    rope_scale_factor: float = 1.0

    # Long-context attention
    sliding_window: Optional[int] = None  # None = full causal attention

    # MLP / Sparse MoE
    mlp_type: str = "swiglu"  # "swiglu" | "moe"
    num_experts: int = 4
    top_k_experts: int = 2
    moe_aux_loss_coef: float = 0.01
    moe_z_loss_coef: float = 1e-4

    # OWN-TECH #1: Adaptive looped transformer depth
    loops: int = 1
    entropy_gated_loops: bool = False
    entropy_threshold: float = 1.5  # nats; loop only when token uncertainty exceeds this
    max_adaptive_loops: int = 3

    # Multi-Token Prediction (DeepSeek-V3 style auxiliary objective)
    mtp_tokens: int = 0  # 0 = standard next-token; >=1 adds auxiliary future-token heads
    mtp_loss_coef: float = 0.1

    # Memory optimization
    grad_checkpointing: bool = False

    def __post_init__(self) -> None:
        if self.dim % self.heads != 0:
            raise ValueError(f"dim ({self.dim}) must be divisible by heads ({self.heads})")
        if self.heads % self.kv_heads != 0:
            raise ValueError(f"heads ({self.heads}) must be divisible by kv_heads ({self.kv_heads})")
        head_dim = self.dim // self.heads
        if head_dim % 2 != 0:
            raise ValueError(f"head_dim ({head_dim}) must be even for RoPE")
        if self.mlp_type == "moe":
            if self.num_experts < 2:
                raise ValueError("num_experts must be >= 2 when mlp_type='moe'")
            if not (1 <= self.top_k_experts <= self.num_experts):
                raise ValueError("top_k_experts must be in [1, num_experts]")

    @property
    def head_dim(self) -> int:
        return self.dim // self.heads

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class RMSNorm(nn.Module):
    def __init__(self, dim: int, eps: float = 1e-6) -> None:
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        orig_dtype = x.dtype
        x_f = x.float()
        normed = x_f * torch.rsqrt(x_f.pow(2).mean(dim=-1, keepdim=True) + self.eps)
        return (normed.to(orig_dtype)) * self.weight


class RotaryEmbedding(nn.Module):
    """Dynamic RoPE cache supporting linear or NTK-aware scaling to arbitrary lengths."""

    def __init__(
        self,
        head_dim: int,
        max_seq_len: int = 128,
        theta: float = 10000.0,
        scale_type: str = "none",
        scale_factor: float = 1.0,
    ) -> None:
        super().__init__()
        self.head_dim = head_dim
        self.base_theta = theta
        self.scale_type = scale_type
        self.scale_factor = max(1.0, float(scale_factor))

        if scale_type == "ntk" and self.scale_factor > 1.0:
            # NTK-aware base adjustment preserves high-frequency local resolution
            effective_theta = theta * (self.scale_factor ** (head_dim / (head_dim - 2)))
        else:
            effective_theta = theta

        inv_freq = 1.0 / (effective_theta ** (torch.arange(0, head_dim, 2, dtype=torch.float32) / head_dim))
        self.register_buffer("inv_freq", inv_freq, persistent=False)
        self._cached_len = 0
        self._cos: torch.Tensor
        self._sin: torch.Tensor
        self._build_cache(max_seq_len)

    def _build_cache(self, seq_len: int) -> None:
        t = torch.arange(seq_len, device=self.inv_freq.device, dtype=torch.float32)
        if self.scale_type == "linear" and self.scale_factor > 1.0:
            t = t / self.scale_factor
        freqs = torch.outer(t, self.inv_freq)
        emb = torch.cat((freqs, freqs), dim=-1)
        self.register_buffer("_cos", emb.cos()[None, None, :, :], persistent=False)
        self.register_buffer("_sin", emb.sin()[None, None, :, :], persistent=False)
        self._cached_len = seq_len

    def get_cos_sin(self, seq_len: int, offset: int = 0, dtype: torch.dtype = torch.float32) -> Tuple[torch.Tensor, torch.Tensor]:
        needed = offset + seq_len
        if needed > self._cached_len or self._cos.device != self.inv_freq.device:
            self._build_cache(max(needed, self._cached_len * 2 if self._cached_len else needed))
        cos = self._cos[:, :, offset:needed, :].to(dtype=dtype)
        sin = self._sin[:, :, offset:needed, :].to(dtype=dtype)
        return cos, sin


def _rotate_half(x: torch.Tensor) -> torch.Tensor:
    half = x.shape[-1] // 2
    x1 = x[..., :half]
    x2 = x[..., half:]
    return torch.cat((-x2, x1), dim=-1)


def apply_rope(q: torch.Tensor, k: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
    return (q * cos) + (_rotate_half(q) * sin), (k * cos) + (_rotate_half(k) * sin)


class KVCache:
    """Dynamic per-layer KV cache with O(1) slice updates."""

    def __init__(self, num_layers: int) -> None:
        self.keys: List[Optional[torch.Tensor]] = [None] * num_layers
        self.values: List[Optional[torch.Tensor]] = [None] * num_layers
        # BUG FIX (24 Dec 2026): start position — forward ke shuru me ek baar set
        # hota hai. Pehle har layer apna offset kv_cache.seq_len se leti thi, jo
        # layer 0 ke cache update ke baad badal jata tha -> layer >=1 ka RoPE
        # position galat (one-token decode me logits diff 0.038).
        self.start: Optional[int] = None

    @property
    def seq_len(self) -> int:
        first = self.keys[0]
        return 0 if first is None else int(first.shape[2])

    def update(self, layer_idx: int, k: torch.Tensor, v: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        prev_k = self.keys[layer_idx]
        prev_v = self.values[layer_idx]
        if prev_k is None or prev_v is None:
            self.keys[layer_idx] = k
            self.values[layer_idx] = v
        else:
            self.keys[layer_idx] = torch.cat((prev_k, k), dim=2)
            self.values[layer_idx] = torch.cat((prev_v, v), dim=2)
        return self.keys[layer_idx], self.values[layer_idx]  # type: ignore[return-value]


class GQAAttention(nn.Module):
    def __init__(self, cfg: SeetalConfig, layer_idx: int) -> None:
        super().__init__()
        self.layer_idx = layer_idx
        self.heads = cfg.heads
        self.kv_heads = cfg.kv_heads
        self.head_dim = cfg.head_dim
        self.n_rep = cfg.heads // cfg.kv_heads
        self.dropout = cfg.dropout
        self.sliding_window = cfg.sliding_window

        self.q_proj = nn.Linear(cfg.dim, cfg.heads * cfg.head_dim, bias=False)
        self.k_proj = nn.Linear(cfg.dim, cfg.kv_heads * cfg.head_dim, bias=False)
        self.v_proj = nn.Linear(cfg.dim, cfg.kv_heads * cfg.head_dim, bias=False)
        self.o_proj = nn.Linear(cfg.heads * cfg.head_dim, cfg.dim, bias=False)

        self.q_norm = RMSNorm(cfg.head_dim, cfg.norm_eps) if cfg.qk_norm else nn.Identity()
        self.k_norm = RMSNorm(cfg.head_dim, cfg.norm_eps) if cfg.qk_norm else nn.Identity()

    def _build_attn_mask(
        self, q_len: int, k_len: int, device: torch.device, dtype: torch.dtype
    ) -> Optional[torch.Tensor]:
        if q_len == 1 and (self.sliding_window is None or k_len <= self.sliding_window):
            return None
        if self.sliding_window is None and q_len == k_len:
            return None  # Let SDPA use its fast built-in is_causal=True kernel

        q_pos = torch.arange(k_len - q_len, k_len, device=device)[:, None]
        k_pos = torch.arange(k_len, device=device)[None, :]
        allowed = k_pos <= q_pos
        if self.sliding_window is not None:
            allowed = allowed & ((q_pos - k_pos) < self.sliding_window)
        mask = torch.zeros((q_len, k_len), device=device, dtype=dtype)
        mask = mask.masked_fill(~allowed, torch.finfo(dtype).min)
        return mask[None, None, :, :]

    def forward(
        self,
        x: torch.Tensor,
        rope: RotaryEmbedding,
        kv_cache: Optional[KVCache] = None,
    ) -> torch.Tensor:
        bsz, seq_len, _ = x.shape

        q = self.q_proj(x).view(bsz, seq_len, self.heads, self.head_dim).transpose(1, 2)
        k = self.k_proj(x).view(bsz, seq_len, self.kv_heads, self.head_dim).transpose(1, 2)
        v = self.v_proj(x).view(bsz, seq_len, self.kv_heads, self.head_dim).transpose(1, 2)

        q = self.q_norm(q)
        k = self.k_norm(k)

        if kv_cache is not None:
            offset = kv_cache.start if kv_cache.start is not None else kv_cache.seq_len
        else:
            offset = 0
        cos, sin = rope.get_cos_sin(seq_len, offset=offset, dtype=q.dtype)
        q, k = apply_rope(q, k, cos, sin)

        if kv_cache is not None:
            k, v = kv_cache.update(self.layer_idx, k, v)

        if self.n_rep > 1:
            k = k.repeat_interleave(self.n_rep, dim=1)
            v = v.repeat_interleave(self.n_rep, dim=1)

        k_len = k.shape[2]
        attn_mask = self._build_attn_mask(seq_len, k_len, x.device, q.dtype)
        use_is_causal = attn_mask is None and seq_len > 1 and seq_len == k_len

        out = F.scaled_dot_product_attention(
            q,
            k,
            v,
            attn_mask=attn_mask,
            dropout_p=self.dropout if self.training else 0.0,
            is_causal=use_is_causal,
        )
        out = out.transpose(1, 2).contiguous().view(bsz, seq_len, self.heads * self.head_dim)
        return self.o_proj(out)


class SwiGLU(nn.Module):
    def __init__(self, dim: int, hidden: int, dropout: float = 0.0) -> None:
        super().__init__()
        self.w_gate = nn.Linear(dim, hidden, bias=False)
        self.w_up = nn.Linear(dim, hidden, bias=False)
        self.w_down = nn.Linear(hidden, dim, bias=False)
        self.drop = nn.Dropout(dropout) if dropout > 0 else nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.w_down(self.drop(F.silu(self.w_gate(x)) * self.w_up(x)))


class SparseMoE(nn.Module):
    """
    Top-k Sparse Mixture of Experts using SwiGLU experts.
    Returns (output, aux_loss) where aux_loss combines load-balancing and router z-loss.
    """

    def __init__(self, cfg: SeetalConfig) -> None:
        super().__init__()
        self.num_experts = cfg.num_experts
        self.top_k = cfg.top_k_experts
        self.aux_coef = cfg.moe_aux_loss_coef
        self.z_coef = cfg.moe_z_loss_coef

        self.router = nn.Linear(cfg.dim, cfg.num_experts, bias=False)
        self.experts = nn.ModuleList(
            [SwiGLU(cfg.dim, cfg.hidden, cfg.dropout) for _ in range(cfg.num_experts)]
        )

    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        bsz, seq_len, dim = x.shape
        flat_x = x.view(-1, dim)  # (N, D)
        n_tokens = flat_x.shape[0]

        logits = self.router(flat_x).float()  # (N, E)
        probs = F.softmax(logits, dim=-1)
        topk_vals, topk_idx = torch.topk(probs, k=self.top_k, dim=-1)
        topk_vals = (topk_vals / topk_vals.sum(dim=-1, keepdim=True).clamp_min(1e-9)).to(flat_x.dtype)

        # Load-balancing auxiliary loss (Switch Transformer formulation)
        one_hot = F.one_hot(topk_idx, num_classes=self.num_experts).float()  # (N, K, E)
        tokens_per_expert = one_hot.sum(dim=(0, 1)) / (n_tokens * self.top_k)
        prob_per_expert = probs.mean(dim=0)
        load_balance_loss = self.num_experts * torch.sum(tokens_per_expert * prob_per_expert)

        # Router z-loss stabilizes large-scale MoE training
        z_loss = torch.logsumexp(logits, dim=-1).pow(2).mean()
        aux_loss = self.aux_coef * load_balance_loss + self.z_coef * z_loss

        out = torch.zeros_like(flat_x)
        for expert_id, expert in enumerate(self.experts):
            mask = topk_idx == expert_id  # (N, K)
            token_indices, slot_indices = torch.where(mask)
            if token_indices.numel() == 0:
                continue
            expert_in = flat_x[token_indices]
            expert_out = expert(expert_in)
            weights = topk_vals[token_indices, slot_indices].unsqueeze(-1)
            out.index_add_(0, token_indices, expert_out * weights)

        return out.view(bsz, seq_len, dim), aux_loss


class TransformerBlock(nn.Module):
    def __init__(self, cfg: SeetalConfig, layer_idx: int) -> None:
        super().__init__()
        self.attn_norm = RMSNorm(cfg.dim, cfg.norm_eps)
        self.attn = GQAAttention(cfg, layer_idx)
        self.mlp_norm = RMSNorm(cfg.dim, cfg.norm_eps)
        self.is_moe = cfg.mlp_type == "moe"
        self.mlp: nn.Module = SparseMoE(cfg) if self.is_moe else SwiGLU(cfg.dim, cfg.hidden, cfg.dropout)
        self.resid_scale = cfg.resid_scale

    def forward(
        self,
        x: torch.Tensor,
        rope: RotaryEmbedding,
        kv_cache: Optional[KVCache] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        x = x + self.resid_scale * self.attn(self.attn_norm(x), rope, kv_cache=kv_cache)
        if self.is_moe:
            mlp_out, aux_loss = self.mlp(self.mlp_norm(x))
            x = x + self.resid_scale * mlp_out
        else:
            x = x + self.resid_scale * self.mlp(self.mlp_norm(x))
            aux_loss = x.new_zeros((), dtype=torch.float32)
        return x, aux_loss


class SeetalLLM(nn.Module):
    def __init__(self, cfg: SeetalConfig) -> None:
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.dim)
        self.emb_drop = nn.Dropout(cfg.dropout) if cfg.dropout > 0 else nn.Identity()

        self.rope = RotaryEmbedding(
            head_dim=cfg.head_dim,
            max_seq_len=cfg.max_seq_len,
            theta=cfg.rope_theta,
            scale_type=cfg.rope_scale_type,
            scale_factor=cfg.rope_scale_factor,
        )

        self.blocks = nn.ModuleList([TransformerBlock(cfg, i) for i in range(cfg.layers)])
        self.norm = RMSNorm(cfg.dim, cfg.norm_eps)
        self.lm_head = nn.Linear(cfg.dim, cfg.vocab_size, bias=False)

        if cfg.tie_weights:
            self.lm_head.weight = self.tok_emb.weight

        # Optional Multi-Token Prediction (MTP) heads for predicting t+2, t+3, ...
        self.mtp_heads = nn.ModuleList(
            [
                nn.Sequential(
                    RMSNorm(cfg.dim, cfg.norm_eps),
                    nn.Linear(cfg.dim, cfg.dim, bias=False),
                )
                for _ in range(cfg.mtp_tokens)
            ]
        )

        self.apply(self._init_weights)

    def _init_weights(self, module: nn.Module) -> None:
        if isinstance(module, nn.Linear):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            nn.init.normal_(module.weight, mean=0.0, std=0.02)

    def count_parameters(self, trainable_only: bool = True) -> int:
        params = (p for p in self.parameters() if (p.requires_grad or not trainable_only))
        return sum(p.numel() for p in params)

    def _run_stack(
        self,
        h: torch.Tensor,
        kv_cache: Optional[KVCache] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        total_aux = h.new_zeros((), dtype=torch.float32)
        for block in self.blocks:
            if self.cfg.grad_checkpointing and self.training and kv_cache is None:
                def _fn(inp: torch.Tensor, blk: TransformerBlock = block) -> Tuple[torch.Tensor, torch.Tensor]:
                    return blk(inp, self.rope, None)
                h, aux = grad_checkpoint(_fn, h, use_reentrant=False)
            else:
                h, aux = block(h, self.rope, kv_cache=kv_cache)
            total_aux = total_aux + aux
        return h, total_aux

    @staticmethod
    def token_entropy(logits: torch.Tensor) -> torch.Tensor:
        """Compute predictive Shannon entropy in nats along the vocabulary dimension."""
        log_probs = F.log_softmax(logits.float(), dim=-1)
        probs = log_probs.exp()
        return -(probs * log_probs).sum(dim=-1)

    def forward(
        self,
        idx: torch.Tensor,
        targets: Optional[torch.Tensor] = None,
        kv_cache: Optional[KVCache] = None,
        return_diagnostics: bool = False,
    ) -> Dict[str, Any]:
        h = self.emb_drop(self.tok_emb(idx))
        if kv_cache is not None:
            kv_cache.start = kv_cache.seq_len
        total_aux = h.new_zeros((), dtype=torch.float32)

        loops_used = 1
        h, aux = self._run_stack(h, kv_cache=kv_cache)
        total_aux = total_aux + aux

        # Fixed looped depth (when configured)
        for _ in range(1, max(1, self.cfg.loops)):
            h, aux = self._run_stack(h, kv_cache=None)
            total_aux = total_aux + aux
            loops_used += 1

        # OWN-TECH #1: Entropy-gated adaptive looping (inference / no-cache safe)
        if (
            self.cfg.entropy_gated_loops
            and not self.training
            and kv_cache is None
            and self.cfg.max_adaptive_loops > loops_used
        ):
            while loops_used < self.cfg.max_adaptive_loops:
                probe_logits = self.lm_head(self.norm(h[:, -1:, :]))
                ent = self.token_entropy(probe_logits).mean().item()
                if ent <= self.cfg.entropy_threshold:
                    break
                h, aux = self._run_stack(h, kv_cache=None)
                total_aux = total_aux + aux
                loops_used += 1

        h_norm = self.norm(h)
        logits = self.lm_head(h_norm)

        out: Dict[str, Any] = {"logits": logits}
        if return_diagnostics:
            ent = self.token_entropy(logits)
            top2 = torch.topk(F.softmax(logits.float(), dim=-1), k=min(2, logits.shape[-1]), dim=-1).values
            margin = top2[..., 0] - (top2[..., 1] if top2.shape[-1] > 1 else 0.0)
            out["diagnostics"] = {
                "entropy": ent,
                "top2_margin": margin,
                "loops_used": loops_used,
                "aux_loss": total_aux.detach(),
            }

        if targets is not None:
            ce_loss = F.cross_entropy(
                logits.view(-1, logits.shape[-1]),
                targets.view(-1),
                ignore_index=-100,
            )
            mtp_loss = h.new_zeros((), dtype=torch.float32)
            if self.cfg.mtp_tokens > 0 and len(self.mtp_heads) > 0:
                seq_len = h_norm.shape[1]
                valid_heads = 0
                for step_ahead, head in enumerate(self.mtp_heads, start=1):
                    # Standard target predicts t+1; MTP head predicts t+1+step_ahead
                    if seq_len <= step_ahead:
                        break
                    mtp_h = head(h_norm[:, :-step_ahead, :])
                    mtp_logits = self.lm_head(mtp_h)
                    mtp_tgt = targets[:, step_ahead:]
                    mtp_loss = mtp_loss + F.cross_entropy(
                        mtp_logits.reshape(-1, mtp_logits.shape[-1]),
                        mtp_tgt.reshape(-1),
                        ignore_index=-100,
                    )
                    valid_heads += 1
                if valid_heads > 0:
                    mtp_loss = mtp_loss / valid_heads

            total_loss = ce_loss + total_aux + (self.cfg.mtp_loss_coef * mtp_loss)
            out["loss"] = total_loss
            out["ce_loss"] = ce_loss.detach()
            out["aux_loss"] = total_aux.detach()
            out["mtp_loss"] = mtp_loss.detach()

        return out

    @torch.no_grad()
    def generate(
        self,
        prompt_ids: torch.Tensor,
        max_new_tokens: int = 64,
        temperature: float = 0.8,
        top_k: int = 50,
        top_p: float = 0.95,
        eos_token_id: Optional[int] = None,
        return_confidence: bool = False,
    ) -> Tuple[torch.Tensor, Optional[List[float]]]:
        """Fast KV-cached autoregressive generation with optional OWN-TECH #3 entropy trace."""
        was_training = self.training
        self.eval()
        try:
            use_cache = not self.cfg.entropy_gated_loops
            cache = KVCache(self.cfg.layers) if use_cache else None
            generated = prompt_ids.clone()
            entropies: List[float] = []

            if use_cache:
                out = self.forward(generated, kv_cache=cache)
            else:
                out = self.forward(generated)

            for _ in range(max_new_tokens):
                logits = out["logits"][:, -1, :].float()
                ent = float(self.token_entropy(logits).mean().item())
                entropies.append(ent)

                if temperature <= 0.0:
                    next_token = torch.argmax(logits, dim=-1, keepdim=True)
                else:
                    logits = logits / temperature
                    if top_k > 0:
                        k = min(top_k, logits.shape[-1])
                        kth = torch.topk(logits, k, dim=-1).values[:, -1:]
                        logits = logits.masked_fill(logits < kth, float("-inf"))
                    if 0.0 < top_p < 1.0:
                        sorted_logits, sorted_idx = torch.sort(logits, descending=True, dim=-1)
                        cum_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
                        remove = cum_probs > top_p
                        remove[:, 1:] = remove[:, :-1].clone()
                        remove[:, 0] = False
                        sorted_logits = sorted_logits.masked_fill(remove, float("-inf"))
                        logits = torch.zeros_like(logits).scatter(1, sorted_idx, sorted_logits)
                    probs = F.softmax(logits, dim=-1)
                    next_token = torch.multinomial(probs, num_samples=1)

                generated = torch.cat((generated, next_token), dim=1)
                if eos_token_id is not None and torch.all(next_token == eos_token_id):
                    break

                if use_cache:
                    out = self.forward(next_token, kv_cache=cache)
                else:
                    window = generated[:, -self.cfg.max_seq_len :]
                    out = self.forward(window)

            return generated, (entropies if return_confidence else None)
        finally:
            if was_training:
                self.train()
