"""backend/db.py — SQLite storage (urls + jobs) with migration.

26 Dec 2026 (deep research round): idempotency (url unique index),
job retries (attempts, next_run_at) — dekho docs/BACKEND.md.
"""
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
    attempts INTEGER NOT NULL DEFAULT 0,
    next_run_at REAL NOT NULL DEFAULT 0,
    created_at REAL NOT NULL,
    updated_at REAL
);
"""


def now() -> float:
    return time.time()


def _migrate(conn) -> None:
    """Purane DB me naye columns jodo (additive, safe)."""
    cols = {r[1] for r in conn.execute("PRAGMA table_info(jobs)").fetchall()}
    if "attempts" not in cols:
        conn.execute("ALTER TABLE jobs ADD COLUMN attempts INTEGER NOT NULL DEFAULT 0")
    if "next_run_at" not in cols:
        conn.execute("ALTER TABLE jobs ADD COLUMN next_run_at REAL NOT NULL DEFAULT 0")
    try:                        # idempotency: ek url -> ek code
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_urls_url ON urls(url)")
    except sqlite3.IntegrityError:
        pass                    # purane data me duplicate url hain — chhod do
    conn.commit()


class DB:
    """Thread-safe SQLite wrapper (ek connection + lock)."""

    def __init__(self, path: str = ":memory:"):
        self.path = path
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._lock = threading.Lock()
        with self._lock:
            self.conn.executescript(SCHEMA)
            _migrate(self.conn)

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

    def get_by_url(self, url: str):
        """Idempotency — wahi url pehle se hai to uska row do."""
        with self._lock:
            row = self.conn.execute("SELECT * FROM urls WHERE url = ?", (url,)).fetchone()
        return dict(row) if row else None

    def hit(self, code: str) -> None:
        self._run("UPDATE urls SET hits = hits + 1 WHERE code = ?", (code,))

    def count_urls(self) -> int:
        with self._lock:
            return int(self.conn.execute("SELECT COUNT(*) FROM urls").fetchone()[0])

    # ---- jobs ----
    def add_job(self, kind: str, payload) -> int:
        cur = self._run(
            "INSERT INTO jobs (kind, payload, created_at, next_run_at) VALUES (?, ?, ?, 0)",
            (kind, json.dumps(payload), now()))
        return int(cur.lastrowid)

    def next_job(self, now_ts: float | None = None):
        """Sirf wo job jo ab chahiye (next_run_at <= ab)."""
        ts = time.time() if now_ts is None else now_ts
        with self._lock:
            row = self.conn.execute(
                "SELECT * FROM jobs WHERE status = 'queued' AND next_run_at <= ? "
                "ORDER BY id LIMIT 1", (ts,)).fetchone()
        return dict(row) if row else None

    def finish_job(self, job_id: int, status: str, result=None,
                   attempts: int | None = None) -> None:
        if attempts is None:
            self._run("UPDATE jobs SET status = ?, result = ?, updated_at = ? WHERE id = ?",
                      (status, json.dumps(result), now(), job_id))
        else:
            self._run("UPDATE jobs SET status = ?, result = ?, attempts = ?, "
                      "updated_at = ? WHERE id = ?",
                      (status, json.dumps(result), attempts, now(), job_id))

    def retry_job(self, job_id: int, error, next_run_at: float, attempts: int) -> None:
        """Fail hua — wapas queued, attempts +1, agla try next_run_at par."""
        self._run(
            "UPDATE jobs SET status = 'queued', result = ?, attempts = ?, "
            "next_run_at = ?, updated_at = ? WHERE id = ?",
            (json.dumps(error), attempts, next_run_at, now(), job_id))

    def get_job(self, job_id: int):
        with self._lock:
            row = self.conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return dict(row) if row else None

    def count_jobs(self) -> int:
        with self._lock:
            return int(self.conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0])
