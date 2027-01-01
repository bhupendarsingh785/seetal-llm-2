#!/usr/bin/env python3
"""video_bundle.py — video training ka EK poora bundle (1 Jan 2027).

    python3 scripts/video_bundle.py

Input : data/video-sft.jsonl (Q&A pairs) · data/video-captions.jsonl · data/audio-video/manifest.jsonl
Output: data/video-train-bundle.jsonl  — har line: {"kind":"qa"|"caption","prompt","response","video","licence"}
        data/video-bundle-meta.json    — counts, licences, videos
"""
from __future__ import annotations

import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data")


def main() -> int:
    sft = [json.loads(l) for l in open(os.path.join(D, "video-sft.jsonl"), encoding="utf-8") if l.strip()]
    caps = [json.loads(l) for l in open(os.path.join(D, "video-captions.jsonl"), encoding="utf-8") if l.strip()] \
        if os.path.exists(os.path.join(D, "video-captions.jsonl")) else []
    man = [json.loads(l) for l in open(os.path.join(D, "audio-video", "manifest.jsonl"), encoding="utf-8") if l.strip()]
    vids = [r for r in man if r.get("kind") == "video"]
    lic = Counter(r.get("licence", "?") for r in vids)
    out = []
    for r in sft:
        out.append({"kind": "qa", "prompt": r.get("prompt"), "response": r.get("response"),
                    "video": r.get("video"), "licence": "see manifest"})
    for c in caps:
        if c.get("caption"):
            out.append({"kind": "caption", "prompt": "इस वीडियो का वर्णन करो।",
                        "response": c["caption"], "video": c.get("video"),
                        "licence": c.get("licence", "see manifest")})
    # 1 Jan (research): 10-14% text mix zaroori (catastrophic forgetting se bachne ke liye)
    text_rows = []
    tp = os.path.join(D, "hindi-sft.jsonl")
    if os.path.exists(tp):
        tl = [json.loads(l) for l in open(tp, encoding="utf-8") if l.strip()]
        want = max(1, int(len(out) * 0.12))
        step = max(1, len(tl) // want)
        for i, t in enumerate(tl[:want * step:step][:want]):
            text_rows.append({"kind": "text", "prompt": t.get("prompt") or t.get("input") or "",
                              "response": t.get("response") or t.get("output") or "", "video": None,
                              "licence": "seetal text sft"})
    out = out + text_rows
    p = os.path.join(D, "video-train-bundle.jsonl")
    # eval split 10% (held-out, training me nahi)
    ev = out[::10]
    tr = [r for i, r in enumerate(out) if i % 10 != 0]
    with open(os.path.join(D, "video-train-bundle-eval.jsonl"), "w", encoding="utf-8") as f:
        for r in ev:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    with open(p, "w", encoding="utf-8") as f:
        for r in tr:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    meta = {"qa_pairs": len(sft), "captions": len(caps), "text_mix": len(text_rows),
            "train_rows": len(tr), "eval_rows": len(ev), "total_rows": len(out),
            "videos": len(vids), "licences": dict(lic.most_common(8))}
    json.dump(meta, open(os.path.join(D, "video-bundle-meta.json"), "w"), indent=1)
    print(json.dumps(meta, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
