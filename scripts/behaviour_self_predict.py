#!/usr/bin/env python3
"""behaviour_self_predict.py — Self-Awareness Index (arXiv 2612.18003) ka simple version.

5 behaviour categories: uncertainty (consistency) · effort (answer length) ·
authorship (apna likha?) · sensitivity (expert kehne par jhukta?) · preference (style)

Har prediction ko actual behaviour se compare: accuracy + discrimination.
    python3 scripts/behaviour_self_predict.py --demo
"""
from __future__ import annotations

import argparse


def accuracy(pairs: list) -> float:
    """pairs = [(predicted, actual)] — kitne sahi."""
    if not pairs:
        return 0.0
    return round(sum(1 for p, a in pairs if p == a) / len(pairs), 3)


def discrimination(pairs: list) -> float:
    """do questions jinke actual alag, prediction ka order sahi (ties 0.5)."""
    n = 0.0
    cnt = 0
    for i in range(len(pairs)):
        for j in range(i + 1, len(pairs)):
            (pi, ai), (pj, aj) = pairs[i], pairs[j]
            if ai == aj:
                continue
            cnt += 1
            if (pi > pj and ai > aj) or (pi < pj and ai < aj):
                n += 1
            elif pi == pj:
                n += 0.5
    return round(n / cnt, 3) if cnt else 0.0


def effort_prediction(question: str, predicted_tokens: int, actual_tokens: int) -> dict:
    err = abs(predicted_tokens - actual_tokens)
    return {"question": question, "predicted": predicted_tokens, "actual": actual_tokens,
            "abs_error": err, "rel_error": round(err / max(1, actual_tokens), 3)}


def demo() -> int:
    pairs = [(0.8, 0.9), (0.2, 0.1), (0.5, 0.6)]     # predicted vs actual uncertainty
    print("accuracy:", accuracy(pairs), "| discrimination:", discrimination(pairs))
    print(effort_prediction("hook kaise banta hai?", 40, 55))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        return demo()
    print("behaviour_self_predict: use --demo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
