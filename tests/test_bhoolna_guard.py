"""tests/test_bhoolna_guard.py — #29 bhoolna guard."""
import importlib.util
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "bhoolna_guard.py")


def _m():
    spec = importlib.util.spec_from_file_location("bhoolna_guard", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_guard_passes():
    r = subprocess.run([sys.executable, SCRIPT], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr


def test_memory_sft_exists_and_pairs():
    p = os.path.join(ROOT, "data", "memory-sft.jsonl")
    assert os.path.exists(p)
    n = sum(1 for l in open(p, encoding="utf-8") if l.strip())
    assert n >= 20


def test_guard_check_function():
    m = _m()
    assert m.check() == []
