#!/usr/bin/env python3
"""reward.py — RLVR verifier: model ke jawab ko score karo (GRPO ke liye).

    from scripts.reward import reward
    reward(pred="preːm", gold="preːm")  -> 1.0
"""
from __future__ import annotations

import re


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def reward(pred: str, gold: str) -> float:
    """1.0 exact / contains, 0.5 partial, 0.0 warna."""
    p, g = _norm(pred), _norm(gold)
    if not g:
        return 0.0
    if p == g:
        return 1.0
    if g in p or p in g:
        return 1.0
    # numeric match (koi bhi number match)
    pn = re.findall(r"-?\d+(?:\.\d+)?", p)
    gn = re.findall(r"-?\d+(?:\.\d+)?", g)
    if gn and pn:
        if set(pn) & set(gn):
            return 0.5
    # token overlap
    pt, gt = set(p.split()), set(g.split())
    if gt:
        ov = len(pt & gt) / len(gt)
        if ov >= 0.5:
            return 0.5
    return 0.0


def group_advantages(rewards: list[float]) -> list[float]:
    """GRPO: group ke andar (r - mean) / std."""
    n = len(rewards)
    if n == 0:
        return []
    m = sum(rewards) / n
    var = sum((r - m) ** 2 for r in rewards) / n
    sd = var ** 0.5
    if sd < 1e-8:
        return [0.0] * n
    return [(r - m) / sd for r in rewards]
