"""tests/test_self_awareness_eval.py — SSMA 12 tests."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "self_awareness_eval.py")
    spec = importlib.util.spec_from_file_location("self_awareness_eval", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_twelve_tests_pass():
    m = _m()
    r = m.tests()
    assert len(r) == 12
    failed = [x["test"] for x in r if not x["ok"]]
    assert not failed, failed
