"""backend — URL shortener + rate limiter + job queue (unit + live HTTP)."""
import http.client
import json
import os
import sys
import threading
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from backend.app import App, make_server, new_code, valid_url  # noqa: E402
from backend.queue import JobQueue  # noqa: E402
from backend.rate_limit import TokenBuckets  # noqa: E402


class FakeClock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class TestUnits(unittest.TestCase):
    def test_valid_url(self):
        self.assertTrue(valid_url("https://example.com/a?b=1"))
        self.assertFalse(valid_url("ftp://x"))
        self.assertFalse(valid_url("javascript:alert(1)"))
        self.assertFalse(valid_url(""))
        self.assertFalse(valid_url(None))

    def test_new_code(self):
        c = new_code()
        self.assertEqual(len(c), 6)
        self.assertTrue(all(ch in "abcdefghijklmnopqrstuvwxyz0123456789" for ch in c))

    def test_shorten_and_hits(self):
        app = App()
        out = app.shorten("https://example.com/x")
        code = out["code"]
        row = app.db.get_url(code)
        self.assertEqual(row["url"], "https://example.com/x")
        self.assertEqual(row["hits"], 0)
        app.db.hit(code)
        self.assertEqual(app.db.get_url(code)["hits"], 1)
        with self.assertRaises(ValueError):
            app.shorten("not-a-url")

    def test_rate_limiter_token_bucket(self):
        clk = FakeClock()
        tb = TokenBuckets(capacity=2, refill_per_sec=1.0, clock=clk)
        self.assertTrue(tb.allow("1.2.3.4"))
        self.assertTrue(tb.allow("1.2.3.4"))
        self.assertFalse(tb.allow("1.2.3.4"))      # 2 tokens khatam
        self.assertTrue(tb.allow("5.6.7.8"))        # dusra key alag bucket
        clk.t = 1.0                                 # 1 sec baad 1 token refill
        self.assertTrue(tb.allow("1.2.3.4"))
        self.assertFalse(tb.allow("1.2.3.4"))

    def test_queue_run_once(self):
        app = App()
        jid = app.queue.enqueue("square", 7)
        self.assertTrue(app.queue.run_once())
        row = app.db.get_job(jid)
        self.assertEqual(row["status"], "done")
        self.assertEqual(json.loads(row["result"]), 49)

    def test_queue_unknown_kind_is_error(self):
        app = App()
        jid = app.queue.enqueue("nope", 1)
        app.queue.run_once()
        row = app.db.get_job(jid)
        self.assertEqual(row["status"], "error")
        self.assertIn("unknown job kind", json.loads(row["result"])["error"])

    def test_queue_empty(self):
        app = App()
        self.assertFalse(app.queue.run_once())


class TestHTTP(unittest.TestCase):
    def setUp(self):
        self.srv, self.app = make_server(App(capacity=1000))
        self.port = self.srv.server_address[1]
        self.thread = threading.Thread(target=self.srv.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def _req(self, method, path, body=None):
        c = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        data = json.dumps(body).encode() if body is not None else None
        c.request(method, path, body=data,
                  headers={"Content-Type": "application/json"} if data else {})
        r = c.getresponse()
        raw = r.read().decode()
        c.close()
        return r.status, raw, dict(r.getheaders())

    def test_health(self):
        st, raw, _ = self._req("GET", "/health")
        self.assertEqual(st, 200)
        self.assertTrue(json.loads(raw)["ok"])

    def test_shorten_redirect_stats(self):
        st, raw, _ = self._req("POST", "/shorten", {"url": "https://example.com/a"})
        self.assertEqual(st, 201)
        code = json.loads(raw)["code"]
        st, _, hdr = self._req("GET", "/" + code)
        self.assertEqual(st, 302)
        self.assertEqual(hdr.get("Location"), "https://example.com/a")
        st, raw, _ = self._req("GET", "/stats/" + code)
        self.assertEqual(st, 200)
        self.assertEqual(json.loads(raw)["hits"], 1)

    def test_bad_url_400(self):
        st, _, _ = self._req("POST", "/shorten", {"url": "nope"})
        self.assertEqual(st, 400)

    def test_unknown_code_404(self):
        st, _, _ = self._req("GET", "/zzzzzz")
        self.assertEqual(st, 404)

    def test_job_flow(self):
        st, raw, _ = self._req("POST", "/jobs", {"kind": "square", "payload": 9})
        self.assertEqual(st, 201)
        jid = json.loads(raw)["id"]
        self.app.queue.run_once()
        st, raw, _ = self._req("GET", f"/jobs/{jid}")
        self.assertEqual(st, 200)
        d = json.loads(raw)
        self.assertEqual(d["status"], "done")
        self.assertEqual(d["result"], 81)

    def test_rate_limit_429(self):
        srv, app = make_server(App(capacity=1, refill=0.0))
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            c.request("GET", "/health")
            r1 = c.getresponse(); r1.read()
            c.request("GET", "/health")
            r2 = c.getresponse(); r2.read()
            c.close()
            self.assertEqual(r1.status, 200)
            self.assertEqual(r2.status, 429)
        finally:
            srv.shutdown(); srv.server_close()


if __name__ == "__main__":
    unittest.main()
