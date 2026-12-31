"""tests/test_tts_sizes.py — seetal_tts size presets (upgrade 31 Dec)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def test_sizes_exist_and_scale():
    from seetal_tts.model import SeetalTTS, count_parameters
    from seetal_tts.train import SIZES
    assert set(SIZES) >= {"small", "base", "large"}
    p = {k: count_parameters(SeetalTTS(dim=d, layers=l, heads=h)) for k, (d, l, h) in SIZES.items()}
    assert p["small"] < p["base"] < p["large"]
    assert p["base"] > 1_000_000 and p["large"] > 2_000_000
