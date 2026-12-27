"""selfcheck.py — OWN-TECH #3: semantic-entropy self-check (chhote model ke liye).

Token entropy SLM me andhi hoti hai (paper). Isliye: kai sample lo →
meaning ke hisaab se cluster karo → semantic entropy naapo → zyada ho to
"pata nahi" bolo ya tool se check karo.

    python3 -c "from seetal_llm_v3.selfcheck import semantic_entropy; \
                print(semantic_entropy(['5', '5', '6']))"
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Iterable, List


def _norm(s: str) -> str:
    """Answer ka meaning-normal roop — number, case, punctuation ignore."""
    s = s.strip().lower()
    s = re.sub(r"[^\w\s\.\-]", "", s)
    m = re.fullmatch(r"-?\d+(?:\.\d+)?", s.strip())
    if m:
        v = float(s)
        return str(int(v)) if v.is_integer() else str(v)
    return " ".join(s.split())


def semantic_entropy(samples: Iterable[str]) -> float:
    """Samples ke meaning-clusters ki Shannon entropy (nats).

    0.0 = sab ka matlab same. log(n) = sab alag.
    """
    clusters = Counter(_norm(s) for s in samples)
    n = sum(clusters.values())
    if n == 0:
        return 0.0
    val = -sum((c / n) * math.log(c / n) for c in clusters.values())
    return 0.0 if val <= 0 else val


def is_uncertain(samples: List[str], threshold: float = 0.7) -> bool:
    """True -> model ko nahi pata (semantic entropy zyada)."""
    return semantic_entropy(samples) > threshold


__all__ = ["semantic_entropy", "is_uncertain"]
