#!/usr/bin/env python3
"""video_dataset.py — video manifest se grounded caption + Q&A pairs banao.

    python3 scripts/video_dataset.py --limit 3
Output: data/video-sft.jsonl  (prompt/response pairs, vision.py se grounded)
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def pairs_for_video(path: str) -> list[dict]:
    import vision
    res = vision.analyze_video(path, fps=2.0)
    g = res.get("scene_graph", {"nodes": [], "edges": []})
    desc = vision.describe_scene(g)
    out = [
        {"prompt": "इस वीडियो में क्या दिख रहा है?", "response": desc},
        {"prompt": "कितने चलते-फिरते objects दिखे?", "response": vision.ask(res, "kitne")},
        {"prompt": "किस दिशा में चल रहे हैं?", "response": vision.ask(res, "direction")},
        {"prompt": "brightness कितना बदला?", "response": vision.ask(res, "change")},
    ]
    cont = vision.continuity(path, fps=2.0)
    out.append({"prompt": "कितने scene cuts हैं?",
                "response": f"{len(cont.get('scene_cuts', []))} scene cuts; diff mean {cont.get('diff_mean')}"})
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=3)
    ap.add_argument("--out", default=os.path.join(ROOT, "data", "video-sft.jsonl"))
    a = ap.parse_args(argv)
    mf = os.path.join(ROOT, "data", "audio-video", "manifest.jsonl")
    vids = [json.loads(l) for l in open(mf, encoding="utf-8") if l.strip()]
    vids = [v for v in vids if v.get("kind") == "video" and os.path.exists(v.get("path", ""))]
    vids = vids[: a.limit]
    rows = []
    for v in vids:
        try:
            ps = pairs_for_video(v["path"])
            for r in ps:                     # 1 Jan: har pair me video ka naam (v2 bundle ke liye)
                r["video"] = os.path.basename(v.get("path", ""))
                r["licence"] = v.get("licence", "see manifest")
            rows += ps
        except Exception as e:
            print("skip", v.get("name"), str(e)[:80])
    with open(a.out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("videos:", len(vids), "pairs:", len(rows), "->", a.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
