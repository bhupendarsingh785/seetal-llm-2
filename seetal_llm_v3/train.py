"""
SEETAL-LLM v3 — Modern, uncapped training engine.

Features:
- WSD (Warmup-Stable-Decay) scheduler by default (best measured in v2 ablation)
- Decoupled AdamW weight decay (no decay on norms, biases, embeddings)
- Automatic mixed precision (bf16 / fp16 / fp32) with GradScaler for fp16
- Gradient accumulation + gradient clipping
- Bits-Per-Byte (BPB) metric so tokenizer/vocab upgrades compare fairly
- Full checkpoint save & resume (model + optimizer + step + config)
- Optional torch.compile acceleration
"""

from __future__ import annotations

import json
import math
import os
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Optional, Tuple

import torch
import torch.nn as nn

from .model import SeetalConfig, SeetalLLM


@dataclass
class TrainConfig:
    max_steps: int = 3000
    batch_size: int = 16
    grad_accum_steps: int = 1
    seq_len: int = 128

    # Optimizer
    lr: float = 3e-4
    min_lr: float = 3e-5
    weight_decay: float = 0.1
    beta1: float = 0.9
    beta2: float = 0.95
    eps: float = 1e-8
    grad_clip: float = 1.0

    # Schedule: "wsd" (ablation winner) | "cosine"
    schedule: str = "wsd"
    warmup_ratio: float = 0.05
    decay_ratio: float = 0.15  # used only for WSD

    # Precision & speed
    precision: str = "auto"  # "auto" | "bf16" | "fp16" | "fp32"
    compile_model: bool = False
    device: str = "auto"

    # Validation: kitne batches ka average (v2 jaisa 20 — warna 1 random
    # batch se val noisy hota tha; 24 Dec 2026 fix)
    val_batches: int = 20

    # Logging & checkpoints
    eval_every: int = 200
    save_every: int = 1000
    out_dir: str = "checkpoints-v3"
    seed: int = 42

    # For fair cross-tokenizer comparison: average raw UTF-8 bytes per token
    avg_bytes_per_token: Optional[float] = None


def resolve_device(requested: str) -> torch.device:
    if requested != "auto":
        return torch.device(requested)
    if torch.cuda.is_available():
        return torch.device("cuda")
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def resolve_amp_dtype(requested: str, device: torch.device) -> Tuple[Optional[torch.dtype], bool]:
    """Returns (autocast_dtype, use_grad_scaler)."""
    if device.type != "cuda":
        if requested == "bf16":
            return torch.bfloat16, False
        return None, False

    if requested == "fp32":
        return None, False
    if requested == "bf16":
        return torch.bfloat16, False
    if requested == "fp16":
        return torch.float16, True
    # auto
    if torch.cuda.is_bf16_supported():
        return torch.bfloat16, False
    return torch.float16, True


def compute_lr(step: int, cfg: TrainConfig) -> float:
    """Computes learning rate using WSD (Warmup-Stable-Decay) or Cosine schedule."""
    total = max(1, cfg.max_steps)
    warmup = max(1, int(total * cfg.warmup_ratio))
    if step < warmup:
        return cfg.lr * (step + 1) / warmup

    if cfg.schedule == "wsd":
        decay_steps = max(1, int(total * cfg.decay_ratio))
        decay_start = total - decay_steps
        if step < decay_start:
            return cfg.lr
        progress = min(1.0, (step - decay_start) / max(1, decay_steps))
        return cfg.min_lr + 0.5 * (cfg.lr - cfg.min_lr) * (1.0 + math.cos(math.pi * progress))

    # cosine
    progress = min(1.0, (step - warmup) / max(1, total - warmup))
    return cfg.min_lr + 0.5 * (cfg.lr - cfg.min_lr) * (1.0 + math.cos(math.pi * progress))


def compute_bpb(ce_loss_nats: float, avg_bytes_per_token: Optional[float]) -> Optional[float]:
    """Bits-per-byte (BPB) allows apples-to-apples comparisons across vocab sizes."""
    if avg_bytes_per_token is None or avg_bytes_per_token <= 0:
        return None
    return (ce_loss_nats / math.log(2.0)) / avg_bytes_per_token


def build_adamw(model: nn.Module, cfg: TrainConfig) -> torch.optim.AdamW:
    decay_params = []
    nodecay_params = []
    for name, p in model.named_parameters():
        if not p.requires_grad:
            continue
        if p.ndim < 2 or "norm" in name.lower() or "emb" in name.lower():
            nodecay_params.append(p)
        else:
            decay_params.append(p)

    groups = [
        {"params": decay_params, "weight_decay": cfg.weight_decay},
        {"params": nodecay_params, "weight_decay": 0.0},
    ]
    use_fused = torch.cuda.is_available()
    try:
        return torch.optim.AdamW(
            groups,
            lr=cfg.lr,
            betas=(cfg.beta1, cfg.beta2),
            eps=cfg.eps,
            fused=use_fused,
        )
    except TypeError:
        return torch.optim.AdamW(
            groups,
            lr=cfg.lr,
            betas=(cfg.beta1, cfg.beta2),
            eps=cfg.eps,
        )


def save_checkpoint(
    path: Path,
    model: SeetalLLM,
    optimizer: torch.optim.Optimizer,
    step: int,
    train_cfg: TrainConfig,
    metrics: Optional[Dict[str, Any]] = None,
    scaler: Optional[Any] = None,
) -> None:
    """Atomic checkpoint: tmp file -> os.replace (adhoora file kabhi nahi).

    26 Dec 2026: RNG state + scaler state bhi save (blueprint weakness fix —
    resume ke baad wahi random stream, reproducible).
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "step": step,
        "model_config": model.cfg.to_dict(),
        "train_config": asdict(train_cfg),
        "model_state": model.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "metrics": metrics or {},
        "rng_state": torch.get_rng_state(),
    }
    if scaler is not None:
        payload["scaler_state"] = scaler.state_dict()
    tmp = path.with_name(path.name + ".tmp")
    torch.save(payload, tmp)
    os.replace(tmp, path)          # atomic


def load_checkpoint(
    path: Path,
    device: torch.device,
) -> Tuple[SeetalLLM, Dict[str, Any]]:
    ckpt = torch.load(path, map_location=device, weights_only=False)
    model_cfg = SeetalConfig(**ckpt["model_config"])
    model = SeetalLLM(model_cfg).to(device)
    model.load_state_dict(ckpt["model_state"])
    return model, ckpt


def train_loop(
    model: SeetalLLM,
    train_cfg: TrainConfig,
    get_batch: Callable[[str], Tuple[torch.Tensor, torch.Tensor]],
    resume_from: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Generic, scalable training loop.
    `get_batch(split)` should return `(x, y)` int64 tensors of shape (batch_size, seq_len).
    """
    torch.manual_seed(train_cfg.seed)
    device = resolve_device(train_cfg.device)
    model = model.to(device)
    amp_dtype, use_scaler = resolve_amp_dtype(train_cfg.precision, device)

    if train_cfg.compile_model and hasattr(torch, "compile"):
        model = torch.compile(model)  # type: ignore[assignment]
    # 24 Dec 2026: compiled model ke state_dict me "_orig_mod." prefix aata hai
    # aur count_parameters() wrapper par nahi chalta -> save/summary ke liye
    # asli model nikalo.
    raw_model = getattr(model, "_orig_mod", model)

    optimizer = build_adamw(model, train_cfg)
    scaler = torch.cuda.amp.GradScaler(enabled=use_scaler)

    start_step = 0
    if resume_from is not None and resume_from.exists():
        ckpt = torch.load(resume_from, map_location=device, weights_only=False)
        model.load_state_dict(ckpt["model_state"])
        optimizer.load_state_dict(ckpt["optimizer_state"])
        start_step = int(ckpt.get("step", 0))
        if "rng_state" in ckpt:
            torch.set_rng_state(ckpt["rng_state"])
        if "scaler_state" in ckpt and use_scaler:
            scaler.load_state_dict(ckpt["scaler_state"])

    out_dir = Path(train_cfg.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    history = []
    nan_streak = 0
    t0 = time.time()

    for step in range(start_step, train_cfg.max_steps):
        model.train()
        lr = compute_lr(step, train_cfg)
        for group in optimizer.param_groups:
            group["lr"] = lr

        optimizer.zero_grad(set_to_none=True)
        accum_loss = 0.0

        for _ in range(train_cfg.grad_accum_steps):
            x, y = get_batch("train")
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)

            if amp_dtype is not None:
                with torch.autocast(device_type=device.type, dtype=amp_dtype):
                    out = model(x, targets=y)
                    loss = out["loss"] / train_cfg.grad_accum_steps
            else:
                out = model(x, targets=y)
                loss = out["loss"] / train_cfg.grad_accum_steps

            accum_loss += float(loss.detach().item())
            if use_scaler:
                scaler.scale(loss).backward()
            else:
                loss.backward()

        if use_scaler:
            scaler.unscale_(optimizer)
        grad_norm = float(torch.nn.utils.clip_grad_norm_(model.parameters(), train_cfg.grad_clip).item())
        # NaN guard: loss ya grad_norm non-finite -> step skip (weights safe); 10 lagataar -> ruk jao
        if (not math.isfinite(accum_loss)) or (not math.isfinite(grad_norm)):
            nan_streak += 1
            optimizer.zero_grad(set_to_none=True)
            print(f"[nan-guard] step {step + 1}: non-finite (loss={accum_loss}, grad={grad_norm}) — skip ({nan_streak})")
            if nan_streak >= 10:
                raise RuntimeError(f"NaN streak {nan_streak} at step {step + 1} — training rok di")
            continue
        nan_streak = 0
        if use_scaler:
            scaler.step(optimizer)
            scaler.update()
        else:
            optimizer.step()

        is_eval = ((step + 1) % train_cfg.eval_every == 0) or (step + 1 == train_cfg.max_steps)
        if is_eval:
            model.eval()
            n_val = max(1, int(train_cfg.val_batches))
            tot_ce = 0.0
            with torch.no_grad():
                for _ in range(n_val):
                    vx, vy = get_batch("val")
                    vx = vx.to(device, non_blocking=True)
                    vy = vy.to(device, non_blocking=True)
                    if amp_dtype is not None:
                        with torch.autocast(device_type=device.type, dtype=amp_dtype):
                            vout = model(vx, targets=vy)
                    else:
                        vout = model(vx, targets=vy)
                    tot_ce += float(vout["ce_loss"].item())
            val_ce = tot_ce / n_val
            val_ppl = math.exp(min(20.0, val_ce))
            val_bpb = compute_bpb(val_ce, train_cfg.avg_bytes_per_token)

            record = {
                "step": step + 1,
                "lr": lr,
                "train_loss": accum_loss,
                "val_ce": val_ce,
                "val_ppl": val_ppl,
                "val_bpb": val_bpb,
                "grad_norm": grad_norm,
                "elapsed_s": round(time.time() - t0, 2),
            }
            history.append(record)

        if ((step + 1) % train_cfg.save_every == 0) or (step + 1 == train_cfg.max_steps):
            save_checkpoint(
                out_dir / "model.pt",
                raw_model,
                optimizer,
                step + 1,
                train_cfg,
                metrics=history[-1] if history else {},
                scaler=scaler,
            )

    summary = {
        "model_params": raw_model.count_parameters(),
        "final": history[-1] if history else {},
        "history": history,
    }
    (out_dir / "train_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
