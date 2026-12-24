"""train.py — PyTorch training loop + validation."""
from __future__ import annotations

import math
import time

import torch
import torch.nn.functional as F


def get_batch(data, block, batch_size, gen):
    """Random windows: (B, block) input, (B, block) target."""
    if len(data) <= block + 1:
        raise ValueError("data me block+1 se zyada tokens chahiye")
    ix = torch.randint(0, len(data) - block - 1, (batch_size,), generator=gen)
    x = torch.stack([data[i:i + block] for i in ix])
    y = torch.stack([data[i + 1:i + block + 1] for i in ix])
    return x, y


def lr_at(step, total, base_lr, warmup, schedule="cosine"):
    """Cosine ya WSD (warmup-stable-decay).

    WSD (Wen et al. 2024; IMU-1 arXiv:2602.02522): warmup -> stable ->
    last 20% me linear decay. Paper: 20% decay cosine ke barabar aata hai,
    aur stable checkpoint aage continue karne ke kaam aata hai.
    """
    if step < warmup:
        return base_lr * (step + 1) / max(1, warmup)
    if schedule == "wsd":
        decay_frac = 0.2
        decay_start = int(total * (1 - decay_frac))
        if step < decay_start:
            return base_lr * 0.55
        prog = (step - decay_start) / max(1, total - decay_start)
        return base_lr * 0.55 * (1 - 0.9 * prog)
    prog = (step - warmup) / max(1, total - warmup)
    return base_lr * 0.5 * (1 + math.cos(math.pi * prog))


def ema_state(states):
    """Kai checkpoints ka average (weight averaging — anytime schedule)."""
    out = {}
    for k in states[0]:
        t = states[0][k]
        if t.is_floating_point():
            out[k] = sum(s[k] for s in states) / len(states)
        else:
            out[k] = t
    return out


@torch.no_grad()
def val_loss(model, ids, block, batch_size, n_batches=20, seed=123):
    """Val cross-entropy + perplexity. Model eval mode me."""
    was = model.training
    model.eval()
    g = torch.Generator().manual_seed(seed)
    tot = 0.0
    for _ in range(n_batches):
        x, y = get_batch(ids, block, batch_size, g)
        _, loss = model(x, y)
        tot += float(loss)
    if was:
        model.train()
    m = tot / n_batches
    return m, math.exp(min(m, 20))


def train(model, ids, steps=2000, block=64, batch_size=8, lr=3e-3,
          warmup=None, weight_decay=0.01, grad_clip=1.0, seed=7,
          log_every=100, val_ids=None, schedule="cosine", ema_last=0):
    """AdamW + warmup/cosine + grad clip. History return karta hai."""
    warmup = warmup if warmup is not None else max(10, steps // 20)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    g = torch.Generator().manual_seed(seed)
    hist = {"step": [], "loss": [], "val_loss": []}
    t0 = time.time()

    ema_states = []
    model.train()
    for s in range(steps):
        x, y = get_batch(ids, block, batch_size, g)
        for pg in opt.param_groups:
            pg["lr"] = lr_at(s, steps, lr, warmup, schedule)
        opt.zero_grad(set_to_none=True)
        _, loss = model(x, y)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)
        opt.step()

        if ema_last and s >= steps - ema_last:
            ema_states.append({k: v.detach().clone() for k, v in model.state_dict().items()})

        if s % log_every == 0 or s == steps - 1:
            hist["step"].append(s)
            # detach — warna PyTorch warning: requires_grad tensor -> scalar
            _lv = float(loss.detach())
            hist["loss"].append(_lv)
            msg = f"  step {s:5d}  loss {_lv:.4f}  lr {opt.param_groups[0]['lr']:.2e}"
            if val_ids is not None and (s % max(1, log_every * 5) == 0 or s == steps - 1):
                vl, vp = val_loss(model, val_ids, block, batch_size)
                hist["val_loss"].append(vl)
                msg += f"  val {vl:.4f} (ppl {vp:.1f})"
            print(msg, flush=True)

    hist["seconds"] = round(time.time() - t0, 1)
    hist["final"] = float(loss.detach())
    if ema_states:
        model.load_state_dict(ema_state(ema_states))
        hist["ema_used"] = len(ema_states)
    return hist


__all__ = ["get_batch", "lr_at", "val_loss", "train"]
