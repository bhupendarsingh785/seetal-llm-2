#!/usr/bin/env python3
"""agent_runtime.py — SEETAL Agent Runtime (Phase D): DAG + checkpoints + resume.

Plan = list of nodes:  {"id": "a", "fn": "name", "deps": ["b"], "params": {...}}
Registry = {"name": callable(params, deps_results) -> JSON-serialisable result}
State = JSON checkpoint file (reports/runtime-state.json) — har node ke baad save.

  python3 agent_runtime.py demo       # built-in demo DAG
  python3 agent_runtime.py state      # saved state dikhao

Features: topological order (Kahn), cycle detection, done-node skip (resume),
failure -> state me 'failed' + error, dobara run karne par failed node retry hota hai.
"""
from __future__ import annotations

import json
import os
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
DEFAULT_STATE = os.path.join(ROOT, "reports", "runtime-state.json")


class PlanError(ValueError):
    pass


def topo_order(plan):
    """Kahn's algorithm. Missing dep ya cycle -> PlanError."""
    ids = [n["id"] for n in plan]
    if len(set(ids)) != len(ids):
        raise PlanError("duplicate node id")
    deps = {n["id"]: list(n.get("deps", [])) for n in plan}
    for nid, ds in deps.items():
        for d in ds:
            if d not in deps:
                raise PlanError(f"node {nid} ka dep {d} plan me nahi")
    order, done = [], set()
    remaining = dict(deps)
    while remaining:
        ready = sorted(n for n, ds in remaining.items() if all(d in done for d in ds))
        if not ready:
            raise PlanError("cycle in plan: " + ", ".join(sorted(remaining)))
        for n in ready:
            order.append(n)
            done.add(n)
            remaining.pop(n)
    return order


class AgentRuntime:
    def __init__(self, registry, state_path=None):
        self.registry = dict(registry)
        self.state_path = state_path or DEFAULT_STATE
        self.state = self._load()

    def _load(self):
        if self.state_path and os.path.exists(self.state_path):
            try:
                return json.load(open(self.state_path, encoding="utf-8"))
            except Exception:
                return {}
        return {}

    def _save(self):
        if not self.state_path:
            return
        os.makedirs(os.path.dirname(self.state_path), exist_ok=True)
        tmp = self.state_path + ".tmp"
        json.dump(self.state, open(tmp, "w", encoding="utf-8"), indent=1,
                  ensure_ascii=False)
        os.replace(tmp, self.state_path)        # atomic

    def reset(self):
        self.state = {}
        self._save()

    def run(self, plan, resume=True):
        """Plan chalao. resume=True -> jo node pehle 'done' hai use skip karo."""
        order = topo_order(plan)
        by_id = {n["id"]: n for n in plan}
        for nid in order:
            prev = self.state.get(nid, {})
            if resume and prev.get("status") == "done":
                continue
            node = by_id[nid]
            fn = self.registry.get(node.get("fn"))
            if fn is None:
                self.state[nid] = {"status": "failed",
                                   "error": f"unknown fn: {node.get('fn')}",
                                   "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                self._save()
                raise PlanError(f"unknown fn: {node.get('fn')}")
            deps_results = {d: self.state.get(d, {}).get("result") for d in node.get("deps", [])}
            try:
                res = fn(node.get("params", {}), deps_results)
                self.state[nid] = {
                    "status": "done", "result": res,
                    "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            except Exception as e:
                self.state[nid] = {"status": "failed", "error": str(e),
                                   "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
                self._save()
                raise
            self._save()
        return self.state


# ---------- demo ----------
def _demo_registry():
    def add(p, d):
        return p["a"] + p["b"]

    def mul(p, d):
        return d["add"] * p["k"]

    def report(p, d):
        return {"final": d["mul"], "text": f"answer = {d['mul']}"}

    def ask(p, d):
        """model_gateway se jawab — runtime <-> AI wiring."""
        from model_gateway import ModelGateway
        out = ModelGateway().complete(p["prompt"], max_tokens=int(p.get("max_tokens", 16)))
        return out.get("text", "")

    return {"add": add, "mul": mul, "report": report, "ask": ask}


def gateway_plan(prompt: str, max_tokens: int = 16):
    """Ek step ka plan: model_gateway se jawab (runtime wiring)."""
    return [{"id": "ask", "fn": "ask", "deps": [],
             "params": {"prompt": prompt, "max_tokens": max_tokens}}]


def demo_plan():
    return [
        {"id": "add", "fn": "add", "deps": [], "params": {"a": 2, "b": 3}},
        {"id": "mul", "fn": "mul", "deps": ["add"], "params": {"k": 10}},
        {"id": "report", "fn": "report", "deps": ["mul"], "params": {}},
    ]


def main(argv=None) -> int:
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "state":
        p = DEFAULT_STATE
        print(open(p, encoding="utf-8").read() if os.path.exists(p) else "{}")
        return 0
    if argv and argv[0] == "demo":
        rt = AgentRuntime(_demo_registry(), state_path=DEFAULT_STATE)
        rt.reset()
        st = rt.run(demo_plan())
        print(json.dumps(st, indent=1, ensure_ascii=False))
        return 0
    print(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
