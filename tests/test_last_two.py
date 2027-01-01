"""tests/test_last_two.py — tiny_tts + computer_agent."""
import importlib.util
import os
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m(name):
    p = os.path.join(ROOT, "scripts", name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_tiny_tts_synth_and_wav():
    t = _m("tiny_tts")
    s = t.synth("नमस्ते")
    assert len(s) > 1000 and all(-1.0 <= x <= 1.0 for x in s[:200])
    d = tempfile.mkdtemp()
    p = os.path.join(d, "o.wav")
    n = t.write_wav(s, p)
    assert n == len(s) and os.path.getsize(p) > 1000


def test_computer_agent_plans():
    c = _m("computer_agent")
    screen = "Button: Send\nInput: Search\nLink: Settings"
    a = c.plan("type hello in search", screen)
    assert a["action"] == "type" and a["text"] == "hello" and a["target"] == "Search"
    b = c.plan("click send", screen)
    assert b["action"] == "click" and b["target"] == "Send"
    d = c.plan("kuch aur karo", "Button: X")
    assert d["action"] == "done"
    assert c.parse_screen(screen)[0]["role"] == "button"
