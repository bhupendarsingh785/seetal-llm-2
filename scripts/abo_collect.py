#!/usr/bin/env python3
"""abo_collect.py — ABO (Amazon Berkeley Objects) se image<->mesh pairs (CC BY 4.0).

Task #26 (3D data). Sandbox me S3 (unsigned) chalta hai.
    python3 scripts/abo_collect.py --n 15 --out /scratch/work/abo

Kya karta hai:
  1. 3dmodels/metadata/3dmodels.csv.gz -> 7,953 model (id, path, faces, vertices)
  2. listings_0.json.gz -> item_id + main_image_id
  3. dono ka intersection -> (photo, glb) pairs
  4. glb + photo download, manifest.json likho
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import os
import urllib.request

B = "https://amazon-berkeley-objects.s3.amazonaws.com/"


def _get(url: str, timeout: int = 90) -> bytes:
    return urllib.request.urlopen(url, timeout=timeout).read()


def models() -> list:
    d = gzip.decompress(_get(B + "3dmodels/metadata/3dmodels.csv.gz"))
    return list(csv.DictReader(io.StringIO(d.decode("utf-8"))))


def listings(part: int = 0) -> list:
    d = gzip.decompress(_get(B + f"listings/metadata/listings_{part}.json.gz"))
    return [json.loads(l) for l in d.decode("utf-8").splitlines() if l.strip()]


def images() -> dict:
    d = gzip.decompress(_get(B + "images/metadata/images.csv.gz"))
    return {r["image_id"]: r for r in csv.DictReader(io.StringIO(d.decode("utf-8")))}


def collect(n: int = 15, out: str = "/scratch/work/abo", part: int = 0) -> dict:
    os.makedirs(os.path.join(out, "glb"), exist_ok=True)
    os.makedirs(os.path.join(out, "img"), exist_ok=True)
    by3d = {r["3dmodel_id"]: r for r in models()}
    hits = [r for r in listings(part) if r.get("item_id") in by3d and r.get("main_image_id")]
    byid = images()
    man = []
    for h in hits[:n]:
        iid = h["item_id"]
        m = by3d[iid]
        fn = os.path.join(out, "glb", iid + ".glb")
        fi = os.path.join(out, "img", iid + ".jpg")
        if not os.path.exists(fn):
            open(fn, "wb").write(_get(B + "3dmodels/original/" + m["path"]))
        row = byid.get(h.get("main_image_id"))
        if row and not os.path.exists(fi):
            open(fi, "wb").write(_get(B + "images/original/" + row["path"]))
        man.append({"item_id": iid, "glb": fn, "image": fi if os.path.exists(fi) else None,
                    "faces": int(m["faces"]), "vertices": int(m["vertices"])})
    json.dump(man, open(os.path.join(out, "manifest.json"), "w"), indent=1)
    return {"pairs": len(man), "with_image": sum(1 for x in man if x["image"]), "out": out}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=15)
    ap.add_argument("--out", default="/scratch/work/abo")
    ap.add_argument("--part", type=int, default=0)
    a = ap.parse_args()
    print(collect(a.n, a.out, a.part))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
