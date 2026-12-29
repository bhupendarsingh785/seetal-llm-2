"""visemes.py — phoneme -> viseme (mouth shape) — lip-sync ke liye.

Video me kirdaar ka muh phoneme ke hisaab se khulta-band hota hai.
Visemes: A (aa), E, I, O, U, M (band muh), F (dant hoth), T, K, S, R, N, rest.
"""
from __future__ import annotations

# IPA-ish char -> viseme
VISEME_MAP = {
    "a": "A", "aː": "A", "ə": "E", "ɛ": "E", "eː": "E",
    "ɪ": "I", "iː": "I", "ʊ": "U", "uː": "U", "oː": "O", "ɔ": "O",
    "m": "M", "p": "M", "b": "M",
    "f": "F", "v": "F", "ʋ": "F",
    "t̪": "T", "t": "T", "ʈ": "T", "d̪": "T", "ɖ": "T",
    "k": "K", "ɡ": "K", "g": "K", "q": "K",
    "s": "S", "ʃ": "S", "ʂ": "S", "z": "S",
    "r": "R", "ɽ": "R", "l": "R",
    "n": "N", "ɳ": "N", "ŋ": "N", "ɲ": "N",
    "j": "I", "dʒ": "S", "tʃ": "S", "h": "H",
}
REST = "rest"


def phoneme_to_viseme(ch: str) -> str:
    return VISEME_MAP.get(ch, REST)


def text_to_visemes(phonemes: str) -> list[str]:
    """phoneme string -> viseme list (consecutive duplicates hata do)."""
    out = []
    for ch in phonemes:
        v = phoneme_to_viseme(ch)
        if not out or out[-1] != v:
            out.append(v)
    return out


VISEMES = sorted(set(VISEME_MAP.values())) + [REST]
