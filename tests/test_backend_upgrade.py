import http.client, json, threading, unittest
from backend.app import App, make_server, valid_url
from backend.db import DB
from backend.queue import JobQueue
from backend.rate_limit import TokenBuckets

class Clock:
    def __init__(self): self.t=0
    def __call__(self): return self.t

class BackendTests(unittest.TestCase):
    def test_url_validation(self):
        self.assertTrue(valid_url("https://example.com/a"))
        for x in ("",None,"ftp://example.com","javascript:alert(1)","https://"):
            self.assertFalse(valid_url(x))
    def test_atomic_idempotency(self):
        db=DB()
        results=[]
        def add():
            results.append(db.create_or_get_url("abc123","https://same.test"))
        ts=[threading.Thread(target=add) for _ in range(12)]
        [t.start() for t in ts]; [t.join() for t in ts]
        self.assertEqual(len({r[0]["code"] for r in results}),1)
        self.assertEqual(sum(not r[1] for r in results),1)
    def test_queue_claim_once(self):
        db=DB(); jid=db.add_job("echo",{"x":1}); claims=[]
        def claim(): claims.append(db.next_job(worker_id="w"))
        ts=[threading.Thread(target=claim) for _ in range(10)]
        [t.start() for t in ts]; [t.join() for t in ts]
        self.assertEqual(sum(c is not None for c in claims),1)
    def test_lease_recovery(self):
        db=DB(); db.add_job("echo","x")
        job=db.next_job(now_ts=1,worker_id="w",lease_seconds=2)
        self.assertEqual(job["status"],"running")
        self.assertEqual(db.recover_expired_jobs(ts=4),1)
        self.assertEqual(db.get_job(job["id"])["status"],"queued")
    def test_permanent_failure_dead(self):
        db=DB(); q=JobQueue(db); jid=q.enqueue("not-real",1)
        self.assertTrue(q.run_once())
        self.assertEqual(db.get_job(jid)["status"],"dead")
        self.assertEqual(db.get_job(jid)["attempts"],1)
    def test_limiter_bounded(self):
        clk=Clock(); lim=TokenBuckets(1,0,clock=clk,max_keys=3)
        for i in range(20): lim.allow(str(i))
        self.assertLessEqual(len(lim._buckets),3)
    def test_http_request_id_pagination_ttl_and_validation(self):
        app=App(capacity=1000)
        srv,_=make_server(app); threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            c=http.client.HTTPConnection("127.0.0.1",srv.server_address[1],timeout=3)
            body=json.dumps({"url":"https://example.com","ttl_seconds":60})
            c.request("POST","/shorten",body,{"Content-Type":"application/json","X-Request-ID":"test-req-1"})
            r=c.getresponse(); data=json.loads(r.read()); self.assertEqual(r.status,201)
            self.assertEqual(r.getheader("X-Request-ID"),"test-req-1")
            c.request("GET","/urls?limit=10&offset=0"); r=c.getresponse()
            self.assertEqual(len(json.loads(r.read())["items"]),1)
            c.request("POST","/shorten",b"[]",{"Content-Type":"application/json"})
            self.assertEqual(c.getresponse().status,400)
            c.close()
        finally: srv.shutdown(); srv.server_close(); app.db.close()


    def test_baseline_http_routes_auth_methods_metrics(self):
        app=App(capacity=1000,api_key="secret")
        srv,_=make_server(app); threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            c=http.client.HTTPConnection("127.0.0.1",srv.server_address[1],timeout=3)
            c.request("GET","/health"); r=c.getresponse()
            self.assertEqual(r.status,200); self.assertTrue(json.loads(r.read())["ok"])
            c.request("POST","/jobs",json.dumps({"kind":"square","payload":4}),
                      {"Content-Type":"application/json"})
            self.assertEqual(c.getresponse().status,401)
            c.request("POST","/jobs",json.dumps({"kind":"square","payload":4}),
                      {"Content-Type":"application/json","X-API-Key":"secret"})
            r=c.getresponse(); self.assertEqual(r.status,201); jid=json.loads(r.read())["id"]
            app.queue.run_once()
            c.request("GET",f"/jobs/{jid}"); r=c.getresponse()
            self.assertEqual(json.loads(r.read())["status"],"done")
            c.request("PUT","/health"); r=c.getresponse()
            self.assertEqual(r.status,405); self.assertIn("GET",r.getheader("Allow"))
            c.request("GET","/metrics"); r=c.getresponse()
            self.assertEqual(r.status,200); self.assertIn("requests",json.loads(r.read()))
            c.close()
        finally: srv.shutdown(); srv.server_close(); app.db.close()

    def test_redirect_and_stats_contract(self):
        app=App(capacity=1000)
        out=app.shorten("https://example.org/redirect")
        srv,_=make_server(app); threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            c=http.client.HTTPConnection("127.0.0.1",srv.server_address[1],timeout=3)
            c.request("GET","/"+out["code"]); r=c.getresponse(); r.read()
            self.assertEqual(r.status,302); self.assertEqual(r.getheader("Location"),"https://example.org/redirect")
            c.request("GET","/stats/"+out["code"]); r=c.getresponse()
            self.assertEqual(json.loads(r.read())["hits"],1)
            c.close()
        finally: srv.shutdown(); srv.server_close(); app.db.close()

    def test_invalid_pagination_and_bad_method(self):
        app=App(capacity=1000); srv,_=make_server(app)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            c=http.client.HTTPConnection("127.0.0.1",srv.server_address[1],timeout=3)
            c.request("GET","/urls?limit=1000"); self.assertEqual(c.getresponse().status,400)
            c.request("DELETE","/health"); self.assertEqual(c.getresponse().status,405)
            c.close()
        finally: srv.shutdown(); srv.server_close(); app.db.close()

if __name__=="__main__": unittest.main()
