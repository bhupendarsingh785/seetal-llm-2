"""tests/test_global_workspace.py — global workspace (GWT)."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "global_workspace.py")
    spec = importlib.util.spec_from_file_location("global_workspace", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_capacity_and_diversity():
    m = _m()
    w = m.Workspace(capacity=2)
    ps = [{"module": "a", "summary": "x y", "salience": 0.9, "pointer": "1"},
          {"module": "b", "summary": "x y", "salience": 0.8, "pointer": "2"},   # dup summary -> prune
          {"module": "c", "summary": "z w", "salience": 0.7, "pointer": "3"},
          {"module": "d", "summary": "q r", "salience": 0.6, "pointer": "4"}]
    got = w.propose(ps)
    assert [g["module"] for g in got] == ["a", "c"]      # capacity 2 + diversity


def test_refractory_and_broadcast():
    m = _m()
    w = m.Workspace()
    w.propose([{"module": "a", "summary": "s", "salience": 0.5, "pointer": "1"}])
    got = w.propose([{"module": "b", "summary": "s2", "salience": 0.5, "pointer": "2"}])   # refractory -> threshold 0.6
    assert got == []
    assert "slots" in w.broadcast()
