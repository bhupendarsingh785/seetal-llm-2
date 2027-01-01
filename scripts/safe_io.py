#!/usr/bin/env python3
"""safe_io.py — sandbox/disk tootne par bhi data safe rahe (1 Jan 2027).

Do cheezein:
  atomic_write(path, text)  — temp file me likho, phir os.replace (aadha likha file kabhi nahi)
  atomic_append(path, lines)— temp copy + append + replace
  retry(fn, tries=3, delay=1.0) — transient error (network/OS) par dobara
"""
from __future__ import annotations

import os
import tempfile
import time


def atomic_write(path: str, text: str) -> None:
    d = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".tmp-", suffix=".part")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def atomic_append(path: str, lines: list[str]) -> int:
    """Purani file + nayi lines -> temp -> replace (crash par bhi file sahi)."""
    old = ""
    if os.path.exists(path):
        try:
            old = open(path, encoding="utf-8").read()
        except OSError:
            old = ""
    add = "".join(l if l.endswith("\n") else l + "\n" for l in lines)
    atomic_write(path, old + add)
    return len(lines)


def retry(fn, tries: int = 3, delay: float = 1.0, on_error=None):
    """Transient failure par dobara; last error raise (ya None agar on_error diya)."""
    last = None
    for i in range(max(1, tries)):
        try:
            return fn()
        except Exception as e:          # noqa: BLE001
            last = e
            if i < tries - 1:
                time.sleep(delay * (i + 1))
    if on_error is not None:
        return on_error(last)
    raise last


if __name__ == "__main__":
    import sys
    p = sys.argv[1] if len(sys.argv) > 1 else "/tmp/safe_io_test.txt"
    atomic_write(p, "hello\n")
    atomic_append(p, ["world\n"])
    print(open(p, encoding="utf-8").read().strip().replace("\n", " | "))
