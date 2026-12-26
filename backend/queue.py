"""SQLite job worker with atomic claims, lease recovery and bounded retries."""
from __future__ import annotations
import json, random, threading, time, uuid
from backend.db import DB

class PermanentJobError(Exception):
    """A non-retryable job failure."""

def handle(kind, payload):
    if kind == "echo": return payload
    if kind == "square":
        if isinstance(payload, bool) or not isinstance(payload, (int,float)):
            raise PermanentJobError("square payload must be numeric")
        return payload * payload
    if kind == "count": return len(str(payload))
    raise PermanentJobError(f"unknown job kind: {kind}")

def backoff_seconds(attempt, base=1.0, cap=60.0, rng=random.random):
    if attempt < 0 or base < 0 or cap < 0: raise ValueError("invalid backoff arguments")
    return rng() * min(cap, base * (2 ** max(0, attempt)))

class JobQueue:
    def __init__(self, db: DB, max_attempts=3, base=1.0, cap=60.0,
                 rng=random.random, lease_seconds=60):
        if max_attempts < 1 or lease_seconds <= 0: raise ValueError("invalid queue configuration")
        self.db=db; self.max_attempts=int(max_attempts); self.base=float(base); self.cap=float(cap)
        self.rng=rng; self.lease_seconds=float(lease_seconds)
        self._stop=threading.Event(); self._thread=None; self.worker_id=str(uuid.uuid4())

    def enqueue(self, kind, payload):
        if not isinstance(kind,str) or not kind or len(kind)>100: raise ValueError("invalid job kind")
        return self.db.add_job(kind,payload)

    @staticmethod
    def _settle(fn):
        """Claim kho gaya ho to chup-chaap chhodo — worker thread na mare."""
        try:
            fn()
        except RuntimeError:
            pass

    def run_once(self, now=None):
        ts=time.time() if now is None else now
        self.db.recover_expired_jobs(ts, self.max_attempts)
        job=self.db.next_job(ts, self.worker_id, self.lease_seconds)
        if not job: return False
        token=job["_claim_token"]
        try:
            payload=json.loads(job["payload"]) if job["payload"] else None
            result=handle(job["kind"],payload)
        except PermanentJobError as exc:
            self._settle(lambda: self.db.finish_job(
                job["id"],"dead",{"error":str(exc),"retryable":False},
                attempts=int(job.get("attempts",0))+1,claim_token=token))
            return True
        except Exception as exc:
            attempts=int(job.get("attempts",0))+1
            if attempts>=self.max_attempts:
                self._settle(lambda: self.db.finish_job(
                    job["id"],"dead",{"error":str(exc),"retryable":True},
                    attempts=attempts,claim_token=token))
            else:
                delay=backoff_seconds(attempts-1,self.base,self.cap,self.rng)
                self._settle(lambda: self.db.retry_job(
                    job["id"],{"error":str(exc),"retryable":True},
                    ts+delay,attempts,claim_token=token))
            return True
        self._settle(lambda: self.db.finish_job(job["id"],"done",result,claim_token=token))
        return True

    def drain(self, limit=1000, now=None):
        count=0
        while count<limit and self.run_once(now): count+=1
        return count

    def start(self,poll=0.05):
        if self._thread and self._thread.is_alive(): return
        self._stop.clear()
        def loop():
            while not self._stop.is_set():
                if not self.run_once(): self._stop.wait(poll)
        self._thread=threading.Thread(target=loop,name="seetal-job-worker",daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=3)
            self._thread=None
