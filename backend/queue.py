"""backend/queue.py — SQLite-backed job queue + worker thread."""
from __future__ import annotations

import json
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


class JobQueue:
    def __init__(self, db: DB):
        self.db = db
        self._stop = threading.Event()
        self._thread = None

    def enqueue(self, kind: str, payload) -> int:
        return self.db.add_job(kind, payload)

    def run_once(self) -> bool:
        """Ek job chalao. Koi queued job na ho to False."""
        job = self.db.next_job()
        if not job:
            return False
        try:
            payload = json.loads(job["payload"]) if job["payload"] else None
            result = handle(job["kind"], payload)
            self.db.finish_job(job["id"], "done", result)
        except Exception as e:                       # job fail -> status error
            self.db.finish_job(job["id"], "error", {"error": str(e)})
        return True

    def drain(self, limit: int = 1000) -> int:
        n = 0
        while n < limit and self.run_once():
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
