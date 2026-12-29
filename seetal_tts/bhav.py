"""bhav.py — bhav conditioning: emotion id + prosody jugaad (rate, pitch)."""
from __future__ import annotations

# 10 core bhav (hamare vaani sentences ke)
BHAVS = ["neutral", "prem", "haasya", "shok", "krodh", "utsaah", "bhay", "jugupsa", "vismay", "chinta", "lajja"]
BHAV2ID = {b: i for i, b in enumerate(BHAVS)}
N_BHAV = len(BHAVS)

# jugaad prosody table: bhav -> (rate, pitch_st) — bina retrain ke bhav ka ehsaas
PROSODY = {
    "neutral": (1.00, 0.0),
    "prem": (0.95, 1.0),
    "haasya": (1.08, 2.0),
    "shok": (0.88, -2.0),
    "krodh": (1.12, 2.5),
    "utsaah": (1.10, 3.0),
    "bhay": (1.15, 3.5),
    "jugupsa": (0.95, -1.5),
    "vismay": (1.05, 4.0),
    "chinta": (0.92, -1.0),
    "lajja": (0.90, 1.5),
}


def bhav_id(name: str) -> int:
    return BHAV2ID.get((name or "").strip().lower(), 0)


def prosody(name: str) -> tuple[float, float]:
    return PROSODY.get((name or "").strip().lower(), PROSODY["neutral"])


# chehra/muscle + haath ka jugaad table: bhav -> expression params
EXPRESSION = {
    "neutral": {"brow": 0.0, "eye": 1.0, "mouth": 0.0, "hand": 0.0},
    "prem": {"brow": 0.1, "eye": 0.9, "mouth": 0.5, "hand": 0.3},
    "haasya": {"brow": 0.2, "eye": 0.8, "mouth": 1.0, "hand": 0.5},
    "shok": {"brow": -0.4, "eye": 0.6, "mouth": -0.6, "hand": 0.1},
    "krodh": {"brow": 0.8, "eye": 1.2, "mouth": -0.4, "hand": 0.9},
    "utsaah": {"brow": 0.5, "eye": 1.1, "mouth": 0.9, "hand": 0.8},
    "bhay": {"brow": 0.7, "eye": 1.4, "mouth": -0.2, "hand": 0.6},
    "jugupsa": {"brow": 0.3, "eye": 0.8, "mouth": -0.5, "hand": 0.2},
    "vismay": {"brow": 0.9, "eye": 1.5, "mouth": 0.7, "hand": 0.4},
    "chinta": {"brow": 0.2, "eye": 0.9, "mouth": -0.2, "hand": 0.3},
    "lajja": {"brow": 0.1, "eye": 0.7, "mouth": 0.2, "hand": 0.2},
}


def expression(name: str) -> dict:
    return EXPRESSION.get((name or "").strip().lower(), EXPRESSION["neutral"])
