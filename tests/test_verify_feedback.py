"""tests/test_verify_feedback.py — verification + structured feedback."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(ROOT, "scripts", "verify_feedback.py")


def _m():
    spec = importlib.util.spec_from_file_location("verify_feedback", S)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_empty_answer():
    m = _m()
    r = m.verify("", "kuch context")
    assert r["ok"] is False and "khali answer" in r["issues"]


def test_number_mismatch_caught():
    m = _m()
    r = m.verify("hook 9 second me aata hai", "hook pehle 2 second me aata hai")
    assert r["ok"] is False and any("9" in i for i in r["issues"])
    assert "dobara likho" in r["feedback"]


def test_good_answer_ok():
    m = _m()
    r = m.verify("hook 2 second me aata hai", "hook pehle 2 second me aata hai")
    assert r["ok"] is True and r["feedback"].startswith("theek hai")


def test_low_overlap_flagged():
    m = _m()
    r = m.verify("bilkul alag alag shabd yahan likhe hain", "hook pehle 2 second me aata hai")
    assert r["ok"] is False
