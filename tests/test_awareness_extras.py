"""tests/test_awareness_extras.py — probe, RL self-model, awareness bench."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m(name):
    p = os.path.join(ROOT, "scripts", name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_rl_self_model_learns():
    m = _m("rl_self_model")
    r = m.train([{"correct": True}] * 7 + [{"correct": False}] * 3, steps=200)
    assert r["ok"] and r["abs_error"] < 0.15


def test_awareness_bench_all_pass():
    m = _m("awareness_bench")
    r = m.run()
    assert r["total"] == 12 and r["passed"] == 12


def test_mechanistic_probe_runs_or_skips():
    m = _m("mechanistic_probe")
    r = m.run(steps=20)
    if r.get("ok"):
        assert 0.0 <= r["probe_accuracy"] <= 1.0
