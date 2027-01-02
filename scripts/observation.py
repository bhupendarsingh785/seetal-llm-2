#!/usr/bin/env python3
"""observation.py — SSMA ka Introspection/Observation Engine (2 Jan 2027).

Research (OpenTelemetry agent observability, AWS AgentOps, MS zero-trust):
  trace = ek run ka poora path · span = timed operation · event = point-in-time
  structured JSON logs · trace_id/span_id correlate · **secrets redact** · error traces 100%

    python3 scripts/observation.py --demo
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import uuid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "data", "observation-log.jsonl")
SECRET = re.compile(r"(sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|Bearer\s+\S+|KAGGLE_KEY\S*)", re.I)


def redact(obj):
    """secrets kabhi log me nahi (research: redact before export)."""
    if isinstance(obj, str):
        return SECRET.sub("[REDACTED]", obj)
    if isinstance(obj, dict):
        return {k: redact(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [redact(v) for v in obj]
    return obj


class Trace:
    def __init__(self, name: str):
        self.trace_id = uuid.uuid4().hex[:16]
        self.name = name
        self.t0 = time.time()
        self.spans = []

    def span(self, name: str):
        return _Span(self, name)

    def event(self, name: str, **fields):
        _write({"type": "event", "trace_id": self.trace_id, "event": name, **fields})

    def end(self, **fields):
        _write({"type": "trace", "trace_id": self.trace_id, "name": self.name,
                "ms": round((time.time() - self.t0) * 1000, 1), **fields})


class _Span:
    def __init__(self, tr: Trace, name: str):
        self.tr, self.name = tr, name

    def __enter__(self):
        self.t0 = time.time()
        return self

    def __exit__(self, exc_type, exc, tb):
        ms = round((time.time() - self.t0) * 1000, 1)
        rec = {"type": "span", "trace_id": self.tr.trace_id, "span": self.name, "ms": ms,
               "status": "error" if exc_type else "ok"}
        if exc_type:
            rec["error"] = exc_type.__name__
        _write(rec)
        self.tr.spans.append(rec)
        return False


def _write(rec: dict) -> None:
    rec = redact({"ts": round(time.time(), 3), **rec})
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def summary() -> dict:
    """log se halat: kitne trace/span/event, error rate."""
    if not os.path.exists(LOG):
        return {"lines": 0}
    from collections import Counter
    c = Counter()
    err = 0
    for l in open(LOG, encoding="utf-8"):
        if not l.strip():
            continue
        r = json.loads(l)
        c[r.get("type")] += 1
        if r.get("status") == "error":
            err += 1
    return {"lines": sum(c.values()), **dict(c), "errors": err}


def demo() -> int:
    t = Trace("demo.run")
    with t.span("load"):
        time.sleep(0.01)
    t.event("note", msg="hello", token="sk-abcdefghij12345")
    try:
        with t.span("fail"):
            raise ValueError("boom")
    except ValueError:
        pass
    t.end(status="ok")
    print("summary:", summary())
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args(argv)
    if a.demo:
        return demo()
    print(json.dumps(summary(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
