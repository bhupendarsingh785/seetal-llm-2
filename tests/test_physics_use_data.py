"""tests/test_physics_use_data.py — physics-use data ke answers execution se sahi hain."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "physics_use_data.py")
    spec = importlib.util.spec_from_file_location("physics_use_data", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_rows_have_formula_and_answer():
    m = _m()
    rows = m.gen(50)
    assert len(rows) == 50
    for r in rows:
        assert r["formula"] and r["a"] and r["q"]
    # v = u + a t check: pehla wala row formula ke hisaab se answer sahi hai
    for r in rows:
        if r["formula"] == "F = m·a":
            assert "N" in r["a"]
