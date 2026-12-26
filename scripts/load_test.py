#!/usr/bin/env python3
"""load_test.py — SEETAL backend par load test (Phase G: production hardening).

    python3 scripts/load_test.py --requests 200 --concurrency 8

Server in-process (thread) khada karta hai, C threads se N requests bhejta hai,
latency p50/p95 aur error rate naapta hai. Output JSON.
"""
from __future__ import annotations

import argparse
import http.client
import json
import os
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from backend.app import App, make_server  # noqa: E402


def _one(port: int, path: str, lat: list, errors: list):
    t0 = time.perf_counter()
    try:
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        c.request("GET", path)
        r = c.getresponse()
        r.read()
        c.close()
        if r.status >= 400:
            errors.append(r.status)
    except Exception as e:  # noqa: BLE001
        errors.append(str(e)[:60])
    lat.append((time.perf_counter() - t0) * 1000)


def run(requests: int = 100, concurrency: int = 4, path: str = "/health") -> dict:
    srv, app = make_server(App(capacity=10 ** 6, refill=0.0))
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    lat, errors = [], []
    per = max(1, requests // concurrency)

    def worker():
        for _ in range(per):
            _one(port, path, lat, errors)

    t0 = time.time()
    ts = [threading.Thread(target=worker) for _ in range(concurrency)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    elapsed = time.time() - t0
    srv.shutdown()
    srv.server_close()

    lat.sort()
    n = len(lat)
    p = lambda q: lat[min(n - 1, int(q * n))] if n else 0.0   # noqa: E731
    return {"requests": n, "concurrency": concurrency, "path": path,
            "errors": len(errors), "elapsed_s": round(elapsed, 2),
            "rps": round(n / elapsed, 1) if elapsed else 0,
            "p50_ms": round(p(0.50), 2), "p95_ms": round(p(0.95), 2),
            "max_ms": round(lat[-1], 2) if n else 0}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--requests", type=int, default=100)
    ap.add_argument("--concurrency", type=int, default=4)
    ap.add_argument("--path", default="/health")
    a = ap.parse_args(argv)
    print(json.dumps(run(a.requests, a.concurrency, a.path), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
