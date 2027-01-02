"""tests/test_self_perception.py — multimodal self-perception + identity continuity."""
import importlib.util
import os
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "self_perception.py")
    spec = importlib.util.spec_from_file_location("self_perception", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    d = tempfile.mkdtemp()
    m.HIST = os.path.join(d, "hist.jsonl"); m.SENSE = os.path.join(d, "sense.json")
    return m


def test_sense_honest():
    m = _m()
    s = m.sense()
    assert s["camera"] in ("available", "unavailable")
    assert s["filesystem"] == "available"


def test_prediction_error_and_history():
    m = _m()
    pe = m.prediction_error({"camera": "available"}, {"camera": "unavailable"})
    assert pe["mismatch"] == 1 and pe["error_rate"] == 1.0
    m.record("camera", "unavailable", "test")
    assert len(m.history(5)) == 1
