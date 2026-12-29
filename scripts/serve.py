#!/usr/bin/env python3
"""serve.py — persistent inference service (local HTTP, stdlib only).

    python3 scripts/serve.py --port 8787
    curl -s -X POST localhost:8787/ask -d '{"prompt":"नमस्ते"}' -H 'Content-Type: application/json'
    curl -s localhost:8787/health
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class Handler(BaseHTTPRequestHandler):
    def _json(self, code: int, obj: dict):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path.startswith("/health"):
            from model_gateway import LocalProvider
            p = LocalProvider()
            return self._json(200, {"ok": True, "local_available": p.available()})
        self._json(404, {"error": "not found"})

    def do_POST(self):
        if not self.path.startswith("/ask"):
            return self._json(404, {"error": "not found"})
        n = int(self.headers.get("Content-Length", 0) or 0)
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except Exception:
            return self._json(400, {"error": "bad json"})
        prompt = body.get("prompt", "")
        if not prompt:
            return self._json(400, {"error": "prompt chahiye"})
        try:
            from model_gateway import ModelGateway
            out = ModelGateway().complete(prompt, max_tokens=int(body.get("max_tokens", 64)))
            return self._json(200, {"text": out.get("text", ""), "provider": out.get("provider")})
        except Exception as e:
            return self._json(500, {"error": str(e)[:200]})

    def log_message(self, *a):
        pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8787)
    a = ap.parse_args(argv)
    srv = HTTPServer(("127.0.0.1", a.port), Handler)
    print(f"seetal serve on http://127.0.0.1:{a.port}  (POST /ask, GET /health)")
    srv.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
