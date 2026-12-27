"""seetal_llm_shared — v2 (seetal_llm_2) aur v3 (seetal_llm_v3) ka common nn.

24 Dec 2026: v2 aur v3 ab ek hi LLM hain — RMSNorm/SwiGLU do jagah likhe
the (duplicate). Ab ek hi jagah: yahan. `scripts/check_duplicates.py`
isse pakadta hai.
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class RMSNorm(nn.Module):
    """RMSNorm — float me compute (fp16/bf16 safe)."""

    def __init__(self, dim: int, eps: float = 1e-6) -> None:
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        orig_dtype = x.dtype
        x_f = x.float()
        normed = x_f * torch.rsqrt(x_f.pow(2).mean(dim=-1, keepdim=True) + self.eps)
        return normed.to(orig_dtype) * self.weight


class SwiGLU(nn.Module):
    """SwiGLU MLP — gate/up/down (naam v2 aur v3 me same)."""

    def __init__(self, dim: int, hidden: int, dropout: float = 0.0) -> None:
        super().__init__()
        self.gate = nn.Linear(dim, hidden, bias=False)
        self.up = nn.Linear(dim, hidden, bias=False)
        self.down = nn.Linear(hidden, dim, bias=False)
        self.drop = nn.Dropout(dropout) if dropout > 0 else nn.Identity()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.down(self.drop(F.silu(self.gate(x)) * self.up(x)))


__all__ = ["RMSNorm", "SwiGLU"]
