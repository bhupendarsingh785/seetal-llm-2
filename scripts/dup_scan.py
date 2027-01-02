#!/usr/bin/env python3
"""dup_scan.py — poore system me duplicate pakdo (31 Dec 2026).

3 tarike:
  1. content hash  — bilkul same file (sha1) kahin bhi ho
  2. basename      — same naam ki file alag folders me (galat import ka khatra)
  3. line dup      — data/*.jsonl, *.txt me same line kitni baar

    python3 scripts/dup_scan.py            # report
    python3 scripts/dup_scan.py --fix-list # delete karne layak list (sirf dikhao)

SAFETY (bahut zaroori): ye script **kuch delete nahi karta** — kabhi bhi.
Sirf report deta hai. Koi bhi duplicate hatane se pehle:
  1. dono copies ka role check karo (kaun import karta hai, kaun chalata hai)
  2. ek hi copy rakho — jo system me wired hai (import/test/CI)
  3. delete ke baad tests + CI chalao; kuch toote to turant wapas
"original system na cut jaye" — isliye delete ka koi automatic raasta isme nahi hai.
Exit 1 agar content duplicate mile (CI me pakda jaye).
"""
from __future__ import annotations

import hashlib
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {".git", "__pycache__", "node_modules", ".venv", "venv", "checkpoints", "reports", "data"}


def walk():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            p = os.path.join(dp, f)
            try:
                if os.path.getsize(p) > 5_000_000:
                    continue
            except OSError:
                continue
            yield p


def scan():
    by_hash = defaultdict(list)
    by_name = defaultdict(list)
    for p in walk():
        rel = os.path.relpath(p, ROOT)
        try:
            h = hashlib.sha1(open(p, "rb").read()).hexdigest()
        except OSError:
            continue
        by_hash[h].append(rel)
        by_name[os.path.basename(p)].append(rel)
    dup_hash = {h: v for h, v in by_hash.items() if len(v) > 1}
    dup_name = {n: v for n, v in by_name.items() if len(v) > 1}
    return dup_hash, dup_name



# ---------------- near-duplicate (MinHash + LSH) — research 31 Dec 2026
# Shingle = 5 tokens (normalized), MinHash 64 perms, LSH 16 bands x 4 rows, Jaccard >= 0.7
# (MegaCpp/BigCode/SevyDevy: exact SHA first, phir near-dup; candidate exact Jaccard se verify)
SHINGLE = 5
MINHASH = 64
BANDS, ROWS = 16, 4
JACCARD = 0.7
TEXT_EXT = {".py", ".md", ".txt", ".json", ".yml", ".yaml", ".js", ".html", ".css"}


def _shingles(text: str) -> set:
    toks = text.split()
    if len(toks) < SHINGLE:
        return set()
    return {" ".join(toks[i:i + SHINGLE]) for i in range(len(toks) - SHINGLE + 1)}


def _sig(sh: set) -> tuple:
    """bottom-k sketch: ek hi hash se k sabse chhote values (MinHash ka fast roop)."""
    import hashlib
    if not sh:
        return ()
    hs = sorted(int(hashlib.md5(s.encode()).hexdigest()[:8], 16) for s in sh)
    return tuple(hs[:MINHASH])


def near_dups(min_lines: int = 20):
    """Near-duplicate file pairs (MinHash+LSH candidates, exact Jaccard verify)."""
    import os
    files = {}
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            if os.path.splitext(f)[1].lower() not in TEXT_EXT:
                continue
            p = os.path.join(dp, f)
            try:
                if os.path.getsize(p) > 20 * 1024 * 1024:
                    continue          # 20MB+ data files skip (warna OOM — 2 Jan)
                t = open(p, encoding="utf-8", errors="ignore").read()
            except OSError:
                continue
            if t.count("\n") < min_lines:
                continue
            files[os.path.relpath(p, ROOT)] = _shingles(t)
    buckets = defaultdict(list)
    for rel, sh in files.items():
        sg = _sig(sh)
        if not sg:
            continue
        for b in range(BANDS):
            buckets[(b, sg[b * ROWS:(b + 1) * ROWS])].append(rel)
    seen = set()
    out = []
    for k, v in buckets.items():
        if len(v) < 2 or len(v) > 40:
            continue
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                a, b = sorted((v[i], v[j]))
                if (a, b) in seen:
                    continue
                seen.add((a, b))
                A, B = files[a], files[b]
                jac = len(A & B) / max(1, len(A | B))
                if jac >= JACCARD:
                    out.append((round(jac, 3), a, b))
    return sorted(out, reverse=True)


def data_dups() -> dict:
    """data/*.jsonl me duplicate lines (exact)."""
    import os
    from collections import Counter
    out = {}
    d = os.path.join(ROOT, "data")
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if not f.endswith((".jsonl", ".txt")):
            continue
        p = os.path.join(d, f)
        try:
            L = [l.strip() for l in open(p, encoding="utf-8") if l.strip()]
        except OSError:
            continue
        c = Counter(L)
        dup = sum(1 for k, n in c.items() if n > 1)
        if dup:
            out[f] = {"lines": len(L), "dup_lines": dup}
    return out


def main() -> int:
    dh, dn = scan()
    print(f"content duplicate groups: {len(dh)} | same-name groups: {len(dn)}")
    for h, v in list(dh.items())[:10]:
        print("  DUP:", " | ".join(v))
    for n, v in list(dn.items())[:10]:
        print("  name:", n, "->", len(v), "jagah")
    dd = data_dups()
    print("data duplicate lines:", dd if dd else "koi nahi")
    nd = near_dups()
    print(f"near-duplicate pairs (Jaccard >= {JACCARD}): {len(nd)}")
    for j, a, b in nd[:8]:
        print(f"  NEAR {j}: {a}  ~  {b}")
    if "--fix-list" in sys.argv:
        print("SAFE MODE: kuch delete nahi hota — sirf list (role check karke khud hatao)")
        for h, v in dh.items():
            for x in v[1:]:
                print("delete-candidate (pehle role check karo):", x)
    return 1 if dh else 0


if __name__ == "__main__":
    raise SystemExit(main())
