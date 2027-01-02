"""tests/test_behaviour_self_predict.py — behaviour self-prediction (SAI)."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "behaviour_self_predict.py")
    spec = importlib.util.spec_from_file_location("behaviour_self_predict", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_accuracy_and_discrimination():
    m = _m()
    assert m.accuracy([(1, 1), (0, 0)]) == 1.0
    assert m.discrimination([(0.8, 0.9), (0.2, 0.1)]) == 1.0
    assert m.accuracy([]) == 0.0


def test_effort_prediction():
    m = _m()
    r = m.effort_prediction("q", 40, 55)
    assert r["abs_error"] == 15
