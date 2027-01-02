"""tests/test_observation.py — trace/span/event + redaction."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "observation.py")
    spec = importlib.util.spec_from_file_location("observation", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_redact_secrets():
    m = _m()
    assert "sk-abcdefghij12345" not in m.redact({"t": "sk-abcdefghij12345"})["t"]
    assert m.redact({"a": "hello"})["a"] == "hello"


def test_trace_span_event():
    m = _m()
    t = m.Trace("t1")
    with t.span("s1"):
        pass
    t.event("e1", x=1)
    t.end(status="ok")
    s = m.summary()
    assert s["lines"] >= 3 and s["span"] >= 1 and s["event"] >= 1
