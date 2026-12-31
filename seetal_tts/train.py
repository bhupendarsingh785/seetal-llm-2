"""train.py — SeetalTTS ka training loop (apna data: data/vaani-dataset).

    python3 -m seetal_tts.train --steps 20 --batch 2 --limit 8     # smoke (CPU)
    python3 -m seetal_tts.train --steps 2000 --batch 8            # asli (GPU)
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import random
import time

import numpy as np
import torch
import torch.nn as nn

from .audio import HOP, SR, log_mel, load_wav
from .model import SeetalTTS, count_parameters
from .phonemes import text_to_ids
from .bhav import bhav_id

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "vaani-dataset")


def load_rows(data_dir: str = DATA, limit: int = 0):
    rows = list(csv.DictReader(open(os.path.join(data_dir, "train.csv"), encoding="utf-8")))
    if limit:
        rows = rows[:limit]
    return rows


def make_example(row, data_dir: str = DATA):
    """-> (ids, mel (T,80)) ya None"""
    ids = text_to_ids(row["text"])
    if len(ids) < 2:
        return None
    sr, x = load_wav(os.path.join(data_dir, row["target_audio"]))
    mel = log_mel(x, sr).T  # (T, 80)
    if mel.shape[0] > MAX_FRAMES:      # 31 Dec: lambi clip (Common Voice) -> OOM; kaato
        mel = mel[:MAX_FRAMES]
    bh = bhav_id(row.get("emotion", "neutral"))
    return (torch.tensor(ids, dtype=torch.long), torch.tensor(mel, dtype=torch.float32), bh)


def collate(batch):
    max_n = max(b[0].shape[0] for b in batch)
    max_t = max(b[1].shape[0] for b in batch)
    ids = torch.zeros(len(batch), max_n, dtype=torch.long)
    mel = torch.zeros(len(batch), max_t, 80)
    mask = torch.zeros(len(batch), max_t)
    bhav = torch.zeros(len(batch), dtype=torch.long)
    for i, (ii, mm, bh) in enumerate(batch):
        ids[i, :ii.shape[0]] = ii
        mel[i, :mm.shape[0]] = mm
        mask[i, :mm.shape[0]] = 1.0
        bhav[i] = bh
    return ids, mel, mask, bhav


# 31 Dec upgrade: 273k smoke model se aage — TTS research (Kokoro 82M, Paradee 8M, TinyVoca 30M)
MAX_FRAMES = 400        # ~8 s (log_mel hop) — lambi clip memory tod deti hai

SIZES = {
    "small": (64, 2, 4),     # 273k — purana smoke
    "base": (128, 4, 4),     # ~2M  — pehla asli model
    "large": (192, 4, 6),    # ~5M
}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--batch", type=int, default=2)
    ap.add_argument("--limit", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--out", default=os.path.join(ROOT, "checkpoints", "seetal_tts.pt"))
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--size", default="small", choices=list(SIZES))
    a = ap.parse_args(argv)

    random.seed(a.seed)
    torch.manual_seed(a.seed)
    rows = load_rows(limit=a.limit)
    print("rows:", len(rows))

    dim, layers, heads = SIZES[a.size]
    model = SeetalTTS(dim=dim, layers=layers, heads=heads)
    print("params:", count_parameters(model))
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr)
    loss_fn = nn.L1Loss()

    t0 = time.time()
    model.train()
    for step in range(a.steps):
        batch = []
        for _ in range(a.batch):
            r = random.choice(rows)
            ex = make_example(r)
            if ex is not None:
                batch.append(ex)
        if not batch:
            break
        ids, mel, mask, bhav = collate(batch)
        # target duration per phoneme = frames / n_phonemes (approx)
        n_ph = (ids != 0).sum(1).clamp(min=1)
        dur_t = (mask.sum(1) / n_ph).unsqueeze(1).expand(-1, ids.shape[1]).long().clamp(min=1)
        out, dur_pred = model(ids, dur_target=dur_t, bhav=bhav)
        T = min(out.shape[1], mel.shape[1])
        loss = loss_fn(out[:, :T] * mask[:, :T, None], mel[:, :T] * mask[:, :T, None])
        opt.zero_grad()
        loss.backward()
        opt.step()
        if step % 5 == 0:
            print(f"step {step} loss {loss.item():.4f}")
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    torch.save({"model": model.state_dict(), "steps": a.steps}, a.out)
    rep = {"steps": a.steps, "batch": a.batch, "rows": len(rows), "loss": float(loss.item()),
           "params": count_parameters(model), "size": a.size, "seconds": round(time.time() - t0, 1)}
    print(json.dumps(rep))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
