"""backend/db.py — SQLite storage (urls + jobs)."""
from __future__ import annotations

import json
import sqlite3
import threading
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS urls (
    code TEXT PRIMARY KEY,
    url TEXT NOT NULL,
    hits INTEGER NOT NULL DEFAULT 0,
    created_at REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    kind TEXT NOT NULL,
    payload TEXT,
    status TEXT NOT NULL DEFAULT 'queued',
    result TEXT,
    created_at REAL NOT NULL,
    updated_at REAL
);
"""


def now() -> float:
    return time.time()


class DB:
    """Thread-safe SQLite wrapper (ek connection + lock)."""

    def __init__(self, path: str = ":memory:"):
        self.path = path
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        with self._lock:
            self.conn.executescript(SCHEMA)

    def _run(self, sql: str, params=()):
        with self._lock:
            cur = self.conn.execute(sql, params)
            self.conn.commit()
            return cur

    # ---- urls ----
    def add_url(self, code: str, url: str) -> None:
        self._run("INSERT INTO urls (code, url, created_at) VALUES (?, ?, ?)",
                  (code, url, now()))

    def get_url(self, code: str):
        with self._lock:
            row = self.conn.execute("SELECT * FROM urls WHERE code = ?", (code,)).fetchone()
        return dict(row) if row else None

    def hit(self, code: str) -> None:
        self._run("UPDATE urls SET hits = hits + 1 WHERE code = ?", (code,))

    def count_urls(self) -> int:
        with self._lock:
            return int(self.conn.execute("SELECT COUNT(*) FROM urls").fetchone()[0])

    # ---- jobs ----
    def add_job(self, kind: str, payload) -> int:
        cur = self._run("INSERT INTO jobs (kind, payload, created_at) VALUES (?, ?, ?)",
                        (kind, json.dumps(payload), now()))
        return int(cur.lastrowid)

    def next_job(self):
        with self._lock:
            row = self.conn.execute(
                "SELECT * FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1").fetchone()
        return dict(row) if row else None

    def finish_job(self, job_id: int, status: str, result=None) -> None:
        self._run("UPDATE jobs SET status = ?, result = ?, updated_at = ? WHERE id = ?",
                  (status, json.dumps(result), now(), job_id))

    def get_job(self, job_id: int):
        with self._lock:
            row = self.conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return dict(row) if row else None

    def count_jobs(self) -> int:
        with self._lock:
            return int(self.conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0])
