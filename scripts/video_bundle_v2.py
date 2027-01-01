#!/usr/bin/env python3
"""video_bundle_v2.py — video training bundle v2 (1 Jan 2027, deep research).

v2 me kya naya:
  - videography taxonomy (24 types) coverage meta ke saath
  - 12% text mix (catastrophic forgetting) + 10% eval split (train/eval overlap 0)
  - duplicate (prompt,response) hatao
  - har row: kind/prompt/response/video/licence/type
Output: data/video-train-bundle-v2.jsonl + -v2-eval.jsonl + video-bundle-v2-meta.json
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")

TYPES = {
    "timelapse": r"time.?lapse|timelapse|hyperlapse",
    "slowmo": r"slow.?motion|slowmo|240fps|120fps",
    "drone_aerial": r"drone|aerial|bird.?s.?eye|overhead",
    "360_vr": r"360|vr\b|panoram|equirect|immersive",
    "stopmotion": r"stop.?motion|claymation|puppet",
    "animation_2d": r"animation|cartoon|motion.?graphic|whiteboard",
    "cgi_3d": r"\b3d\b|cgi|render|blender|vfx",
    "screencast": r"screen.?record|screencast|tutorial|software|slide|presentation",
    "macro": r"macro|close.?up|micro",
    "underwater": r"underwater|diving|aquatic|scuba",
    "night": r"night|moon|stars|aurora",
    "weather": r"rain|snow|storm|lightning|fog|hail|wind",
    "wildlife": r"bird|dog|cat|cow|elephant|monkey|snake|fish|insect|bee|butterfly|horse|goat|sheep|tiger|lion",
    "people": r"man|woman|child|people|person|family|girl|boy|dancer|farmer",
    "sports": r"cricket|football|kabaddi|athlet|swim|wrestl|boxing|race|sport",
    "festival": r"festival|diwali|garba|dance|wedding|puja|aarti|procession|holi|onam|pongal",
    "industry": r"factory|machine|weld|crane|mining|production|manufactur",
    "science": r"lab|microscop|experiment|chemist|telescope|satellite|rocket",
    "urban": r"traffic|street|city|market|road|bus|train|car",
    "rural": r"farm|field|village|plough|harvest|crop|paddy",
    "food": r"cook|food|tea|roti|kitchen|fry|boil|vegetable",
    "music": r"music|drum|flute|guitar|sing|concert|tabla|sitar",
    "medical": r"hospital|doctor|nurse|surgery|medical|x.?ray|dentist",
    "virtual_production": r"green.?screen|chroma|led.?wall|motion.?capture|film.?set",
}


def _type_of(name: str) -> str:
    n = (name or "").lower()
    for k, pat in TYPES.items():
        if re.search(pat, n):
            return k
    return "other"


def main() -> int:
    src = os.path.join(D, "video-sft-v2.jsonl")
    if not os.path.exists(src):
        src = os.path.join(D, "video-sft.jsonl")
    print("sft source:", src)
    sft = [json.loads(l) for l in open(src, encoding="utf-8") if l.strip()]
    caps = [json.loads(l) for l in open(os.path.join(D, "video-captions.jsonl"), encoding="utf-8") if l.strip()] \
        if os.path.exists(os.path.join(D, "video-captions.jsonl")) else []
    man = [json.loads(l) for l in open(os.path.join(D, "audio-video", "manifest.jsonl"), encoding="utf-8") if l.strip()]
    vids = [r for r in man if r.get("kind") == "video"]
    byname = {os.path.basename(r.get("path", "")): r for r in vids}

    rows = []
    for r in sft:
        v = r.get("video")
        rec = byname.get(os.path.basename(v), {}) if v else {}
        rows.append({"kind": "qa", "prompt": r.get("prompt"), "response": r.get("response"),
                     "video": v, "licence": rec.get("licence", "see manifest"),
                     "type": _type_of(v or rec.get("name", ""))})
    for c in caps:
        if c.get("caption"):
            rows.append({"kind": "caption", "prompt": "इस वीडियो का वर्णन करो।",
                         "response": c["caption"], "video": c.get("video"),
                         "licence": c.get("licence", "see manifest"),
                         "type": _type_of(c.get("video", ""))})

    # dedupe (prompt,response)
    seen = set()
    uniq = []
    for r in rows:
        k = (r["prompt"], r["response"])
        if k in seen:
            continue
        seen.add(k)
        uniq.append(r)
    rows = uniq

    # 12% text mix
    # 1 Jan: video tech gyan bhi text mix me (latest videography tech 2026)
    vtp = os.path.join(D, "hindi-video-tech-2026.txt")
    if os.path.exists(vtp):
        vlines = [l.strip() for l in open(vtp, encoding="utf-8") if l.strip() and not l.startswith("#")]
        rows.extend({"kind": "text", "prompt": "video technology 2026 ke baare me batao",
                     "response": l, "video": None, "licence": "seetal research",
                     "type": "text"} for l in vlines)
    tp = os.path.join(D, "hindi-sft.jsonl")
    if os.path.exists(tp):
        tl = [json.loads(l) for l in open(tp, encoding="utf-8") if l.strip()]
        want = max(1, int(len(rows) * 0.12))
        step = max(1, len(tl) // want)
        for t in tl[:want * step:step][:want]:
            rows.append({"kind": "text", "prompt": t.get("prompt") or t.get("input") or "",
                         "response": t.get("response") or t.get("output") or "",
                         "video": None, "licence": "seetal text sft", "type": "text"})

    ev = rows[::10]
    tr = [r for i, r in enumerate(rows) if i % 10 != 0]
    p1 = os.path.join(D, "video-train-bundle-v2.jsonl")
    p2 = os.path.join(D, "video-train-bundle-v2-eval.jsonl")
    for path, data in ((p1, tr), (p2, ev)):
        with open(path, "w", encoding="utf-8") as f:
            for r in data:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")

    types = Counter(r.get("type") for r in tr)
    meta = {"version": 2, "train_rows": len(tr), "eval_rows": len(ev), "videos": len(vids),
            "kinds": dict(Counter(r["kind"] for r in tr)),
            "text_mix": round(sum(1 for r in tr if r["kind"] == "text") / max(1, len(tr)), 3),
            "types": dict(types.most_common()),
            "missing_types": [k for k in TYPES if types.get(k, 0) == 0],
            "licences": dict(Counter(r.get("licence", "?") for r in vids).most_common(8))}
    json.dump(meta, open(os.path.join(D, "video-bundle-v2-meta.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: meta[k] for k in ("train_rows", "eval_rows", "text_mix", "missing_types")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
