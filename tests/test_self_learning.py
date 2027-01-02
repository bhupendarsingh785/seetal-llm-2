"""tests/test_self_learning.py — predictive self-model + continual learning."""
import importlib.util
import os
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "self_learning.py")
    spec = importlib.util.spec_from_file_location("self_learning", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    d = tempfile.mkdtemp()
    m.EXP = os.path.join(d, "exp.jsonl"); m.PRED = os.path.join(d, "pred.jsonl")
    return m


def test_add_and_predict():
    m = _m()
    m.add_experience("t", 0.7, True)
    m.add_experience("t", 0.6, False)
    assert m.predict("t") == 0.5
    assert len(m.replay(2)) == 2


def test_prediction_error():
    m = _m()
    m.record_prediction("t", 0.9, True)
    m.record_prediction("t", 0.1, False)
    assert m.prediction_error() == 0.1
