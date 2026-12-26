#!/usr/bin/env python3
"""night_step.py — raat ka rotation: agla dataset chuno, train karo, report likho.

State: reports/night-state.json (index), Log: reports/night-log.json
Har ghante ek alag dataset (corpus, sab, varnmala, bhavna, behaviour, physics-math).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, "reports", "night-state.json")
LOG = os.path.join(ROOT, "reports", "night-log.json")
OUT = os.path.join(ROOT, "checkpoints-v3-night")

DATASETS = [
    ("corpus-open", "data/corpus-open.txt"),
    ("sab", "data/hindi-sab.txt"),
    ("varnmala", "data/hindi-varnmala.txt"),
    ("bhavna", "data/hindi-bhavna.txt"),
    ("behaviour", "data/hindi-behaviour.txt"),
    ("physics-math", "data/hindi-physics-math.txt"),
    ("wiki-extra", "data-collected/wiki-extra.txt"),
    ("science-notes", "data-collected/science-notes.txt"),
    ("simple-en", "data-collected/simple-en.txt"),
    ("wiki-en", "data-collected/wiki-en.txt"),
    ("arxiv", "data-collected/arxiv.txt"),
    ("reasoning", "data-collected/reasoning.txt"),
    ("ai-engineer", "data-collected/ai-engineer.txt"),
    ("bio-computing", "data-collected/bio-computing.txt"),
    ("skill-lead-intelligence", "data-collected/skill-lead-intelligence.txt"),
    ("skill-marketing-campaign", "data-collected/skill-marketing-campaign.txt"),
    ("skill-brand-voice", "data-collected/skill-brand-voice.txt"),
    ("skill-seo", "data-collected/skill-seo.txt"),
    ("skill-investor-materials", "data-collected/skill-investor-materials.txt"),
    ("github-skills", "data-collected/github-skills.txt"),
    ("skill-harness-engineering", "data-collected/skill-harness-engineering.txt"),
    ("skill-rattle-blood", "data-collected/skill-rattle-blood.txt"),
]
STEPS = int(os.environ.get("NIGHT_STEPS", "6000"))


def make_split(name: str, path: str):
    """corpus ke liye fixed val; baaki ke liye 95/5 split — val lines train me NAHI jaati."""
    if name == "corpus-open":
        return path, os.path.join(ROOT, "data", "corpus-open-val.txt")
    lines = open(path, encoding="utf-8").read().splitlines()
    cut = int(len(lines) * 0.95)
    tr = os.path.join(ROOT, "data", f"night-train-{name}.txt")
    vp = os.path.join(ROOT, "data", f"night-val-{name}.txt")
    open(tr, "w", encoding="utf-8").write("\n".join(lines[:cut]) + "\n")
    open(vp, "w", encoding="utf-8").write("\n".join(lines[cut:]) + "\n")
    return tr, vp


def main() -> int:
    state = {"index": 0}
    if os.path.exists(STATE):
        state = json.load(open(STATE, encoding="utf-8"))
    n = len(DATASETS)
    start = int(state.get("index", 0)) % n
    name, path = None, None
    for k in range(n):
        nm, pth = DATASETS[(start + k) % n]
        full = os.path.join(ROOT, pth)
        if os.path.exists(full) and os.path.getsize(full) > 5000:
            name, path = nm, pth
            break
    if name is None:
        print("koi dataset file nahi mili")
        return 1
    print(f"night round: dataset={name} path={path} steps={STEPS}")

    tr_path, va_path = make_split(name, os.path.join(ROOT, path))
    cmd = [sys.executable, os.path.join(ROOT, "scripts", "train_v3.py"),
           "--data", tr_path,
           "--val", va_path,
           "--steps", str(STEPS), "--block", "128", "--batch", "16",
           "--d-model", "128", "--layers", "4", "--heads", "4",
           "--kv-heads", "2", "--hidden", "256",
           "--qk-norm", "--moe", "--sliding", "16", "--mtp", "1",
           "--out", OUT]
    t0 = time.time()
    r = subprocess.run(cmd, cwd=ROOT)
    secs = round(time.time() - t0, 1)

    entry = {"when": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "dataset": name, "steps": STEPS, "exit": r.returncode,
             "seconds": secs}
    rep = os.path.join(OUT, "train_report.json")
    if r.returncode == 0 and os.path.exists(rep):
        d = json.load(open(rep, encoding="utf-8"))
        f = d.get("final", {})
        entry.update({"val_ce": f.get("val_ce"), "val_ppl": f.get("val_ppl"),
                      "train_loss": f.get("train_loss"),
                      "params": d.get("model_params")})

    log = []
    if os.path.exists(LOG):
        log = json.load(open(LOG, encoding="utf-8"))
    log.append(entry)
    json.dump(log, open(LOG, "w", encoding="utf-8"), indent=1)

    if r.returncode == 0:
        state["index"] = (int(state.get("index", 0)) + 1) % len(DATASETS)
        json.dump(state, open(STATE, "w", encoding="utf-8"), indent=1)

    print("night entry:", json.dumps(entry))
    return r.returncode


if __name__ == "__main__":
    raise SystemExit(main())
