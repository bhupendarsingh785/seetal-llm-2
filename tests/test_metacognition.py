"""tests/test_metacognition.py — calibration, withdraw delta, telemetry."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "metacognition.py")
    spec = importlib.util.spec_from_file_location("metacognition", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_ece_perfect_and_bad():
    m = _m()
    assert m.ece([(1.0, True), (1.0, True)]) == 0.0            # perfect
    assert m.ece([(0.9, False), (0.9, False)]) > 0.5           # overconfident
    assert m.ece([]) == 0.0


def test_withdraw_delta_selective():
    m = _m()
    items = [{"correct": True, "withdrawn": False}, {"correct": False, "withdrawn": True}]
    assert m.withdraw_delta(items) == 1.0
    assert m.withdraw_delta([]) == 0.0


def test_telemetry_real():
    m = _m()
    t = m.telemetry()
    assert "tasks" in t and t["tasks"]["done"] >= 0
