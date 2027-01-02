"""tests/test_train_self_understanding.py — self-understanding SFT pairs."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "train_self_understanding.py")
    spec = importlib.util.spec_from_file_location("train_self_understanding", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_pairs_build():
    m = _m()
    p = m.pairs()
    assert len(p) >= 10
    assert all("confidence:" in x for x in p)
