#!/usr/bin/env python3
"""hindi_lang.py — SEETAL ka apna Hindi bhasha system.

    python3 scripts/hindi_lang.py prem            # shabd + phrases
    python3 scripts/hindi_lang.py --list          # saare bhav
    python3 scripts/hindi_lang.py --sentence shok "बारिश"
    python3 scripts/hindi_lang.py --sentences prem 5
Bhav (emotion) ke hisab se shabdawali + vakya banata hai.
"""
from __future__ import annotations

import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEX = os.path.join(ROOT, "data", "hindi-emotion-lexicon.jsonl")

# vakya ke dhanche (template). {word} = bhav ka shabd, {phrase} = bhav ka vaakya,
# {topic} = jo baat ho rahi hai. Danda (।) Hindi ka poorn viram hai.
TEMPLATES = {
    "prem": ["{topic} में {word} की झलक है।", "{word} — यही इस बात का भाव है।", "{phrase} — {word} के साथ।", "{topic} में {word} है।"],
    "haasya": ["{topic} में {word} है।", "{phrase}!", "{topic} पर {word} की झलक है।"],
    "shok": ["{topic} में {word} है।", "{word} — यही इस बात का भाव है।", "{phrase}।", "{topic} में {word} की झलक है।"],
    "krodh": ["{topic} में {word} है।", "{phrase}।", "{topic} में {word} की झलक है।"],
    "utsaah": ["{topic} में {word} है।", "{phrase}!", "{word} — यही इस बात का भाव है।"],
    "bhay": ["{topic} में {word} है।", "{phrase}।", "{word} — यही इस बात का भाव है।"],
    "jugupsa": ["{topic} में {word} है।", "{phrase}।", "{word} — यही इस बात का भाव है।"],
    "vismay": ["{topic} में {word} है।", "{phrase}!", "{topic} में {word} की झलक है।"],
    "chinta": ["{topic} में {word} है।", "{phrase}।", "{topic} में {word} की छाया है।"],
    "lajja": ["{topic} में {word} है।", "{phrase}।", "{topic} में {word} की झलक है।"],
}

# naye dhanche (variety ke liye) — 27 Dec 2026
EXTRA = {
    "prem": ["{topic} से {word} उभरता है।", "{word} — इसी में सुकून है।"],
    "haasya": ["{topic} में {word} की गूँज है।", "{phrase} — {word} भरा है।"],
    "shok": ["{topic} में {word} की छाया है।", "{word} — चुपचाप सा भारीपन।"],
    "krodh": ["{topic} में {word} उबलता है।", "{word} — बात साफ़ है।"],
    "utsaah": ["{topic} में {word} भरी है।", "{word} — चलो, आगे बढ़ें।"],
    "bhay": ["{topic} में {word} की हलचल है।", "{word} — सँभल कर।"],
    "jugupsa": ["{topic} में {word} जागती है।", "{word} — यही सच है।"],
    "vismay": ["{topic} में {word} है।", "{word} — यकीन नहीं हो रहा।"],
    "chinta": ["{topic} से {word} उभरती है।", "{word} — मन भारी है।"],
    "lajja": ["{topic} से {word} उभरती है।", "{word} — सिर झुक गया।"],
}
for _k, _v in EXTRA.items():
    if _k in TEMPLATES:
        TEMPLATES[_k] = TEMPLATES[_k] + _v

DEFAULT_TOPIC = {
    "prem": "तुम्हारी बात", "haasya": "इस बात", "shok": "इस खबर", "krodh": "इस बात",
    "utsaah": "इस काम", "bhay": "इस रात", "jugupsa": "इस बात", "vismay": "इस नज़ारे",
}


def load_lexicon(path: str = LEX) -> dict:
    """emotion -> {hindi, words, phrases}"""
    out = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            out[d["emotion"]] = d
    return out


def words_for(emotion: str, lexicon: dict | None = None) -> list[str]:
    lex = lexicon or load_lexicon()
    e = lex.get(emotion)
    return list(e["words"]) if e else []


def phrases_for(emotion: str, lexicon: dict | None = None) -> list[str]:
    lex = lexicon or load_lexicon()
    e = lex.get(emotion)
    return list(e["phrases"]) if e else []


def sentence(emotion: str, topic: str | None = None, seed: int | None = None,
             lexicon: dict | None = None) -> str | None:
    """Ek vakya banao — bhav ke shabd + template se. emotion na mile to None."""
    lex = lexicon or load_lexicon()
    e = lex.get(emotion)
    if not e:
        return None
    rnd = random.Random(seed)
    t = rnd.choice(TEMPLATES[emotion])
    return t.format(
        word=rnd.choice(e["words"]),
        phrase=rnd.choice(e["phrases"]),
        topic=topic or DEFAULT_TOPIC.get(emotion, "ये बात"),
    )


def sentences(emotion: str, n: int = 5, topic: str | None = None, seed: int | None = None) -> list[str]:
    """n alag-alag vakya (same seed se wahi)."""
    out, seen = [], set()
    i = 0
    base = 0 if seed is None else seed
    while len(out) < n and i < n * 20:
        s = sentence(emotion, topic, base + i, )
        i += 1
        if s and s not in seen:
            seen.add(s)
            out.append(s)
    return out


def main(argv: list[str]) -> int:
    lex = load_lexicon()
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--list":
        print(" ".join(lex))
        return 0
    if argv[0] == "--sentence":
        e = argv[1] if len(argv) > 1 else ""
        topic = argv[2] if len(argv) > 2 else None
        s = sentence(e, topic, seed=7, lexicon=lex)
        if not s:
            print("nahi mila:", e, "| available:", " ".join(lex))
            return 1
        print(s)
        return 0
    if argv[0] == "--sentences":
        e = argv[1] if len(argv) > 1 else ""
        n = int(argv[2]) if len(argv) > 2 else 5
        for s in sentences(e, n, seed=7):
            print("·", s)
        return 0
    e = argv[0]
    if e not in lex:
        print("nahi mila:", e, "| available:", " ".join(lex))
        return 1
    d = lex[e]
    print(d["hindi"], "—", " ".join(d["words"]))
    for p in d["phrases"]:
        print("  ·", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
