#!/usr/bin/env python3
"""vaani_ckpt.py — VAANI fine-tuned checkpoint ko dhoondho, lao, lagao (permanent).

Order: local (checkpoints/vaani-ckpt.pth, data/, /scratch/work/) -> GitHub release asset
       -> Kaggle output (agar KAGGLE_API_TOKEN ho). Na mile to None (Kokoro base).

    python3 scripts/vaani_ckpt.py status
    python3 scripts/vaani_ckpt.py fetch
"""
from __future__ import annotations
import os, subprocess, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL = [os.path.join(ROOT, "checkpoints", "vaani-ckpt.pth"),
         os.path.join(ROOT, "data", "vaani-ckpt.pth"),
         "/scratch/work/vaani-ckpt.pth"]
REPO = "bhupendarsingh785/seetal-llm-2"


def find_local() -> str | None:
    for p in LOCAL:
        if os.path.exists(p) and os.path.getsize(p) > 100_000:
            return p
    return None


def release_has_asset(tag: str) -> bool:
    try:
        r = subprocess.run(["gh", "release", "view", tag, "-R", REPO, "--json", "assets"],
                           capture_output=True, text=True, timeout=60)
        return "vaani-ckpt.pth" in (r.stdout or "")
    except Exception:
        return False


def latest_tag() -> str | None:
    try:
        r = subprocess.run(["gh", "release", "list", "-R", REPO, "--limit", "20"],
                           capture_output=True, text=True, timeout=60)
        for line in r.stdout.splitlines():
            if "vaani-ckpt-" in line:
                for f in line.split("\t"):
                    f = f.strip()
                    if f.startswith("vaani-ckpt-"):
                        return f
    except Exception:
        pass
    return None


def fetch(dest: str = "/scratch/work/vaani-ckpt.pth") -> str | None:
    tag = latest_tag()
    if tag and release_has_asset(tag):
        r = subprocess.run(["gh", "release", "download", tag, "-R", REPO,
                            "-p", "vaani-ckpt.pth", "-O", dest],
                           capture_output=True, text=True, timeout=300)
        if os.path.exists(dest) and os.path.getsize(dest) > 100_000:
            return dest
    # Kaggle fallback
    if os.environ.get("KAGGLE_API_TOKEN") or os.path.exists(os.path.expanduser("~/.kaggle/access_token")):
        try:
            subprocess.run(["kaggle", "kernels", "output", "shivanisharma097/seetal-vaani-train",
                            "-p", "/scratch/work/vaani-out"], timeout=300, capture_output=True)
            for f in glob.glob("/scratch/work/vaani-out/**/*.pth", recursive=True):
                if os.path.getsize(f) > 100_000:
                    os.replace(f, dest); return dest
        except Exception:
            pass
    return None


def apply(pipe):
    """Kokoro pipeline ke model par VAANI fine-tuned weights chadhao."""
    p = find_local() or fetch()
    if not p:
        return False
    try:
        import torch
        sd = torch.load(p, map_location="cpu")
        if isinstance(sd, dict) and "model" in sd: sd = sd["model"]
        m = getattr(pipe, "model", None)
        if m is None: return False
        m.load_state_dict(sd, strict=False)
        m.eval()
        return True
    except Exception as e:
        print("vaani ckpt load fail:", str(e)[:100])
        return False


def status() -> dict:
    tag = latest_tag()
    return {"local": find_local(), "latest_tag": tag,
            "release_has_asset": release_has_asset(tag) if tag else False,
            "kaggle_token": bool(os.environ.get("KAGGLE_API_TOKEN"))}


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "fetch":
        print(fetch() or "checkpoint nahi mila")
    else:
        print(status())
