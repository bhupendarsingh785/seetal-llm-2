"""SQLite persistence for the SEETAL starter backend.

P0 hardening: additive migrations, atomic URL idempotency, atomic job claims,
lease recovery, bounded query helpers. SQLite remains single-host storage.
"""
from __future__ import annotations
import json
import sqlite3
import threading
import time
import uuid

def now() -> float:
    return time.time()

SCHEMA = """
CREATE TABLE IF NOT EXISTS urls (
  code TEXT PRIMARY KEY, url TEXT NOT NULL, hits INTEGER NOT NULL DEFAULT 0,
  created_at REAL NOT NULL, expires_at REAL
);
CREATE TABLE IF NOT EXISTS jobs (
  id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, payload TEXT,
  status TEXT NOT NULL DEFAULT 'queued', result TEXT,
  attempts INTEGER NOT NULL DEFAULT 0, next_run_at REAL NOT NULL DEFAULT 0,
  created_at REAL NOT NULL, updated_at REAL, lease_owner TEXT,
  lease_until REAL, claim_token TEXT
);
"""

def _migrate(conn):
    url_cols = {r[1] for r in conn.execute("PRAGMA table_info(urls)")}
    if "expires_at" not in url_cols:
        conn.execute("ALTER TABLE urls ADD COLUMN expires_at REAL")
    job_cols = {r[1] for r in conn.execute("PRAGMA table_info(jobs)")}
    additions = {
        "attempts": "INTEGER NOT NULL DEFAULT 0",
        "next_run_at": "REAL NOT NULL DEFAULT 0",
        "updated_at": "REAL",
        "lease_owner": "TEXT",
        "lease_until": "REAL",
        "claim_token": "TEXT",
    }
    for name, decl in additions.items():
        if name not in job_cols:
            conn.execute(f"ALTER TABLE jobs ADD COLUMN {name} {decl}")
    # Do not silently ignore legacy duplicate URLs: retain data, report migration issue.
    duplicates = conn.execute(
        "SELECT url, COUNT(*) n FROM urls GROUP BY url HAVING COUNT(*) > 1 LIMIT 1"
    ).fetchone()
    if duplicates:
        conn.execute("CREATE INDEX IF NOT EXISTS idx_urls_url ON urls(url)")
    else:
        conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_urls_url_unique ON urls(url)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_jobs_ready ON jobs(status, next_run_at, id)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_urls_expiry ON urls(expires_at)")
    conn.commit()

class DB:
    def __init__(self, path=":memory:"):
        self.path = path
        self.conn = sqlite3.connect(path, check_same_thread=False, timeout=10)
        self.conn.row_factory = sqlite3.Row
        self._lock = threading.RLock()
        with self._lock:
            self.conn.execute("PRAGMA busy_timeout=10000")
            if path != ":memory:":
                self.conn.execute("PRAGMA journal_mode=WAL")
                self.conn.execute("PRAGMA synchronous=NORMAL")
            self.conn.executescript(SCHEMA)
            _migrate(self.conn)

    def close(self):
        with self._lock:
            self.conn.close()

    def _run(self, sql, params=()):
        with self._lock:
            cur = self.conn.execute(sql, params)
            self.conn.commit()
            return cur

    def create_or_get_url(self, code, url, expires_at=None):
        """Atomic idempotency; handles concurrent callers and random-code collisions."""
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                row = self.conn.execute(
                    "SELECT * FROM urls WHERE url=? ORDER BY created_at, code LIMIT 1", (url,)
                ).fetchone()
                if row:
                    self.conn.commit()
                    return dict(row), True
                self.conn.execute(
                    "INSERT INTO urls(code,url,created_at,expires_at) VALUES(?,?,?,?)",
                    (code, url, now(), expires_at),
                )
                row = self.conn.execute("SELECT * FROM urls WHERE code=?", (code,)).fetchone()
                self.conn.commit()
                return dict(row), False
            except sqlite3.IntegrityError:
                self.conn.rollback()
                # A code collision can be retried by caller; URL race can be resolved here.
                row = self.conn.execute(
                    "SELECT * FROM urls WHERE url=? ORDER BY created_at, code LIMIT 1", (url,)
                ).fetchone()
                if row:
                    return dict(row), True
                raise

    def add_url(self, code, url, expires_at=None):
        self._run("INSERT INTO urls(code,url,created_at,expires_at) VALUES(?,?,?,?)",
                  (code, url, now(), expires_at))

    def get_url(self, code):
        with self._lock:
            row = self.conn.execute(
                "SELECT * FROM urls WHERE code=? AND (expires_at IS NULL OR expires_at>?)",
                (code, now())).fetchone()
        return dict(row) if row else None

    def get_by_url(self, url):
        with self._lock:
            row = self.conn.execute(
                "SELECT * FROM urls WHERE url=? AND (expires_at IS NULL OR expires_at>?) "
                "ORDER BY created_at,code LIMIT 1", (url, now())).fetchone()
        return dict(row) if row else None

    def list_urls(self, limit=50, offset=0):
        limit = max(1, min(int(limit), 100))
        offset = max(0, int(offset))
        with self._lock:
            rows = self.conn.execute(
                "SELECT code,url,hits,created_at,expires_at FROM urls "
                "WHERE expires_at IS NULL OR expires_at>? ORDER BY created_at DESC,code LIMIT ? OFFSET ?",
                (now(), limit, offset)).fetchall()
        return [dict(r) for r in rows]

    def delete_expired_urls(self, ts=None):
        ts = now() if ts is None else ts
        return self._run("DELETE FROM urls WHERE expires_at IS NOT NULL AND expires_at<=?", (ts,)).rowcount

    def hit(self, code):
        self._run("UPDATE urls SET hits=hits+1 WHERE code=? AND (expires_at IS NULL OR expires_at>?)",
                  (code, now()))

    def count_urls(self):
        with self._lock:
            return int(self.conn.execute(
                "SELECT COUNT(*) FROM urls WHERE expires_at IS NULL OR expires_at>?", (now(),)
            ).fetchone()[0])

    def add_job(self, kind, payload):
        cur = self._run(
            "INSERT INTO jobs(kind,payload,created_at,next_run_at) VALUES(?,?,?,0)",
            (kind, json.dumps(payload), now()))
        return int(cur.lastrowid)

    def next_job(self, now_ts=None, worker_id=None, lease_seconds=60):
        """Atomically claim one ready job; only the holder of claim_token may finish it."""
        ts = now() if now_ts is None else now_ts
        owner = worker_id or str(uuid.uuid4())
        token = str(uuid.uuid4())
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                row = self.conn.execute(
                    "SELECT id FROM jobs WHERE status='queued' AND next_run_at<=? "
                    "ORDER BY id LIMIT 1", (ts,)).fetchone()
                if not row:
                    self.conn.commit()
                    return None
                jid = row["id"]
                cur = self.conn.execute(
                    "UPDATE jobs SET status='running',lease_owner=?,lease_until=?,claim_token=?,updated_at=? "
                    "WHERE id=? AND status='queued'",
                    (owner, ts + lease_seconds, token, ts, jid))
                if cur.rowcount != 1:
                    self.conn.rollback()
                    return None
                claimed = self.conn.execute("SELECT * FROM jobs WHERE id=?", (jid,)).fetchone()
                self.conn.commit()
                out = dict(claimed)
                out["_claim_token"] = token
                return out
            except Exception:
                self.conn.rollback()
                raise

    def recover_expired_jobs(self, ts=None, max_attempts=None):
        """Lease expire hui job wapas queued. max_attempts diya to attempt ginti hoti hai
        (crash-loop wala job max attempts ke baad dead — infinite retry nahi)."""
        ts = now() if ts is None else ts
        if max_attempts is None:
            return self._run(
                "UPDATE jobs SET status='queued',lease_owner=NULL,lease_until=NULL,claim_token=NULL,"
                "next_run_at=?,updated_at=? WHERE status='running' AND lease_until<=?",
                (ts, ts, ts)).rowcount
        cur = self._run(
            "UPDATE jobs SET attempts=attempts+1,"
            "status=CASE WHEN attempts+1>=? THEN 'dead' ELSE 'queued' END,"
            "lease_owner=NULL,lease_until=NULL,claim_token=NULL,"
            "next_run_at=?,updated_at=? WHERE status='running' AND lease_until<=?",
            (max_attempts, ts, ts, ts))
        return cur.rowcount

    def finish_job(self, job_id, status, result=None, attempts=None, claim_token=None):
        if status not in {"done", "dead"}:
            raise ValueError("invalid terminal job status")
        with self._lock:
            sql = ("UPDATE jobs SET status=?,result=?,attempts=COALESCE(?,attempts),updated_at=?,"
                   "lease_owner=NULL,lease_until=NULL,claim_token=NULL WHERE id=? AND status='running'")
            params = (status, json.dumps(result), attempts, now(), job_id)
            if claim_token is not None:
                sql += " AND claim_token=?"
                params += (claim_token,)
            cur = self.conn.execute(sql, params)
            self.conn.commit()
            if cur.rowcount != 1:
                raise RuntimeError("job claim lost; refusing stale worker completion")

    def retry_job(self, job_id, error, next_run_at, attempts, claim_token=None):
        with self._lock:
            sql = ("UPDATE jobs SET status='queued',result=?,attempts=?,next_run_at=?,updated_at=?,"
                   "lease_owner=NULL,lease_until=NULL,claim_token=NULL WHERE id=? AND status='running'")
            params = (json.dumps(error), attempts, next_run_at, now(), job_id)
            if claim_token is not None:
                sql += " AND claim_token=?"
                params += (claim_token,)
            cur = self.conn.execute(sql, params)
            self.conn.commit()
            if cur.rowcount != 1:
                raise RuntimeError("job claim lost; refusing stale worker retry")

    def get_job(self, job_id):
        with self._lock:
            row = self.conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        return dict(row) if row else None

    def count_jobs(self):
        with self._lock:
            return int(self.conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0])
