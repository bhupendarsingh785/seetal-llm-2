"""phonemes.py — apna phoneme vocab aur text -> id encoding (hindi_g2p par)."""
from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if os.path.join(ROOT, "scripts") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT, "scripts"))

import hindi_g2p as g2p  # noqa: E402

PAD = "<pad>"
# hamare g2p ke output chars + pad
CHARS = sorted(set(
    " !,-abdeghijklmnoprstuɔɖəɛɡɪɳʂʃʈʊʋʒʰʱː̪̃।—"
))
VOCAB = [PAD] + CHARS
CHAR2ID = {c: i for i, c in enumerate(VOCAB)}
ID2CHAR = {i: c for c, i in CHAR2ID.items()}
PAD_ID = 0


from . import shabdawali as _sh  # noqa: E402


def text_to_phonemes(text: str) -> str:
    """shabdawali (word lexicon) pehle, phir g2p fallback."""
    lex = _sh.load()
    parts = []
    for w in text.split():
        key = w.strip("।,.-—!?\"'()[]")
        if not key:
            continue
        ph = lex.get(key)
        if ph is None:
            ph = g2p.word_to_phonemes(key) if hasattr(g2p, "word_to_phonemes") else ""
        if ph:
            parts.append(ph)
    if not parts:
        return g2p.sentence_to_phonemes(text)
    return " ".join(parts)


def text_to_ids(text: str) -> list[int]:
    ph = text_to_phonemes(text)
    return [CHAR2ID.get(c, PAD_ID) for c in ph if c in CHAR2ID]


def ids_to_text(ids) -> str:
    return "".join(ID2CHAR.get(int(i), "") for i in ids)
