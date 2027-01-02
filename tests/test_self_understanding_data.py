"""tests/test_self_understanding_data.py — SSMA self-understanding dataset."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "self_understanding_data.py")
    spec = importlib.util.spec_from_file_location("self_understanding_data", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_rows_have_required_fields():
    m = _m()
    r = m.rows()
    assert len(r) >= 10
    for x in r:
        for k in ("task", "prediction", "actual_result", "confidence", "verified_result"):
            assert k in x


def test_confidence_strata():
    m = _m()
    r = m.rows()
    assert any(x["confidence"] >= 0.7 for x in r)
    assert any(x["confidence"] < 0.3 for x in r)
