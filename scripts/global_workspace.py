#!/usr/bin/env python3
"""global_workspace.py — SSMA ka Global Workspace (attention bottleneck), 2 Jan 2027.

Research (GWT markers 2026 · shared global workspace · Theater of Mind):
  - capacity-limited workspace W: k slots
  - modules **proposals** dete hain (summary + salience + pointer)
  - selection/gating: top-k salience, phir broadcast
  - **refractory period** (broadcast ke baad thodi der threshold upar)
  - **diversity pruning**: same-same proposals na aayein (cosine > 0.95 -> hatao)

    python3 scripts/global_workspace.py --demo
"""
from __future__ import annotations

import argparse
import json
import time

CAPACITY = 4          # slots
REFRACTORY = 1        # ticks
DIV_THRESHOLD = 0.95


def _sim(a: str, b: str) -> float:
    """simple token jaccard (cosine ka sasta version)."""
    ta = set((a or "").lower().split())
    tb = set((b or "").lower().split())
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


class Workspace:
    def __init__(self, capacity: int = CAPACITY):
        self.capacity = capacity
        self.slots: list = []
        self.tick = 0
        self.refractory_until = -1
        self.history: list = []

    def propose(self, proposals: list) -> list:
        """proposals = [{"module","summary","salience","pointer"}] -> committed list."""
        self.tick += 1
        thresh = 0.0 if self.tick > self.refractory_until else 0.6   # refractory: threshold upar
        cand = [p for p in proposals if p.get("salience", 0) >= thresh]
        cand.sort(key=lambda p: -p.get("salience", 0))
        chosen = []
        for p in cand:
            if len(chosen) >= self.capacity:
                break
            if any(_sim(p.get("summary", ""), c.get("summary", "")) >= DIV_THRESHOLD for c in chosen):
                continue                                   # diversity pruning
            chosen.append(p)
        self.slots = chosen
        self.refractory_until = self.tick + REFRACTORY
        self.history.append({"tick": self.tick, "committed": [c.get("module") for c in chosen]})
        return chosen

    def broadcast(self) -> dict:
        """sab subscribers ko wahi summary (pointer ke saath) — raw data nahi."""
        return {"tick": self.tick,
                "slots": [{"module": s.get("module"), "summary": s.get("summary"),
                           "pointer": s.get("pointer")} for s in self.slots]}


def demo() -> int:
    w = Workspace()
    ps = [{"module": "vision", "summary": "person detected", "salience": 0.9, "pointer": "v:1"},
          {"module": "audio", "summary": "speech detected", "salience": 0.8, "pointer": "a:1"},
          {"module": "memory", "summary": "person detected", "salience": 0.5, "pointer": "m:1"},   # dup summary
          {"module": "planner", "summary": "goal: answer", "salience": 0.7, "pointer": "p:1"}]
    print("committed:", [c["module"] for c in w.propose(ps)])
    print("broadcast:", json.dumps(w.broadcast())[:200])
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        return demo()
    print("global workspace: capacity", CAPACITY, "| refractory", REFRACTORY, "| div", DIV_THRESHOLD)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
