#!/usr/bin/env python3
"""contracts.py — Rattle ka contract idea SEETAL me (requires / ensures).

Rattle: fn ke saath `requires` (call se pehle sach) aur `ensures` (baad me sach).
Yahan Python me wahi — decorator ke roop me, runtime check ke saath.

    from contracts import requires, ensures, ContractError

    @requires(lambda x: x >= 0, "x >= 0")
    @ensures(lambda r, x: r >= 0, "result >= 0")
    def sqrt_int(x): ...
"""
from __future__ import annotations

import functools


class ContractError(AssertionError):
    pass


def requires(pred, msg: str = ""):
    """Call se pehle pred(*args, **kwargs) sach hona chahiye."""
    def deco(fn):
        @functools.wraps(fn)
        def w(*a, **kw):
            if not pred(*a, **kw):
                raise ContractError(f"{fn.__name__}: requires fail — {msg or pred.__doc__ or 'condition'}")
            return fn(*a, **kw)
        return w
    return deco


def ensures(pred, msg: str = ""):
    """Call ke baad pred(result, *args, **kwargs) sach hona chahiye."""
    def deco(fn):
        @functools.wraps(fn)
        def w(*a, **kw):
            r = fn(*a, **kw)
            if not pred(r, *a, **kw):
                raise ContractError(f"{fn.__name__}: ensures fail — {msg or pred.__doc__ or 'condition'}")
            return r
        return w
    return deco
