"""backend/queue.py — SQLite-backed job queue + worker, retry with backoff+jitter.

Retry policy (deep research, 26 Dec 2026):
  - attempt fail -> status wapas 'queued', attempts +1, next_run_at = now + delay
  - delay = full jitter: random(0, min(cap, base * 2^(attempt-1)))   [AWS blog]
  - max_attempts ke baad -> status 'dead' (dead letter) — dobara nahi
"""
from __future__ import annotations

import json
import random
import threading
import time

from backend.db import DB


def handle(kind: str, payload):
    """Job kinds (chhote, test-friendly)."""
    if kind == "echo":
        return payload
    if kind == "square":
        return payload * payload
    if kind == "count":
        return len(str(payload))
    raise ValueError(f"unknown job kind: {kind}")


def backoff_seconds(attempt: int, base: float = 1.0, cap: float = 60.0,
                    rng=random.random) -> float:
    """Full jitter: random(0, min(cap, base * 2**attempt)). attempt 0-based."""
    return rng() * min(cap, base * (2 ** max(0, attempt)))


class JobQueue:
    def __init__(self, db: DB, max_attempts: int = 3, base: float = 1.0,
                 cap: float = 60.0, rng=random.random):
        self.db = db
        self.max_attempts = int(max_attempts)
        self.base = float(base)
        self.cap = float(cap)
        self.rng = rng
        self._stop = threading.Event()
        self._thread = None

    def enqueue(self, kind: str, payload) -> int:
        return self.db.add_job(kind, payload)

    def run_once(self, now: float | None = None) -> bool:
        """Ek job chalao. Koi ready job na ho to False."""
        ts = time.time() if now is None else now
        job = self.db.next_job(ts)
        if not job:
            return False
        try:
            payload = json.loads(job["payload"]) if job["payload"] else None
            result = handle(job["kind"], payload)
            self.db.finish_job(job["id"], "done", result)
        except Exception as e:
            attempts = int(job.get("attempts", 0)) + 1
            if attempts >= self.max_attempts:
                self.db.finish_job(job["id"], "dead",
                                   {"error": str(e), "attempts": attempts},
                                   attempts=attempts)
            else:
                delay = backoff_seconds(attempts - 1, self.base, self.cap, self.rng)
                self.db.retry_job(job["id"], {"error": str(e), "attempts": attempts},
                                  ts + delay, attempts)
        return True

    def drain(self, limit: int = 1000, now: float | None = None) -> int:
        n = 0
        while n < limit and self.run_once(now):
            n += 1
        return n

    def start(self, poll: float = 0.05) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()

        def loop():
            while not self._stop.is_set():
                if not self.run_once():
                    time.sleep(poll)

        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
            self._thread = None
