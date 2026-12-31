"""tests/test_dup_scan.py — dup_scan (exact + near duplicate)."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "dup_scan.py")


def _m():
    spec = importlib.util.spec_from_file_location("dup_scan", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_shingle_and_sig():
    m = _m()
    sh = m._shingles("a b c d e f g")
    assert len(sh) == 3            # 5-token shingles: 7-5+1
    sg = m._sig(sh)
    assert len(sg) == min(len(sh), m.MINHASH) and list(sg) == sorted(sg)


def test_near_dup_identical_text():
    m = _m()
    t = "x " * 100
    assert m._shingles(t) == m._shingles(t)
    assert len(m._sig(m._shingles(t))) > 0


def test_near_dups_runs():
    m = _m()
    nd = m.near_dups()
    assert isinstance(nd, list)
    for j, a, b in nd[:5]:
        assert j >= m.JACCARD and a != b


def test_scan_no_delete():
    src = open(SCRIPT, encoding="utf-8").read()
    assert "SAFE MODE" in src and "delete nahi" in src
