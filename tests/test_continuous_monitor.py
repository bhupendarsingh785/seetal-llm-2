"""tests/test_continuous_monitor.py — khud monitoring."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "continuous_monitor.py")
    spec = importlib.util.spec_from_file_location("continuous_monitor", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_check_runs_and_ok():
    m = _m()
    r = m.check()
    assert "checks" in r and r["checks"].get("sandbox") is True
    assert r["ok"] is True


def test_self_model_limitation_changed():
    sm = os.path.join(ROOT, "scripts", "self_model.py")
    s = open(sm, encoding="utf-8").read()
    assert "sirf message par chalti hoon" not in s
    assert "continuous_monitor" in s
