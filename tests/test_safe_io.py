"""tests/test_safe_io.py — atomic write, atomic append, retry, sandbox health."""
import importlib.util
import os
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m(name):
    p = os.path.join(ROOT, "scripts", name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_atomic_write_and_append():
    s = _m("safe_io")
    d = tempfile.mkdtemp(); p = os.path.join(d, "f.txt")
    s.atomic_write(p, "a\n")
    s.atomic_append(p, ["b", "c\n"])
    assert open(p, encoding="utf-8").read() == "a\nb\nc\n"
    # koi .tmp file bachi nahi
    assert not [x for x in os.listdir(d) if x.startswith(".tmp-")]


def test_retry_recovers():
    s = _m("safe_io")
    calls = {"n": 0}
    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise OSError("transient")
        return "ok"
    assert s.retry(flaky, tries=3, delay=0.01) == "ok"
    assert calls["n"] == 3
    assert s.retry(lambda: (_ for _ in ()).throw(OSError("x")), tries=2, delay=0.01, on_error=lambda e: "fallback") == "fallback"


def test_sandbox_health_ok():
    h = _m("sandbox_health")
    r = h.run()
    assert r["ok"] is True, [c for c in r["checks"] if not c["ok"]]


def test_silent_fail_check_ok():
    s = _m("silent_fail_check")
    r = s.check()
    assert r["ok"] is True, [i for i in r["issues"] if i.get("sev") == "high"]
    assert r["high"] == 0


def test_silent_fail_rules_fire():
    """rules kaam karti hain: except: pass aur || true pakde jaate hain."""
    s = _m("silent_fail_check")
    import tempfile
    d = tempfile.mkdtemp()
    f = os.path.join(d, "x.py")
    open(f, "w").write("try:\n    x=1\nexcept Exception:\n    pass\n")
    issues = s.py_issues(f)
    assert any(i["rule"] == "no-action" for i in issues)
