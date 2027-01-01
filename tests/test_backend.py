"""backend — URL shortener + rate limiter + job queue (unit + live HTTP)."""
import http.client
import json
import os
import sys
import threading
import time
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

    def test_shorten_idempotent(self):
        app = App()
        a = app.shorten("https://example.com/same")
        b = app.shorten("https://example.com/same")
        self.assertEqual(a["code"], b["code"])
        self.assertFalse(a["existing"])
        self.assertTrue(b["existing"])
        self.assertEqual(app.db.count_urls(), 1)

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

    def test_queue_unknown_kind_dead_immediately(self):
        """P0 overlay: unknown kind = permanent error -> seedha dead, retry nahi."""
        app = App()
        jid = app.queue.enqueue("nope", 1)
        app.queue.run_once(now=0.0)
        row = app.db.get_job(jid)
        self.assertEqual(row["status"], "dead")
        self.assertEqual(row["attempts"], 1)
        self.assertIn("unknown job kind", json.loads(row["result"])["error"])

    def test_lease_recovery_counts_attempts(self):
        """Bug fix (P0 overlay me mila): lease expiry attempt ginti hai -> dead."""
        app = App()
        q = app.queue
        jid = q.enqueue("echo", "x")
        ts = time.time()
        for _ in range(4):
            job = app.db.next_job(now_ts=ts, worker_id="w", lease_seconds=1)
            if not job:
                break
            ts += 10
            app.db.recover_expired_jobs(ts=ts, max_attempts=q.max_attempts)
        row = app.db.get_job(jid)
        self.assertEqual(row["status"], "dead")
        self.assertEqual(row["attempts"], 3)

    def test_lost_claim_does_not_kill_worker(self):
        """Bug fix: stale claim par _settle RuntimeError nigal jaata hai."""
        from backend.queue import JobQueue
        JobQueue._settle(lambda: (_ for _ in ()).throw(RuntimeError("job claim lost")))
        app = App()
        app.queue.enqueue("echo", "x")
        job = app.db.next_job(worker_id="w1", lease_seconds=1)
        self.assertIsNotNone(job)
        app.db.recover_expired_jobs(ts=time.time() + 5)
        app.db.next_job(worker_id="w2", lease_seconds=60)
        with self.assertRaises(RuntimeError):   # design: stale worker ka result reject
            app.db.finish_job(job["id"], "done", "x", claim_token=job["_claim_token"])

    def test_backoff_jitter_range(self):
        from backend.queue import backoff_seconds
        self.assertEqual(backoff_seconds(0, base=1.0, cap=60.0, rng=lambda: 0.0), 0.0)
        self.assertAlmostEqual(backoff_seconds(0, base=1.0, cap=60.0, rng=lambda: 1.0), 1.0)
        self.assertAlmostEqual(backoff_seconds(1, base=1.0, cap=60.0, rng=lambda: 1.0), 2.0)
        self.assertAlmostEqual(backoff_seconds(10, base=1.0, cap=60.0, rng=lambda: 1.0), 60.0)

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


    def test_idempotent_over_http(self):
        st1, raw1, _ = self._req("POST", "/shorten", {"url": "https://example.com/idem"})
        st2, raw2, _ = self._req("POST", "/shorten", {"url": "https://example.com/idem"})
        self.assertEqual(st1, 201)
        self.assertEqual(st2, 201)
        self.assertEqual(json.loads(raw1)["code"], json.loads(raw2)["code"])
        self.assertTrue(json.loads(raw2)["existing"])

    def test_metrics(self):
        self._req("GET", "/health")
        self._req("GET", "/health")             # 1 Jan: 404 ka count order par depend karta tha -> do /health
        self._req("GET", "/nope-nope")          # 404
        st, raw, _ = self._req("GET", "/metrics")
        self.assertEqual(st, 200)
        m = json.loads(raw)
        self.assertGreaterEqual(m["requests"], 2)   # ye request snapshot ke baad count hoti hai
        self.assertIn("404", m["by_status"])
        self.assertIn("avg_ms", m)

    def test_method_not_allowed(self):
        st, _, hdr = self._req("PUT", "/health")
        self.assertEqual(st, 405)
        self.assertIn("GET", hdr.get("Allow", ""))

    def test_jobs_auth(self):
        srv, app = make_server(App(capacity=1000, api_key="secret123"))
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            c.request("POST", "/jobs", body=json.dumps({"kind": "square", "payload": 3}),
                      headers={"Content-Type": "application/json"})
            r = c.getresponse(); r.read()
            self.assertEqual(r.status, 401)
            c.request("POST", "/jobs", body=json.dumps({"kind": "square", "payload": 3}),
                      headers={"Content-Type": "application/json", "X-API-Key": "secret123"})
            r2 = c.getresponse(); r2.read()
            self.assertEqual(r2.status, 201)
            c.close()
        finally:
            srv.shutdown(); srv.server_close()


if __name__ == "__main__":
    unittest.main()
