"""backend/app.py — SEETAL ka pehla backend: URL shortener + rate limiter + job queue.

Stdlib only (http.server + sqlite3 + threading). Chalane ke liye:

    python3 -m backend.app            # http://127.0.0.1:8000

Routes:
  GET  /health
  GET  /metrics                     -> requests, by_status, avg_ms, recent
  POST /shorten      {"url": "..."} -> 201 {"code", "short", "existing"}  (idempotent)
  GET  /<code>                      -> 302 Location (hits +1)
  GET  /stats/<code>                -> {"code", "url", "hits"}
  POST /jobs         {"kind": "square", "payload": 7} -> 201 {"id"}  (X-API-Key agar set hai)
  GET  /jobs/<id>                   -> job JSON (status, attempts, result)

Rate limit: per-IP token bucket (default 20 tokens, 2/sec refill) -> 429 + Retry-After.
Timeout: har connection par 10 s (slow client se bachao).
"""
from __future__ import annotations

import collections
import json
import re
import secrets
import string
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from backend.db import DB
from backend.queue import JobQueue
from backend.rate_limit import TokenBuckets

CODE_ALPHABET = string.ascii_lowercase + string.digits
CODE_RE = re.compile(r"^[a-z0-9]{4,16}$")
REQUEST_TIMEOUT = 10


def new_code(n: int = 6) -> str:
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(n))


def valid_url(u) -> bool:
    if not isinstance(u, str) or not u or len(u) > 2000:
        return False
    p = urlparse(u)
    return p.scheme in ("http", "https") and bool(p.netloc)


class App:
    """State: db + queue + rate limiter + metrics + optional api_key."""

    def __init__(self, db_path: str = ":memory:", capacity: int = 20,
                 refill: float = 2.0, api_key: str | None = None):
        self.db = DB(db_path)
        self.queue = JobQueue(self.db)
        self.limiter = TokenBuckets(capacity=capacity, refill_per_sec=refill)
        self.api_key = api_key
        self._mlock = threading.Lock()
        self._metrics = {"requests": 0, "by_status": {}, "total_ms": 0.0}
        self.recent = collections.deque(maxlen=100)

    def shorten(self, url: str) -> dict:
        """Idempotent: wahi url dobara aaye to wahi code wapas."""
        if not valid_url(url):
            raise ValueError("bad url")
        old = self.db.get_by_url(url)
        if old:
            return {"code": old["code"], "short": "/" + old["code"], "existing": True}
        for _ in range(20):
            code = new_code()
            if self.db.get_url(code) is None:
                self.db.add_url(code, url)
                return {"code": code, "short": "/" + code, "existing": False}
        raise RuntimeError("code collision")

    # ---- metrics ----
    def record(self, method: str, path: str, status: int, ms: float) -> None:
        with self._mlock:
            self._metrics["requests"] += 1
            bs = self._metrics["by_status"]
            bs[str(status)] = bs.get(str(status), 0) + 1
            self._metrics["total_ms"] += ms
            self.recent.append({"t": round(time.time(), 1), "method": method,
                                "path": path[:120], "status": status,
                                "ms": round(ms, 2)})

    def metrics_snapshot(self) -> dict:
        with self._mlock:
            m = {"requests": self._metrics["requests"],
                 "by_status": dict(self._metrics["by_status"]),
                 "avg_ms": round(self._metrics["total_ms"] / self._metrics["requests"], 2)
                 if self._metrics["requests"] else 0.0,
                 "recent": list(self.recent)[-10:]}
        return m


def make_handler(app: App):
    class Handler(BaseHTTPRequestHandler):
        timeout = REQUEST_TIMEOUT      # slow client -> connection band

        def log_message(self, *a):     # default stderr log band
            pass

        def _send(self, code, obj, headers=None):
            body = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)
            self._record(code)

        def _record(self, code):
            t0 = getattr(self, "_t0", None)
            if t0 is not None:
                app.record(self.command, self.path, code,
                           (time.perf_counter() - t0) * 1000)

        def _rate_ok(self):
            if app.limiter.allow(self.client_address[0]):
                return True
            self._send(429, {"error": "rate_limited"}, {"Retry-After": "1"})
            return False

        def _body(self):
            n = int(self.headers.get("Content-Length") or 0)
            if n > 10_000:
                raise ValueError("body too large")
            raw = self.rfile.read(n) if n else b"{}"
            return json.loads(raw or b"{}")

        def _auth_ok(self):
            """api_key set ho to X-API-Key header chahiye."""
            if not app.api_key:
                return True
            if self.headers.get("X-API-Key") == app.api_key:
                return True
            self._send(401, {"error": "unauthorized"})
            return False

        def do_GET(self):
            self._t0 = time.perf_counter()
            if not self._rate_ok():
                return
            path = urlparse(self.path).path
            if path == "/health":
                return self._send(200, {"ok": True, "urls": app.db.count_urls(),
                                        "jobs": app.db.count_jobs()})
            if path == "/metrics":
                return self._send(200, app.metrics_snapshot())
            if path.startswith("/stats/"):
                row = app.db.get_url(path[len("/stats/"):])
                if not row:
                    return self._send(404, {"error": "not found"})
                return self._send(200, {"code": row["code"], "url": row["url"],
                                        "hits": row["hits"]})
            if path.startswith("/jobs/"):
                try:
                    jid = int(path[len("/jobs/"):])
                except ValueError:
                    return self._send(400, {"error": "bad id"})
                row = app.db.get_job(jid)
                if not row:
                    return self._send(404, {"error": "not found"})
                return self._send(200, {
                    "id": row["id"], "kind": row["kind"], "status": row["status"],
                    "attempts": row["attempts"],
                    "result": json.loads(row["result"]) if row["result"] else None})
            code = path.lstrip("/")
            if CODE_RE.match(code):
                row = app.db.get_url(code)
                if row:
                    app.db.hit(code)
                    self.send_response(302)
                    self.send_header("Location", row["url"])
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    self._record(302)
                    return
            return self._send(404, {"error": "not found"})

        def do_POST(self):
            self._t0 = time.perf_counter()
            if not self._rate_ok():
                return
            path = urlparse(self.path).path
            try:
                body = self._body()
            except Exception:
                return self._send(400, {"error": "bad json"})
            if path == "/shorten":
                try:
                    out = app.shorten(body.get("url"))
                except ValueError:
                    return self._send(400, {"error": "bad url"})
                return self._send(201, out)
            if path == "/jobs":
                if not self._auth_ok():
                    return
                kind = body.get("kind")
                if not isinstance(kind, str) or not kind:
                    return self._send(400, {"error": "kind chahiye"})
                jid = app.queue.enqueue(kind, body.get("payload"))
                return self._send(201, {"id": jid, "status": "queued"})
            return self._send(404, {"error": "not found"})

        def _not_allowed(self):
            self._t0 = time.perf_counter()
            return self._send(405, {"error": "method not allowed"},
                              {"Allow": "GET, POST"})

        do_PUT = do_DELETE = do_PATCH = _not_allowed

    Handler.app = app
    return Handler


def make_server(app: App | None = None, host: str = "127.0.0.1", port: int = 0):
    """Server banao (port=0 -> koi bhi free port). (server, app) wapas."""
    app = app or App()
    srv = ThreadingHTTPServer((host, port), make_handler(app))
    srv.daemon_threads = True
    return srv, app


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="SEETAL backend (URL shortener)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--db", default="backend.sqlite3")
    ap.add_argument("--api-key", default=None, help="X-API-Key chahiye /jobs ke liye")
    a = ap.parse_args(argv)
    app = App(db_path=a.db, api_key=a.api_key)
    app.queue.start()
    srv, _ = make_server(app, a.host, a.port)
    print(f"SEETAL backend on http://{a.host}:{a.port} (db={a.db})")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        app.queue.stop()
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
