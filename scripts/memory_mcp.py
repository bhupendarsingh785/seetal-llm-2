#!/usr/bin/env python3
"""memory_mcp.py — memory bank ka chhota HTTP/MCP-style endpoint (1 Jan 2027).

hindsight (79k stars) jaisa idea: agent memory ek server ke roop me —
/mcp/{bank}/search  |  /mcp/{bank}/add  |  /mcp/{bank}/brief

    python3 scripts/memory_mcp.py --port 8765        # server
    python3 scripts/memory_mcp.py --selftest          # bina server test

Bank: data/memory-bank/{bank}.jsonl (har line {"text":..., "ts":...})
Search: simple token overlap (stdlib only, koi deps nahi).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from safe_io import atomic_append, atomic_write
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK_DIR = os.path.join(ROOT, "data", "memory-bank")
TASKS = os.path.join(ROOT, "docs", "TASKS.json")


def _tokens(s: str) -> set:
    return {w for w in re.findall(r"[\w\u0900-\u097F]+", (s or "").lower()) if len(w) > 2}


def bank_path(bank: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_-]", "_", bank or "default")
    os.makedirs(BANK_DIR, exist_ok=True)
    return os.path.join(BANK_DIR, f"{safe}.jsonl")


def add(bank: str, text: str) -> dict:
    p = bank_path(bank)
    row = {"text": text.strip(), "ts": int(time.time())}
    atomic_append(p, [json.dumps(row, ensure_ascii=False)])
    return row


def load(bank: str) -> list:
    p = bank_path(bank)
    if not os.path.exists(p):
        return []
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def search(bank: str, q: str, k: int = 5) -> list:
    qs = _tokens(q)
    out = []
    for r in load(bank):
        ts = _tokens(r.get("text", ""))
        if not ts:
            continue
        score = len(qs & ts) / max(1, len(qs))
        if score > 0:
            out.append({"text": r["text"], "score": round(score, 3)})
    out.sort(key=lambda x: -x["score"])
    return out[:k]


def brief(bank: str) -> dict:
    rows = load(bank)
    open_tasks = []
    if os.path.exists(TASKS):
        try:
            d = json.load(open(TASKS, encoding="utf-8"))
            ts = d.get("tasks", d)
            open_tasks = [t.get("id") for t in ts if t.get("status") != "done"]
        except Exception as e:                      # chup-chaap nahi: error report me aata hai
            return {"bank": bank, "rows": len(rows), "open_tasks": 0,
                    "tasks_error": str(e)[:80]}
    return {"bank": bank, "rows": len(rows), "open_tasks": len(open_tasks)}



def consolidate(bank: str, sim: float = 0.8) -> dict:
    """Near-duplicate memory rows ko merge karo (altk-evolve: support count).

    Research: raw memory me near-duplicates bharte hain -> top-k retrieval
    copies se bhar jata hai. Isliye merge karna zaroori hai.
    Rule: jaccard(token) >= sim -> ek guideline, support = kitne rows mile.
    """
    rows = load(bank)
    groups = []                       # [{text, support}]
    for r in rows:
        t = r.get("text", "")
        ts = _tokens(t)
        merged = False
        for g in groups:
            gs = _tokens(g["text"])
            jac = len(ts & gs) / max(1, len(ts | gs))
            if jac >= sim:
                g["support"] += 1
                if len(t) < len(g["text"]):
                    g["text"] = t
                merged = True
                break
        if not merged:
            groups.append({"text": t, "support": 1})
    p = bank_path(bank)
    atomic_write(p, "".join(json.dumps({"text": g["text"], "support": g["support"]}, ensure_ascii=False) + "\n" for g in groups))
    return {"before": len(rows), "after": len(groups),
            "merged": sum(1 for g in groups if g["support"] > 1)}



def contradict(bank: str) -> dict:
    """Contradiction resolve (memory-as-a-tool write, 1 Jan 2027).

    Simple rule: do rows jinka subject (pehle 2 shabd) same ho aur numbers alag ho
    -> contradiction. Naya row jeetta hai (ts bada), purana hata diya jaata hai.
    """
    rows = load(bank)
    def key(t):
        return " ".join((t or "").lower().split()[:2])
    by = {}
    for r in rows:
        by.setdefault(key(r.get("text")), []).append(r)
    kept, resolved = [], 0
    for k, rs in by.items():
        if len(rs) == 1:
            kept.append(rs[0]); continue
        # numbers compare
        nums = {tuple(sorted(set(__import__("re").findall(r"\d+", r.get("text", ""))))) for r in rs}
        if len(nums) > 1:
            # ts same second ho sakta hai -> file me jo baad me aaya wahi naya (rs[-1])
            kept.append(rs[-1]); resolved += len(rs) - 1
        else:
            kept.extend(rs)
    atomic_write(bank_path(bank), "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in kept))
    return {"resolved": resolved, "rows_after": len(kept)}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):        # chup
        pass

    def _send(self, code: int, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        parts = [p for p in u.path.split("/") if p]
        if len(parts) >= 3 and parts[0] == "mcp":
            bank, action = parts[1], parts[2]
            if action == "search":
                q = parse_qs(u.query).get("q", [""])[0]
                return self._send(200, {"results": search(bank, q)})
            if action == "brief":
                return self._send(200, brief(bank))
        self._send(404, {"error": "not found"})

    def do_POST(self):
        u = urlparse(self.path)
        if u.path.rstrip("/") == "/mcp/tools":
            n = int(self.headers.get("Content-Length") or 0)
            try:
                req = json.loads(self.rfile.read(n) or b"{}")
            except Exception:
                return self._send(400, {"error": "bad json"})
            m = req.get("method")
            if m == "tools/list":
                return self._send(200, {"tools": [
                    {"name": "search", "args": ["bank", "q"]},
                    {"name": "add", "args": ["bank", "text"]},
                    {"name": "brief", "args": ["bank"]},
                    {"name": "consolidate", "args": ["bank"]},
                    {"name": "contradict", "args": ["bank"]}]})
            if m == "resources/list":
                return self._send(200, {"resources": [
                    {"uri": "seetal://tasks", "name": "TASKS.json"},
                    {"uri": "seetal://memory-bank", "name": "memory bank"}]})
            if m == "resources/read":
                uri = (req.get("params") or {}).get("uri", "")
                if uri == "seetal://tasks":
                    d = json.load(open(TASKS, encoding="utf-8")) if os.path.exists(TASKS) else {}
                    return self._send(200, {"contents": [{"uri": uri, "text": json.dumps(d)[:4000]}]})
                if uri == "seetal://memory-bank":
                    return self._send(200, {"contents": [{"uri": uri,
                                                          "text": json.dumps(load("main"))[:4000]}]})
                return self._send(404, {"error": "unknown resource"})
            if m == "prompts/get":
                name = (req.get("params") or {}).get("name", "")
                if name == "recall":
                    return self._send(200, {"prompt": "Pichhli baat yaad karo aur batao kya adhura hai."})
                if name == "verify":
                    return self._send(200, {"prompt": "Jawab ko context ke against verify karo."})
                return self._send(404, {"error": "unknown prompt"})
            if m == "tools/call":
                name = (req.get("params") or {}).get("name")
                a = (req.get("params") or {}).get("arguments") or {}
                if name == "search":
                    return self._send(200, {"result": search(a.get("bank", "main"), a.get("q", ""))})
                if name == "add":
                    return self._send(200, {"result": add(a.get("bank", "main"), a.get("text", ""))})
                if name == "brief":
                    return self._send(200, {"result": brief(a.get("bank", "main"))})
                if name == "consolidate":
                    return self._send(200, {"result": consolidate(a.get("bank", "main"))})
                if name == "contradict":
                    return self._send(200, {"result": contradict(a.get("bank", "main"))})
                return self._send(404, {"error": "unknown tool"})
            return self._send(400, {"error": "unknown method"})
        parts = [p for p in u.path.split("/") if p]
        if len(parts) >= 3 and parts[0] == "mcp" and parts[2] == "add":
            n = int(self.headers.get("Content-Length") or 0)
            try:
                data = json.loads(self.rfile.read(n) or b"{}")
            except Exception:
                return self._send(400, {"error": "bad json"})
            text = (data.get("text") or "").strip()
            if not text:
                return self._send(400, {"error": "text chahiye"})
            return self._send(200, {"added": add(parts[1], text)})
        self._send(404, {"error": "not found"})


def make_server(port: int = 0):
    return HTTPServer(("127.0.0.1", port), Handler)


def selftest() -> int:
    bank = "_selftest"
    p = bank_path(bank)
    if os.path.exists(p):
        os.remove(p)
    add(bank, "video ka hook pehle 2 second me aata hai")
    add(bank, "physics me distance aur disha dono maap sakte hain")
    r = search(bank, "hook video")
    b = brief(bank)
    ok = bool(r) and b["rows"] == 2
    print("selftest:", "OK" if ok else "FAIL", "| search:", r[:1], "| brief:", b)
    os.remove(p)
    return 0 if ok else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    srv = make_server(a.port)
    print("memory MCP server:", f"http://127.0.0.1:{a.port}/mcp/<bank>/search?q=...")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
