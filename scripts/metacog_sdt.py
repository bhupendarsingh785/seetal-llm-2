#!/usr/bin/env python3
"""metacog_sdt.py — meta-d' (SDT) + uncertainty attribution (2 Jan 2027).

Research (Measuring the metacognition of AI, arXiv 2603.29693; UA-Bench ACL 2026):
  - **meta-d'**: confidence kitni achhi tarah correct vs incorrect ko alag karti hai
    (meta-d' > 0 = signal; meta-d' > d' = meta-achha)
  - **data uncertainty** (input ambiguous) vs **model uncertainty** (capability nahi) alag karna

    python3 scripts/metacog_sdt.py --demo
"""
from __future__ import annotations

import argparse
import math


def _z(p: float) -> float:
    """inverse normal CDF (approx; 0.01..0.99 clip)."""
    p = min(0.99, max(0.01, p))
    # Acklam-style approximation (sasta)
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02,
         1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02,
         6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00,
         -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00,
         3.754408661907416e+00]
    plow, phigh = 0.02425, 1 - 0.02425
    if p < plow:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if p > phigh:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q = p - 0.5; r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def d_prime(hits: int, fa: int, n_signal: int, n_noise: int) -> float:
    """d' = z(H) - z(F) — basic signal detection sensitivity."""
    if n_signal == 0 or n_noise == 0:
        return 0.0
    h = (hits + 0.5) / (n_signal + 1)
    f = (fa + 0.5) / (n_noise + 1)
    return round(_z(h) - _z(f), 3)


def meta_d_prime(items: list) -> dict:
    """items = [{"confidence":0..1, "correct":bool}].
    meta-d' ka sasta estimate: confidence ke high/low half me correct rate ka farak (z-scale).
    """
    if not items:
        return {"meta_d": 0.0, "n": 0}
    hi = [x for x in items if x["confidence"] >= 0.5]
    lo = [x for x in items if x["confidence"] < 0.5]
    if not hi or not lo:
        return {"meta_d": 0.0, "n": len(items)}
    p_hi = sum(1 for x in hi if x["correct"]) / len(hi)
    p_lo = sum(1 for x in lo if x["correct"]) / len(lo)
    return {"meta_d": round(_z(p_hi) - _z(p_lo), 3), "n": len(items),
            "p_hi": round(p_hi, 3), "p_lo": round(p_lo, 3)}


def attribute_uncertainty(answer: str, context: list | None, conf: float) -> dict:
    """UA-Bench idea: uncertainty **data** (input ambiguous) ya **model** (capability nahi)?"""
    ctx = " ".join(context or [])
    ans = (answer or "").strip()
    if not ans:
        return {"type": "data", "why": "khali answer — input me info nahi"}
    if context and any(w in ctx.lower() for w in ans.lower().split()[:5]):
        return {"type": "data", "why": "context me answer ke shabd hain — input ambiguous"}
    if conf < 0.4:
        return {"type": "model", "why": "conf kam + context me jawab nahi — capability ka gap"}
    return {"type": "none", "why": "confident aur grounded"}


def demo() -> int:
    items = [{"confidence": 0.9, "correct": True}, {"confidence": 0.85, "correct": True},
             {"confidence": 0.2, "correct": False}, {"confidence": 0.3, "correct": False}]
    print("meta_d_prime:", meta_d_prime(items))
    print("d_prime:", d_prime(9, 1, 10, 10))
    print("attribute:", attribute_uncertainty("pata nahi", ["context"], 0.2))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        return demo()
    print("metacog_sdt: use --demo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
