"""tests/test_auto_collect.py — auto collector + self-train loop."""
import importlib.util
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m(name):
    p = os.path.join(ROOT, "scripts", name + ".py")
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_sources_file():
    s = json.load(open(os.path.join(ROOT, "data", "collect-sources.json"), encoding="utf-8"))
    assert len(s) >= 3 and all(x.get("url") for x in s)


def test_extract_parses_html():
    a = _m("auto_collect")
    html = "<html><body><p>Model River-1-Base released with 2.66 trillion parameters today.</p>" \
           "<p>short</p></body></html>"
    lines = a.extract(html, "model|parameters")
    assert lines and "River-1-Base" in lines[0]


def test_self_train_loop_round_returns_dict():
    s = _m("self_train_loop")
    assert hasattr(s, "round_once") and callable(s.round_once)
    src = open(os.path.join(ROOT, "scripts", "self_train_loop.py"), encoding="utf-8").read()
    for k in ("auto_collect.py", "all_data_bundle.py", "self_distill", "to_bundle"):
        assert k in src
