"""SEETAL starter HTTP backend — hardened P0 edition.

Still stdlib-only and single-process/single-host. Not a substitute for a
multi-instance Postgres/Redis deployment. See docs/UPGRADE_REPORT_HI.md.
"""
from __future__ import annotations
import collections, json, logging, re, secrets, string, threading, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
from backend.db import DB
from backend.queue import JobQueue
from backend.rate_limit import TokenBuckets

CODE_ALPHABET=string.ascii_lowercase+string.digits
CODE_RE=re.compile(r"^[a-z0-9]{4,16}$")
REQUEST_TIMEOUT=10
MAX_BODY=10_000
LOG=logging.getLogger("seetal.backend")

def new_code(n=6):
    return "".join(secrets.choice(CODE_ALPHABET) for _ in range(n))

def valid_url(u):
    if not isinstance(u,str) or not u or len(u)>2000: return False
    try:
        p=urlparse(u)
        return p.scheme in ("http","https") and bool(p.hostname) and not any(c.isspace() for c in u)
    except ValueError:
        return False

class App:
    def __init__(self,db_path=":memory:",capacity=20,refill=2.0,api_key=None,
                 route_limits=None, default_ttl=None):
        self.db=DB(db_path); self.queue=JobQueue(self.db)
        self.limiter=TokenBuckets(capacity,refill)
        self.route_limits=route_limits or {}
        self.route_limiters={}
        for route, cfg in self.route_limits.items():
            self.route_limiters[route]=TokenBuckets(cfg.get("capacity",capacity),
                                                    cfg.get("refill",refill))
        self.api_key=api_key; self.default_ttl=default_ttl
        self._mlock=threading.Lock()
        self._metrics={"requests":0,"by_status":{},"total_ms":0.0}
        self.recent=collections.deque(maxlen=100)

    def shorten(self,url,ttl_seconds=None):
        if not valid_url(url): raise ValueError("bad url")
        ttl=self.default_ttl if ttl_seconds is None else ttl_seconds
        if ttl is not None and (isinstance(ttl,bool) or not isinstance(ttl,(int,float)) or ttl<=0):
            raise ValueError("ttl must be positive")
        expires=time.time()+ttl if ttl is not None else None
        for _ in range(20):
            try:
                row,existing=self.db.create_or_get_url(new_code(),url,expires)
                return {"code":row["code"],"short":"/"+row["code"],"existing":existing}
            except Exception as exc:
                # Only retry primary-key collisions; surface other database failures.
                if "UNIQUE constraint failed: urls.code" not in str(exc): raise
        raise RuntimeError("code collision")

    def record(self,method,path,status,ms,request_id):
        with self._mlock:
            self._metrics["requests"]+=1
            bs=self._metrics["by_status"]; bs[str(status)]=bs.get(str(status),0)+1
            self._metrics["total_ms"]+=ms
            self.recent.append({"t":round(time.time(),1),"method":method,"path":path[:120],
                                "status":status,"ms":round(ms,2),"request_id":request_id})
        LOG.info(json.dumps({"event":"http_request","request_id":request_id,
                             "method":method,"path":path[:120],"status":status,
                             "duration_ms":round(ms,2)},separators=(",",":")))

    def metrics_snapshot(self):
        with self._mlock:
            n=self._metrics["requests"]
            return {"requests":n,"by_status":dict(self._metrics["by_status"]),
                    "avg_ms":round(self._metrics["total_ms"]/n,2) if n else 0.0,
                    "recent":list(self.recent)[-10:]}

def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        timeout=REQUEST_TIMEOUT
        server_version="SEETALBackend/1"
        sys_version=""
        def log_message(self,*args): pass
        def _begin(self):
            self._t0=time.perf_counter()
            supplied=self.headers.get("X-Request-ID","")
            self.request_id=supplied[:128] if supplied and all(32<=ord(c)<127 for c in supplied) else str(uuid.uuid4())
        def _send(self,status,obj,headers=None):
            body=json.dumps(obj,separators=(",",":"),ensure_ascii=False).encode()
            self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Content-Length",str(len(body)))
            self.send_header("X-Request-ID",self.request_id)
            for k,v in (headers or {}).items(): self.send_header(k,v)
            self.end_headers()
            try: self.wfile.write(body)
            except (BrokenPipeError,ConnectionResetError): pass
            self._record(status)
        def _record(self,status):
            app.record(self.command,urlparse(self.path).path,status,
                       (time.perf_counter()-self._t0)*1000,self.request_id)
        def _rate_ok(self,path):
            limiter=app.route_limiters.get(path,app.limiter)
            if limiter.allow(self.client_address[0]): return True
            self._send(429,{"error":"rate_limited"},{"Retry-After":"1"}); return False
        def _body(self):
            raw_n=self.headers.get("Content-Length")
            if raw_n is None: raise ValueError("Content-Length required")
            try: n=int(raw_n)
            except (TypeError,ValueError): raise ValueError("invalid Content-Length")
            if n<0 or n>MAX_BODY: raise ValueError("body too large or invalid")
            raw=self.rfile.read(n)
            if len(raw)!=n: raise ValueError("incomplete body")
            value=json.loads(raw.decode("utf-8"))
            if not isinstance(value,dict): raise ValueError("JSON object required")
            return value
        def _auth_ok(self):
            if not app.api_key: return True
            import hmac
            if hmac.compare_digest(self.headers.get("X-API-Key",""),app.api_key): return True
            self._send(401,{"error":"unauthorized"}); return False
        def do_GET(self):
            self._begin()
            path=urlparse(self.path).path
            if not self._rate_ok(path): return
            if path=="/health":
                return self._send(200,{"ok":True,"urls":app.db.count_urls(),"jobs":app.db.count_jobs()})
            if path=="/metrics": return self._send(200,app.metrics_snapshot())
            if path=="/urls":
                q=parse_qs(urlparse(self.path).query)
                try:
                    limit=int(q.get("limit",["50"])[0]); offset=int(q.get("offset",["0"])[0])
                    if limit<1 or limit>100 or offset<0: raise ValueError()
                except ValueError: return self._send(400,{"error":"limit must be 1..100 and offset >= 0"})
                return self._send(200,{"items":app.db.list_urls(limit,offset),"limit":limit,"offset":offset})
            if path.startswith("/stats/"):
                row=app.db.get_url(path[len("/stats/"):])
                if not row: return self._send(404,{"error":"not found"})
                return self._send(200,{"code":row["code"],"url":row["url"],"hits":row["hits"],
                                       "expires_at":row.get("expires_at")})
            if path.startswith("/jobs/"):
                try: jid=int(path[len("/jobs/"):])
                except ValueError: return self._send(400,{"error":"bad id"})
                row=app.db.get_job(jid)
                if not row: return self._send(404,{"error":"not found"})
                result=json.loads(row["result"]) if row["result"] else None
                return self._send(200,{"id":row["id"],"kind":row["kind"],"status":row["status"],
                                       "attempts":row["attempts"],"result":result})
            code=path.lstrip("/")
            if CODE_RE.fullmatch(code):
                row=app.db.get_url(code)
                if row:
                    app.db.hit(code); self.send_response(302)
                    self.send_header("Location",row["url"]); self.send_header("Content-Length","0")
                    self.send_header("X-Request-ID",self.request_id); self.end_headers(); self._record(302); return
            return self._send(404,{"error":"not found"})
        def do_POST(self):
            self._begin()
            path=urlparse(self.path).path
            if not self._rate_ok(path): return
            if path=="/jobs" and not self._auth_ok(): return
            try: body=self._body()
            except (ValueError,UnicodeDecodeError,json.JSONDecodeError):
                return self._send(400,{"error":"invalid JSON request body"})
            if path=="/shorten":
                try:
                    ttl=body.get("ttl_seconds")
                    out=app.shorten(body.get("url"),ttl)
                except ValueError as exc: return self._send(400,{"error":str(exc)})
                return self._send(201,out)
            if path=="/jobs":
                kind=body.get("kind")
                if not isinstance(kind,str) or not kind: return self._send(400,{"error":"kind required"})
                try: jid=app.queue.enqueue(kind,body.get("payload"))
                except ValueError as exc: return self._send(400,{"error":str(exc)})
                return self._send(201,{"id":jid,"status":"queued"})
            return self._send(404,{"error":"not found"})
        def _not_allowed(self):
            self._begin()
            return self._send(405,{"error":"method not allowed"},{"Allow":"GET, POST"})
        do_PUT=do_DELETE=do_PATCH=_not_allowed
    Handler.app=app
    return Handler

def make_server(app=None,host="127.0.0.1",port=0):
    app=app or App()
    srv=ThreadingHTTPServer((host,port),make_handler(app)); srv.daemon_threads=True
    return srv,app

def main(argv=None):
    import argparse
    ap=argparse.ArgumentParser(description="SEETAL backend")
    ap.add_argument("--host",default="127.0.0.1"); ap.add_argument("--port",type=int,default=8000)
    ap.add_argument("--db",default="backend.sqlite3"); ap.add_argument("--api-key",default=None)
    a=ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO)
    app=App(db_path=a.db,api_key=a.api_key); app.queue.start()
    srv,_=make_server(app,a.host,a.port)
    print(f"SEETAL backend on http://{a.host}:{a.port} (db={a.db})")
    try: srv.serve_forever()
    except KeyboardInterrupt: pass
    finally:
        srv.shutdown(); srv.server_close(); app.queue.stop(); app.db.close()
    return 0

if __name__=="__main__": raise SystemExit(main())
