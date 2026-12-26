"""Bounded, thread-safe in-process token bucket limiter.

For multi-process deployments replace with a shared atomic Redis implementation.
"""
from __future__ import annotations
import threading, time

class TokenBuckets:
    def __init__(self, capacity=20, refill_per_sec=2.0, clock=time.monotonic,
                 max_keys=10000, idle_ttl=900):
        if capacity <= 0 or refill_per_sec < 0 or max_keys < 1 or idle_ttl <= 0:
            raise ValueError("invalid rate limiter configuration")
        self.capacity=float(capacity); self.refill=float(refill_per_sec); self.clock=clock
        self.max_keys=int(max_keys); self.idle_ttl=float(idle_ttl)
        self._buckets={}; self._lock=threading.Lock()

    def allow(self, key):
        key=str(key)[:200]
        with self._lock:
            t=self.clock()
            if len(self._buckets) >= self.max_keys and key not in self._buckets:
                stale=[k for k,(_,last) in self._buckets.items() if t-last >= self.idle_ttl]
                for k in stale: self._buckets.pop(k,None)
                if len(self._buckets) >= self.max_keys:
                    # Evict least recently used bucket; bounded memory is more important than
                    # preserving a stale client's exhausted bucket indefinitely.
                    oldest=min(self._buckets, key=lambda k:self._buckets[k][1])
                    self._buckets.pop(oldest,None)
            tokens,last=self._buckets.get(key,(self.capacity,t))
            tokens=min(self.capacity,tokens+max(0.0,t-last)*self.refill)
            allowed=tokens>=1.0
            self._buckets[key]=(tokens-1.0 if allowed else tokens,t)
            return allowed
