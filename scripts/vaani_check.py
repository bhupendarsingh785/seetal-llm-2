#!/usr/bin/env python3
"""vaani_check.py — VAANI ka layer-by-layer check (duplicate, gap, galtiyan)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "scripts"))
from seetal_tts.bhav import BHAVS
from voice_engine import resolve_base_voice, KOKORO_HINDI
from voice_profiles import PROFILES

REQ = ("id", "name", "gender", "teacher", "base_voice", "pitch_st", "rate", "bhav")
problems = []

d = json.load(open(os.path.join(ROOT, "data", "vaani-voices.json"), encoding="utf-8"))
vs = d.get("voices", [])
print("L1 voices:", len(vs), "| count field:", d.get("count"), "| system:", d.get("system"))
if d.get("count") != len(vs): problems.append(f"count field {d.get('count')} != {len(vs)}")

# L2 ids
ids = [v.get("id") for v in vs]
if len(ids) != len(set(ids)): problems.append("duplicate id")
if None in ids: problems.append("missing id")

# L3 fields
for v in vs:
    for k in REQ:
        if k not in v or str(v[k]).strip() == "" and k != "pitch_st":
            problems.append(f"missing {k}: {v.get('id')}")

# L4 names duplicate
names = [v.get("name") for v in vs]
dupn = {n for n in names if names.count(n) > 1}
if dupn: problems.append(f"duplicate name: {dupn}")

# L5 combo duplicate (what voice actually does)
seen = {}; dups = []
for i, v in enumerate(vs):
    key = (resolve_base_voice(v, i), v.get("pitch_st", 0), v.get("rate", 1.0), v.get("bhav"))
    if key in seen: dups.append((v["id"], seen[key]))
    seen[key] = v["id"]
if dups: problems.append(f"duplicate combo: {dups}")

# L6 base_voice: koi invalid teacher voice bacha?
bad = [(v["id"], v.get("base_voice")) for i, v in enumerate(vs) if v.get("base_voice") not in KOKORO_HINDI]
print("L6 base_voice non-Kokoro (fallback hoga):", len(bad))

# L7 profile field -> PROFILES me hai?
prof = [v for v in vs if v.get("profile")]
missp = [v["id"] for v in prof if v["profile"] not in PROFILES]
if missp: problems.append(f"profile missing: {missp}")
print("L7 profiles:", len(prof), "| PROFILES:", len(PROFILES))

# L8 bhav valid?
badb = [(v["id"], v.get("bhav")) for v in vs if v.get("bhav") not in BHAVS]
if badb: problems.append(f"invalid bhav: {badb}")

# L9 matrix
mp = os.path.join(ROOT, "data", "vaani-bhav-matrix.json")
if os.path.exists(mp):
    m = json.load(open(mp, encoding="utf-8"))
    print("L9 matrix rows:", m.get("count"), "expected", len(vs) * len(BHAVS))
    if m.get("count") != len(vs) * len(BHAVS): problems.append("matrix count mismatch")
    keys = {(r["voice"], r["bhav"]) for r in m.get("rows", [])}
    if len(keys) != m.get("count"): problems.append("matrix duplicate (voice,bhav)")
    missing = [v["id"] for v in vs if not all((v["id"], b) in keys for b in BHAVS)]
    if missing: problems.append(f"matrix missing voices: {missing[:5]}")
else:
    problems.append("matrix file missing")

print()
if problems:
    print("VAANI CHECK FAIL"); [print(" -", p) for p in problems]; sys.exit(1)
print("VAANI CHECK OK")
