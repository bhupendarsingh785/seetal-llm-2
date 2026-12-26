"""voice_text.py test — normalization + IPU chunk."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import voice_text as vt


def test_numbers():
    assert vt.number_words(0) == "शून्य"
    assert vt.number_words(25) == "पच्चीस"
    assert vt.number_words(99) == "निन्यानवे"
    assert vt.number_words(2025) == "दो हज़ार पच्चीस"
    assert vt.number_words(150000) == "एक लाख पचास हज़ार"


def test_normalize_money_percent_time_date():
    assert "रुपये" in vt.normalize("₹1,50,000")
    assert "प्रतिशत" in vt.normalize("12%")
    assert "साढ़े" in vt.normalize("5:30")
    assert "अगस्त" in vt.normalize("15/08/2025")
    assert "S B I" in vt.normalize("SBI")


def test_normalize_no_digits_left():
    out = vt.normalize("2025 me 3 baje 50% ka 1,000")
    assert not any(ch.isdigit() for ch in out), out


def test_chunk():
    t = "ये पहला वाक्य है। ये दूसरा है? और ये तीसरा!"
    c = vt.chunk(t)
    assert len(c) == 3
    long = "एक " * 60
    assert all(len(x) <= 95 for x in vt.chunk(long + "।"))
