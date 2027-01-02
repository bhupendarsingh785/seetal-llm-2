"""tests/test_self_model.py — Self-Model Engine (SSMA foundation)."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "self_model.py")
    spec = importlib.util.spec_from_file_location("self_model", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_build_has_identity_and_limits():
    m = _m()
    mod = m.build()
    assert mod["identity"]["name"] == "SEETAL"
    assert mod["architecture"]["scripts"] > 50
    assert mod["limitations"]                      # imandaari: limitations khaali nahi


def test_verify_matches_real_system():
    m = _m()
    mod = m.build()
    v = m.verify(mod)
    assert v["ok"] is True, v["checks"]
