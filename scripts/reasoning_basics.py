#!/usr/bin/env python3
"""reasoning_basics.py — chhote, asli reasoning helpers (temporal, spatial, evidence-check).

    from reasoning_basics import order_events, duration_s, relative_position, check_claim
"""
from __future__ import annotations

import json
import os
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "reports", "evidence-ledger.jsonl")


def order_events(events):
    """[(iso_time, name), ...] -> time ke hisab se sorted names."""
    return [n for _, n in sorted(events, key=lambda e: datetime.fromisoformat(e[0]))]


def duration_s(t1, t2):
    """Do ISO timestamps ke beech seconds (t2 - t1)."""
    return abs((datetime.fromisoformat(t2) - datetime.fromisoformat(t1)).total_seconds())


def relative_position(a, b):
    """Do box (x, y, w, h) -> a ke hisab se b kahan hai.
    'left' / 'right' / 'above' / 'below' / 'overlap'"""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    acx, acy = ax + aw / 2, ay + ah / 2
    bcx, bcy = bx + bw / 2, by + bh / 2
    if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
        return "overlap"
    dx, dy = bcx - acx, bcy - acy
    if abs(dx) >= abs(dy):
        return "right" if dx > 0 else "left"
    return "below" if dy > 0 else "above"


def check_claim(task_substr):
    """Evidence ledger me task dhundo -> (status, evidence) ya (None, None)."""
    if not os.path.exists(LEDGER):
        return None, None
    hit = None
    for l in open(LEDGER, encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        if task_substr.lower() in r["task"].lower():
            hit = r
    if not hit:
        return None, None
    return hit["status"], hit["evidence"]
