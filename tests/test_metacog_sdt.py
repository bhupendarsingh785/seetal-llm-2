"""tests/test_metacog_sdt.py — meta-d', d', uncertainty attribution."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "metacog_sdt.py")
    spec = importlib.util.spec_from_file_location("metacog_sdt", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_meta_d_positive_when_confidence_informative():
    m = _m()
    good = [{"confidence": 0.9, "correct": True}, {"confidence": 0.2, "correct": False}]
    r = m.meta_d_prime(good)
    assert r["meta_d"] > 0
    assert m.meta_d_prime([])["meta_d"] == 0.0


def test_d_prime_and_attribution():
    m = _m()
    assert m.d_prime(9, 1, 10, 10) > 1.0
    assert m.attribute_uncertainty("pata nahi", ["ctx"], 0.2)["type"] == "model"
    assert m.attribute_uncertainty("", [], 0.1)["type"] == "data"
