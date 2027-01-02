#!/usr/bin/env python3
"""seetal_train_gpu.py — Kaggle GPU par SEETAL-LLM v3 train karo.

Kaggle notebook me:
    !git clone https://github.com/bhupendarsingh785/seetal-llm-2.git
    %cd seetal-llm-2
    !python kaggle/seetal_train_gpu.py --steps 20000 --size mid

Data: Kaggle Dataset `seetal-data` attach karo (data/*.txt + tokenizer.json)
      → /kaggle/input/seetal-data/ me milta hai. Ya ./data me rakho.

Sizes (params):
    small    0.85M   (CPU jitna — test ke liye)
    mid      4.6M
    big      13.8M
    big-moe  79.8M   (MoE 8 experts, top-2)
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

import torch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seetal_llm_2.tokenizer import BPE, encode_chunks     # noqa: E402
from seetal_llm_v3 import SeetalConfig, SeetalLLM          # noqa: E402
from seetal_llm_v3.train import TrainConfig, train_loop    # noqa: E402

SIZES = {
    "small": dict(dim=128, layers=4, heads=4, kv_heads=2, hidden=256),
    "mid": dict(dim=256, layers=6, heads=8, kv_heads=4, hidden=640),
    "big": dict(dim=384, layers=8, heads=8, kv_heads=4, hidden=1024),
    "big-moe": dict(dim=384, layers=8, heads=8, kv_heads=4, hidden=1024,
                    mlp_type="moe", num_experts=8, top_k_experts=2),
    # bade tiers (Sarvam-2B se compare: 28L/2048d = 2B) — T4 par large/xl, 30B+ IndiaAI
    "large": dict(dim=512, layers=12, heads=8, kv_heads=4, hidden=1344),   # 35.2M
    "large60": dict(dim=640, layers=14, heads=8, kv_heads=4, hidden=1728),  # 64.95M (2 Jan)
    "xl": dict(dim=768, layers=16, heads=12, kv_heads=4, hidden=2048),     # 102.2M
    "xxl": dict(dim=1024, layers=24, heads=16, kv_heads=8, hidden=2816),   # 285M
}


def find_data_dir(explicit: str = "") -> str:
    """Data folder dhoondho: explicit → /kaggle/input/seetal-data → ./data."""
    cands = [explicit] if explicit else []
    cands += ["/kaggle/input/seetal-data", "/kaggle/input/datasets/seetal-data",
              os.path.join(ROOT, "data")]
    for c in cands:
        if c and os.path.exists(os.path.join(c, "corpus-open.txt")):
            return c
    # fallback: /kaggle/input ke andar kahin bhi (datasets/<slug>/...) corpus-open.txt
    import glob as _glob
    for hit in _glob.glob("/kaggle/input/**/corpus-open.txt", recursive=True):
        return os.path.dirname(hit)
    raise SystemExit("data nahi mili — Kaggle Dataset seetal-data attach karo "
                     "(corpus-open.txt + tokenizer.json chahiye)")


def find_tokenizer(data_dir: str) -> str:
    for p in (os.path.join(data_dir, "tokenizer.json"),
              os.path.join(ROOT, "checkpoints", "tokenizer.json")):
        if os.path.exists(p):
            return p
    raise SystemExit("tokenizer.json nahi mila — Kaggle Dataset me bhejo")



GIT_LIMIT = 90 * 1024 * 1024


def should_git_push(size_bytes: int) -> bool:
    """model.pt git me ja sakta hai? (GitHub 100MB limit)"""
    return size_bytes <= GIT_LIMIT


def push_model_release(token: str, path: str, asset_name: str, tag: str,
                       repo: str = "bhupendarsingh785/Seetal-store") -> bool:
    """bada model GitHub Release me daalo (git limit se bachne ke liye)."""
    import urllib.request, json as _json
    api = f"https://api.github.com/repos/{repo}"
    hdr = {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}
    body = _json.dumps({"tag_name": tag, "name": tag}).encode()
    req = urllib.request.Request(f"{api}/releases", data=body,
                                 headers={**hdr, "Content-Type": "application/json"}, method="POST")
    try:
        rel = _json.loads(urllib.request.urlopen(req, timeout=60).read())
    except Exception:
        req = urllib.request.Request(f"{api}/releases/tags/{tag}", headers=hdr)
        rel = _json.loads(urllib.request.urlopen(req, timeout=60).read())
    up = rel["upload_url"].split("{")[0]
    data = open(path, "rb").read()
    req = urllib.request.Request(f"{up}?name={asset_name}", data=data,
                                 headers={**hdr, "Content-Type": "application/octet-stream"}, method="POST")
    try:
        urllib.request.urlopen(req, timeout=600)
        return True
    except Exception as e:
        print("release upload fail:", str(e)[:120])
        return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", choices=list(SIZES), default="mid")
    ap.add_argument("--sft", action="store_true", help="SFT stage (hindi-sft.jsonl)")
    ap.add_argument("--sft-steps", type=int, default=1500)
    ap.add_argument("--sft-lr", type=float, default=2e-5)   # research: 2e-5 best (arXiv 2412.13337)
    ap.add_argument("--steps", type=int, default=20000)
    ap.add_argument("--block", type=int, default=128)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--data-dir", default="")
    ap.add_argument("--out", default="/kaggle/working/out")
    ap.add_argument("--require-gpu", action="store_true",
                    help="GPU na mile to BLOCKED_NO_GPU likh kar ruk jao (CPU par mat giro)")
    ap.add_argument("--resume", action="store_true",
                    help="out/model.pt se resume karo (agar hai)")
    ap.add_argument("--push", action="store_true",
                    help="GITHUB_TOKEN (Kaggle Secret) ho to result repo me push karo")
    a = ap.parse_args()

    if a.require_gpu and not torch.cuda.is_available():
        print("BLOCKED_NO_GPU")
        raise SystemExit(2)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"device: {device} | torch {torch.__version__} | "
          f"{torch.cuda.get_device_name(0) if device.type == 'cuda' else 'CPU'}")

    data_dir = find_data_dir(a.data_dir)
    tok = BPE.load(find_tokenizer(data_dir))
    # EK BUNDLE: train-bundle.txt (deduped, saari .txt ek jagah) — warna sab .txt
    _bundle = os.path.join(data_dir, "train-bundle.txt")
    if os.path.exists(_bundle):
        text = open(_bundle, encoding="utf-8").read()
        print(f"train-bundle.txt: {len(text):,} chars")
        vtext = open(os.path.join(data_dir, "corpus-open-val.txt"), encoding="utf-8").read()
        tr = torch.tensor(encode_chunks(tok, text), dtype=torch.long)
        va = torch.tensor(encode_chunks(tok, vtext), dtype=torch.long)
        print(f"data: {data_dir} | train {len(tr):,} tok | val {len(va):,} tok")
        _skip_read = True
    else:
        _skip_read = False
    parts = []
    if not _skip_read:
        for fn in sorted(os.listdir(data_dir)):
            if not fn.endswith(".txt") or "val" in fn:
                continue
            t = open(os.path.join(data_dir, fn), encoding="utf-8").read()
            parts.append(t)
            print(f"  + {fn}: {len(t):,} chars")
        text = "\n\n".join(parts)
        print(f"bundle: {len(parts)} files, {len(text):,} chars")
        if len(text) < 1_000_000:
            raise SystemExit(f"bundle bahut chhota ({len(text):,} chars) — data check karo")
        vtext = open(os.path.join(data_dir, "corpus-open-val.txt"), encoding="utf-8").read()
        tr = torch.tensor(encode_chunks(tok, text), dtype=torch.long)
        va = torch.tensor(encode_chunks(tok, vtext), dtype=torch.long)
        print(f"data: {data_dir} | train {len(tr):,} tok | val {len(va):,} tok")

    torch.manual_seed(a.seed)
    cfg = SeetalConfig(vocab_size=tok.vocab_size, max_seq_len=a.block,
                       qk_norm=True, **SIZES[a.size])
    model = SeetalLLM(cfg)
    print(f"size {a.size}: {model.count_parameters():,} params")

    gen = torch.Generator().manual_seed(a.seed)

    def get_batch(split):
        data = tr if split == "train" else va
        ix = torch.randint(0, len(data) - a.block - 1, (a.batch,), generator=gen)
        return (torch.stack([data[i:i + a.block] for i in ix]),
                torch.stack([data[i + 1:i + a.block + 1] for i in ix]))

    tcfg = TrainConfig(max_steps=a.steps, batch_size=a.batch, seq_len=a.block,
                       lr=a.lr, schedule="wsd", weight_decay=0.01, beta2=0.999,
                       out_dir=a.out, seed=a.seed,
                       eval_every=max(1, a.steps // 10),
                       save_every=max(1, a.steps // 2), device=str(device))
    t0 = time.time()
    _resume = os.path.join(a.out, "model.pt") if a.resume else None
    if _resume and os.path.exists(_resume):
        print("resume from", _resume)
    summary = train_loop(model, tcfg, get_batch, resume_from=_resume)
    fin = summary["final"]
    print(f"final: {json.dumps(fin, indent=1)}")

    sft_info = None
    if a.sft:
        sp = os.path.join(data_dir, "hindi-sft.jsonl")
        if not os.path.exists(sp):
            sp = os.path.join(ROOT, "data", "hindi-sft.jsonl")
        if os.path.exists(sp):
            lines = []
            for l in open(sp, encoding="utf-8"):
                if l.strip():
                    r = json.loads(l)
                    lines.append("प्रश्न: " + r["prompt"] + "\nउत्तर: " + r["response"] + "\n\n")
            sft_text = "".join(lines)
            sft_tok = torch.tensor(encode_chunks(tok, sft_text), dtype=torch.long)
            print(f"SFT: {len(lines)} pairs, {len(sft_tok):,} tok")

            # 30 Dec: masked SFT (loss sirf response par) — prompt par -100
            mp = os.path.join(data_dir, "sft-masked.npz")
            if not os.path.exists(mp):
                mp = os.path.join(ROOT, "data", "sft-masked.npz")
            if os.path.exists(mp):
                import numpy as np
                _z = np.load(mp)
                _X, _Y, _v = _z["X"], _z["Y"], _z["val"]
                _tr = np.where(_v == 0)[0]
                _va = np.where(_v == 1)[0]
                print(f"SFT masked: train {len(_tr)} val {len(_va)} block {_X.shape[1]}")

                def get_sft_batch(split):
                    ix = _tr if split == "train" else _va
                    j = ix[np.random.randint(0, len(ix), size=a.batch)]
                    return (torch.tensor(_X[j], dtype=torch.long), torch.tensor(_Y[j], dtype=torch.long))
            else:
                print("SFT masked file nahi mila — purana chunk SFT (kamzor)")

                def get_sft_batch(split):
                    ix = torch.randint(0, max(1, len(sft_tok) - a.block - 1), (a.batch,), generator=gen)
                    return (torch.stack([sft_tok[i:i + a.block] for i in ix]),
                            torch.stack([sft_tok[i + 1:i + a.block + 1] for i in ix]))

            tcfg2 = TrainConfig(max_steps=a.sft_steps, batch_size=a.batch, seq_len=a.block,
                                lr=a.sft_lr, min_lr=a.sft_lr / 10, schedule="cosine",
                                weight_decay=0.01, beta2=0.999, out_dir=a.out, seed=a.seed,
                                eval_every=max(1, a.sft_steps // 5),
                                save_every=max(1, a.sft_steps // 2), device=str(device))
            s2 = train_loop(model, tcfg2, get_sft_batch)
            sft_info = {"pairs": len(lines), "steps": a.sft_steps, "lr": a.sft_lr,
                        "loss": s2["final"].get("val_ce")}
            print("SFT done:", json.dumps(sft_info))
        else:
            raise SystemExit("SFT: hindi-sft.jsonl nahi mila — SFT chhoda nahi jayega (fail)")

    os.makedirs(a.out, exist_ok=True)
    rep = {"when": time.strftime("%Y-%m-%dT%H:%M:%S"), "device": str(device),
           "size": a.size, "params": int(model.count_parameters()),
           "steps": a.steps, "block": a.block, "batch": a.batch, "lr": a.lr,
           "val_ce": fin["val_ce"], "val_ppl": fin["val_ppl"],
           "seconds": round(time.time() - t0, 1)}
    if sft_info:
        rep["sft"] = sft_info
    # checkpoint integrity: model.pt ka sha256 + size report me
    _mp = os.path.join(a.out, "model.pt")
    if os.path.exists(_mp):
        import hashlib
        _h = hashlib.sha256()
        with open(_mp, "rb") as _fh:
            for _chunk in iter(lambda: _fh.read(1 << 20), b""):
                _h.update(_chunk)
        rep["model_sha256"] = _h.hexdigest()
        rep["model_bytes"] = os.path.getsize(_mp)
    json.dump(rep, open(os.path.join(a.out, "kaggle_report.json"), "w"), indent=1)
    print("report:", os.path.join(a.out, "kaggle_report.json"))

    if a.push and os.environ.get("GITHUB_TOKEN"):
        token = os.environ["GITHUB_TOKEN"]
        for f in ("model.pt", "kaggle_report.json"):
            src = os.path.join(a.out, f)
            if not os.path.exists(src):
                continue
            if f == "model.pt" and not should_git_push(os.path.getsize(src)):
                # 100MB se bada -> git me nahi, GitHub Release me
                import time as _t
                tag = f"model-{a.size}-{_t.strftime('%Y%m%d')}"
                ok = push_model_release(token, src, f"kaggle-{a.size}-model.pt", tag)
                print("bada model -> release", tag, "ok" if ok else "FAIL")
                continue
            shutil.copy(src, os.path.join(ROOT, "reports", f"kaggle-{a.size}-{f}"))
        subprocess.run(["git", "add", "-A"], cwd=ROOT, check=False)
        subprocess.run(["git", "-c", "user.email=bhupendarsingh785@gmail.com",
                        "-c", "user.name=bhupendarsingh785", "commit", "-m",
                        f"kaggle GPU: {a.size} {a.steps} steps val {fin['val_ce']:.4f}"],
                       cwd=ROOT, check=False)
        subprocess.run(["git", "push",
                        f"https://x-access-token:{token}@github.com/"
                        "bhupendarsingh785/seetal-llm-2.git", "HEAD:main"], cwd=ROOT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
