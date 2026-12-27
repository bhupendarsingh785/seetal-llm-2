#!/usr/bin/env python3
"""av_collect.py — audio-video data collection (manifest + checksum + stats).

    python3 scripts/av_collect.py init          # pehla batch banao
    python3 scripts/av_collect.py stats
    python3 scripts/av_collect.py add --kind video --path ... --source ... --licence ...
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AV = os.path.join(ROOT, "data", "audio-video")
MANIFEST = os.path.join(AV, "manifest.jsonl")

T2V_PROMPTS = [
    ("nature", "barish ki raat, chat par boondein girti hain, dheema camera pan"),
    ("nature", "subah ki dhoop ped ki patton me se chhan kar aati hai"),
    ("nature", "nadi ke kinare pakshi udte hain, slow motion"),
    ("nature", "pahad par badal chha rahe hain, wide shot"),
    ("nature", "khet me gehu ki baaliyan hawa me lehlti hain"),
    ("city", "bazaar ki bheed, cycle wala guzarta hai"),
    ("city", "metro station par train aati hai, log chadhte hain"),
    ("city", "shaam ko chai ki dukaan par bhid"),
    ("city", "raat me sadak par roshni, taxi guzarti hai"),
    ("city", "school ke bahar bacche khelte hain"),
    ("indoor", "kamre me mummy roti banati hain, bhaap uthti hai"),
    ("indoor", "mez par kitaab khuli hai, pankha ghoom raha hai"),
    ("indoor", "bacche zameen par khelte hain, khilone bikhre hain"),
    ("indoor", "kitchen me chai ubal rahi hai, kettle se bhaap"),
    ("indoor", "diya jalta hai, andhera kamre me roshni"),
    ("action", "ek ladka daudta hai, piche se camera follow karta hai"),
    ("action", "gaadi mudti hai, tyre dhool udata hai"),
    ("action", "pani me pathar girta hai, chheentein uthti hain"),
    ("action", "kutta bhaunk kar daudta hai, camera tez"),
    ("action", "cricket bat se ball door jaati hai, slow motion"),
    ("face", "ek aurat muskura kar baat karti hai, close-up"),
    ("face", "buddha dadi ke chehre par jhurriyan, dheema zoom"),
    ("face", "baccha hairan hokar dekhta hai, aankhein badi"),
    ("face", "ladka udaas hokar neeche dekhta hai"),
    ("face", "aadmi hansi rok nahi paata"),
    ("animal", "gai ghaas kha rahi hai, dheema"),
    ("animal", "kutta dum hilata hai, ghar ke bahar"),
    ("animal", "billi chhat par chalti hai, raat"),
    ("animal", "koyal ped par boli, leaves"),
    ("animal", "bakri bachche ke saath khelti hai"),
    ("object", "chai ka cup mez par, bhaap uthti hai"),
    ("object", "pankha ghoomta hai, chhaya ghoomti hai"),
    ("object", "mobile ki screen jalti hai, notification"),
    ("object", "taala khulta hai, chaabi ghoomti hai"),
    ("object", "diya jalta hai, aag kaanpti hai"),
    ("weather", "baarish tez, chhata le kar log chalte hain"),
    ("weather", "dhundh me ped chhupe hain"),
    ("weather", "garmi me zameen se bhaap, mirage"),
    ("weather", "toofan me ped jhukte hain"),
    ("weather", "barf gir rahi hai, dheere-dheere"),
    ("festival", "rangoli ban rahi hai, rang ke daane"),
    ("festival", "patang aasman me, dor kheenchi jaati hai"),
    ("festival", "diwali ke diye, roshni"),
    ("festival", "holi me rang, hansi"),
    ("festival", "shaadi ka mandap, phool"),
    ("movement", "chalte hue paer ka close-up"),
    ("movement", "haath se chai ka cup uthata hai"),
    ("movement", "darwaza khulta hai, roshni andar aati hai"),
    ("movement", "seedhi chadhna, camera piche se"),
    ("movement", "ghadi ki suiyan ghoomti hain"),
]

SFX = [
    ("rain", "tez barish ki awaaz"), ("rain", "chhat par boondein"),
    ("wind", "hawa ki sarsarahat"), ("wind", "toofan"),
    ("footsteps", "kachche raste par kadam"), ("footsteps", "kamre me kadam"),
    ("crowd", "bazaar ki bheed"), ("crowd", "shaadi ka hall"),
    ("water", "nadi ka bahav"), ("water", "nal ka pani"),
    ("animal", "kutte ki bhaunk"), ("animal", "chidiya ka chehchahana"),
    ("door", "darwaza khulna"), ("door", "dastak"),
    ("bell", "mandir ki ghanti"), ("bell", "school ki ghanti"),
    ("vehicle", "cycle ki ghanti"), ("vehicle", "train ka horn"),
    ("kitchen", "tali hui sabzi"), ("kitchen", "chai ubalna"),
    ("bhav", "hansi"), ("bhav", "rona"), ("bhav", "aah"),
]

EVAL = [
    {"name": "frozen-frame", "kya": "ek shot me frame badalta hai ya nahi"},
    {"name": "duplicate-shot", "kya": "do shot same nahi hone chahiye"},
    {"name": "av-sync", "kya": "video duration vs audio duration"},
    {"name": "background-continuity", "kya": "ek hi jagah frame-to-frame same"},
    {"name": "lip-sync", "kya": "bolne par munh ka khulna"},
    {"name": "camera-angle-change", "kya": "scene me angle badalta hai"},
    {"name": "lighting-consistency", "kya": "roshni same rehti hai"},
    {"name": "motion-smoothness", "kya": "motion smooth hai ya jump"},
]


def _w(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")


def cmd_init():
    os.makedirs(AV, exist_ok=True)
    _w(os.path.join(AV, "prompts-t2v.jsonl"),
       [{"id": f"t2v-{i:03d}", "category": c, "prompt": p, "source": "self", "date": str(date.today())}
        for i, (c, p) in enumerate(T2V_PROMPTS, 1)])
    _w(os.path.join(AV, "sfx-categories.jsonl"),
       [{"id": f"sfx-{i:03d}", "category": c, "desc": d, "source": "self", "date": str(date.today())}
        for i, (c, d) in enumerate(SFX, 1)])
    _w(os.path.join(AV, "eval-set.jsonl"),
       [{"id": f"ev-{i:03d}", **e, "source": "self", "date": str(date.today())}
        for i, e in enumerate(EVAL, 1)])
    print("init: prompts-t2v", len(T2V_PROMPTS), "| sfx", len(SFX), "| eval", len(EVAL))


def cmd_stats():
    for f in ("prompts-t2v.jsonl", "sfx-categories.jsonl", "eval-set.jsonl", "manifest.jsonl"):
        p = os.path.join(AV, f)
        n = sum(1 for l in open(p, encoding="utf-8") if l.strip()) if os.path.exists(p) else 0
        print(f"{f:24} {n}")


def cmd_add(a):
    h = None
    if a.path and os.path.exists(a.path):
        h = hashlib.sha256(open(a.path, "rb").read()).hexdigest()[:16]
    row = {"kind": a.kind, "path": a.path, "source": a.source, "licence": a.licence,
           "sha256_16": h, "date": str(date.today()), "note": a.note}
    with open(MANIFEST, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(row, ensure_ascii=False))


def _duration(path):
    import re, subprocess
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        r = subprocess.run([exe, "-i", path], capture_output=True, text=True, timeout=60)
        m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", r.stderr)
        if m:
            return round(int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)), 1)
    except Exception:
        pass
    return None


def cmd_scan(a):
    import glob
    files = sorted(glob.glob(os.path.join(a.dir, "*.mp4")) + glob.glob(os.path.join(a.dir, "*.mp3")))
    rows = []
    for f in files:
        kind = "video" if f.endswith(".mp4") else "audio"
        h = hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]
        rows.append({"kind": kind, "path": f, "name": os.path.basename(f)[:60],
                     "source": a.source, "licence": a.licence,
                     "sha256_16": h, "duration_s": _duration(f), "date": str(date.today())})
    os.makedirs(AV, exist_ok=True)
    with open(MANIFEST, "a", encoding="utf-8") as fp:
        for r in rows:
            fp.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("added", len(rows), "| video", sum(1 for r in rows if r["kind"] == "video"),
          "| audio", sum(1 for r in rows if r["kind"] == "audio"))
    print("total dur (s):", round(sum(r["duration_s"] or 0 for r in rows), 1))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["init", "stats", "add", "scan", "coverage"])
    ap.add_argument("--dir"); ap.add_argument("--licence2", default="")
    ap.add_argument("--kind"); ap.add_argument("--path"); ap.add_argument("--source")
    ap.add_argument("--licence"); ap.add_argument("--note", default="")
    a = ap.parse_args()
    if a.cmd == "coverage":
        cmd_coverage()
        return 0
    if a.cmd == "scan":
        cmd_scan(a)
        return 0
    if a.cmd == "init":
        cmd_init()
    elif a.cmd == "stats":
        cmd_stats()
    else:
        cmd_add(a)
    return 0




def cmd_coverage():
    """taxonomy ke against manifest ki coverage (kitna data kahan hai)."""
    tx = [json.loads(l) for l in open(os.path.join(AV, "behaviour-taxonomy.jsonl"), encoding="utf-8") if l.strip()]
    man = [json.loads(l) for l in open(MANIFEST, encoding="utf-8") if l.strip()] if os.path.exists(MANIFEST) else []
    text = " ".join((r.get("name", "") + " " + r.get("note", "") + " " + r.get("speaker_id", "") + " " + r.get("gender", "") + " " + r.get("age", "") + " " + r.get("age_group", "") + " " + r.get("region", "") + " " + r.get("emotional_tones", "") + " " + r.get("text", "")).lower() for r in man)
    def hit(r):
        return any(k in text for k in r.get("keys", [r["value"].lower()]))
    have = sum(1 for r in tx if hit(r))
    print(f"taxonomy {len(tx)} items | manifest {len(man)} clips | matched {have}")
    gaps = [r["value"] for r in tx if not hit(r)]
    print("gaps:", len(gaps), "->", ", ".join(gaps[:15]))


if __name__ == "__main__":
    raise SystemExit(main())
