"""tests/test_fetch_sangraha.py — Sangraha stream script ka quality filter."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "fetch_sangraha.py")
    spec = importlib.util.spec_from_file_location("fetch_sangraha", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_good_filter():
    m = _m()
    hindi = "भारत एक विशाल देश है जिसमें अनेक भाषाएँ बोली जाती हैं और यहाँ की संस्कृति बहुत पुरानी है।" * 3
    assert m.good(hindi) is True
    assert m.good("short") is False
    assert m.good("This is English text only, no devanagari at all." * 3) is False
