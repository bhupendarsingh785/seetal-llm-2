"""tests/test_fetch_fineweb2.py — FineWeb2 Hindi fetch filter."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _m():
    p = os.path.join(ROOT, "scripts", "fetch_fineweb2.py")
    spec = importlib.util.spec_from_file_location("fetch_fineweb2", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_good_filter():
    m = _m()
    hi = "भारत एक विशाल देश है जिसमें अनेक भाषाएँ बोली जाती हैं और यहाँ की संस्कृति बहुत पुरानी है।" * 3
    assert m.good(hi) is True
    assert m.good("chhota") is False
    assert m.good("English text without any devanagari characters here" * 4) is False
