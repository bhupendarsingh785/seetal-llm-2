#!/usr/bin/env python3
"""voice_text.py — TTS ke liye text taiyaar karo: normalize + IPU chunk.

Research (27 Dec 2026):
- Voice-First Nation (Interspeech 2026): numerals, equations, acronyms ko
  poora bolne wale shabd banao (warna TTS galat padhta hai).
- IPU-based TTS (arXiv:2409.11915, IEEE TASLP 2019): Indian bhasha ke lambe
  vaakya tukdo (inter-pausal unit) me todo -> prosody better, repetition kam.
- Prosodic boundary (ACL 2026, Hindi): 42.6% boundaries me punctuation hi nahi hota.

    python3 scripts/voice_text.py "₹1,50,000 ka bill, 12% off, 5:30 par."
"""
from __future__ import annotations

import re
import sys

TWO = ["शून्य", "एक", "दो", "तीन", "चार", "पाँच", "छह", "सात", "आठ", "नौ", "दस", "ग्यारह", "बारह", "तेरह", "चौदह", "पंद्रह", "सोलह", "सत्रह", "अठारह", "उन्नीस", "बीस", "इक्कीस", "बाईस", "तेईस", "चौबीस", "पच्चीस", "छब्बीस", "सत्ताईस", "अट्ठाईस", "उनतीस", "तीस", "इकतीस", "बत्तीस", "तैंतीस", "चौंतीस", "पैंतीस", "छत्तीस", "सैंतीस", "अड़तीस", "उनतालीस", "चालीस", "इकतालीस", "बयालीस", "तैंतालीस", "चवालीस", "पैंतालीस", "छियालीस", "सैंतालीस", "अड़तालीस", "उनचास", "पचास", "इक्यावन", "बावन", "तिरेपन", "चौवन", "पचपन", "छप्पन", "सत्तावन", "अट्ठावन", "उनसठ", "साठ", "इकसठ", "बासठ", "तिरेसठ", "चौंसठ", "पैंसठ", "छियासठ", "सड़सठ", "अड़सठ", "उनहत्तर", "सत्तर", "इकहत्तर", "बहत्तर", "तिहत्तर", "चौहत्तर", "पचहत्तर", "छिहत्तर", "सतहत्तर", "अठहत्तर", "उन्यासी", "अस्सी", "इक्यासी", "बयासी", "तिरासी", "चौरासी", "पचासी", "छियासी", "सत्तासी", "अट्ठासी", "नवासी", "नब्बे", "इक्यानवे", "बानवे", "तिरानवे", "चौरानवे", "पंचानवे", "छियानवे", "सत्तानवे", "अट्ठानवे", "निन्यानवे"]
MONTHS = ["जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त",
          "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"]


def _two(n: int) -> str:
    return TWO[n] if 0 <= n < 100 else str(n)


def number_words(n: int) -> str:
    """Indian system: लाख, करोड़."""
    if n < 0:
        return "माइनस " + number_words(-n)
    if n < 100:
        return _two(n)
    if n < 1000:
        h, r = divmod(n, 100)
        return UNITS[h] + " सौ" + ("" if r == 0 else " " + _two(r))
    if n < 100000:
        th, r = divmod(n, 1000)
        return number_words(th) + " हज़ार" + ("" if r == 0 else " " + number_words(r))
    if n < 10000000:
        lk, r = divmod(n, 100000)
        return number_words(lk) + " लाख" + ("" if r == 0 else " " + number_words(r))
    cr, r = divmod(n, 10000000)
    return number_words(cr) + " करोड़" + ("" if r == 0 else " " + number_words(r))


def _clock(m) -> str:
    h, mi = int(m.group(1)), int(m.group(2))
    h12 = h % 12 or 12
    if mi == 0:
        return number_words(h12) + " बजे"
    if mi == 30:
        return "साढ़े " + number_words(h12)
    if mi == 15:
        return "सवा " + number_words(h12)
    if mi == 45:
        return "पौने " + number_words(h12 + 1)
    return number_words(h12) + " बजकर " + number_words(mi) + " मिनट"


def normalize(text: str) -> str:
    """numbers / ₹ / % / time / date / acronym -> bole jaane wale shabd."""
    s = text
    # date dd/mm/yyyy
    def _date(m):
        d, mo, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if 1 <= mo <= 12:
            return number_words(d) + " " + MONTHS[mo - 1] + " " + number_words(y)
        return m.group(0)
    s = re.sub(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", _date, s)
    # time h:mm
    s = re.sub(r"\b(\d{1,2}):(\d{2})\b", _clock, s)
    # ₹ amount (Indian commas)
    s = re.sub(r"₹\s?([\d,]+)", lambda m: number_words(int(m.group(1).replace(",", ""))) + " रुपये", s)
    # percent
    s = re.sub(r"(\d+(?:\.\d+)?)\s?%", lambda m: number_words(int(float(m.group(1)))) + " प्रतिशत", s)
    # plain numbers (longest first)
    s = re.sub(r"\b\d[\d,]*\b", lambda m: number_words(int(m.group(0).replace(",", ""))), s)
    # acronyms: 2-5 uppercase latin letters -> spell out
    def _acr(m):
        return " ".join(list(m.group(0)))
    s = re.sub(r"\b[A-Z]{2,5}\b", _acr, s)
    return re.sub(r"\s+", " ", s).strip()


def chunk(text: str, max_len: int = 90) -> list[str]:
    """IPU chunk: vaakya todo (। ? ! .) phir lamba ho to , — ; par bhi."""
    parts = re.split(r"(?<=[।?!.])", text)
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if len(p) <= max_len:
            out.append(p)
            continue
        sub = re.split(r"(?<=[,;—–])", p)
        cur = ""
        for x in sub:
            if len(cur) + len(x) > max_len and cur:
                out.append(cur.strip())
                cur = x
            else:
                cur += x
        if cur.strip():
            out.append(cur.strip())
    # koi punctuation hi nahi aur phir bhi lamba -> shabd se todo
    final = []
    for c in out:
        while len(c) > max_len:
            cut = c.rfind(" ", 0, max_len)
            if cut <= 0:
                break
            final.append(c[:cut].strip())
            c = c[cut:].strip()
        if c:
            final.append(c)
    return final


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 0
    t = " ".join(argv)
    print("NORM:", normalize(t))
    for i, c in enumerate(chunk(normalize(t)), 1):
        print(f"  [{i}] {c}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
