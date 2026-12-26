"""backend/rate_limit.py — token bucket, per key (IP)."""
from __future__ import annotations

import threading
import time


class TokenBuckets:
    """Har key ke liye ek bucket: capacity tokens, refill_per_sec refill.

    allow(key) -> True/False. Thread-safe. clock inject karke test me
    time aage badhaya ja sakta hai.
    """

    def __init__(self, capacity: float = 20, refill_per_sec: float = 2.0,
                 clock=time.monotonic):
        self.capacity = float(capacity)
        self.refill = float(refill_per_sec)
        self.clock = clock
        self._buckets = {}
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        with self._lock:
            t = self.clock()
            tokens, last = self._buckets.get(key, (self.capacity, t))
            tokens = min(self.capacity, tokens + (t - last) * self.refill)
            if tokens >= 1.0:
                self._buckets[key] = (tokens - 1.0, t)
                return True
            self._buckets[key] = (tokens, t)
            return False
