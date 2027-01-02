#!/usr/bin/env python3
"""abo_collect_more.py — ABO listings (parts 0-9) se aur pairs (manifest me jo hai skip)."""
from __future__ import annotations
import csv, gzip, io, json, os, sys, urllib.request

B = "https://amazon-berkeley-objects.s3.amazonaws.com/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "abo-manifest.json")


def _get(u, t=120):
    return urllib.request.urlopen(u, timeout=t).read()


def main() -> int:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    out = sys.argv[2] if len(sys.argv) > 2 else "/scratch/work/abm"
    have = {x["item_id"] for x in json.load(open(MAN, encoding="utf-8"))}
    md = gzip.decompress(_get(B + "3dmodels/metadata/3dmodels.csv.gz"))
    by3d = {r["3dmodel_id"]: r for r in csv.DictReader(io.StringIO(md.decode("utf-8")))}
    imgs = {r["image_id"]: r for r in csv.DictReader(io.StringIO(
        gzip.decompress(_get(B + "images/metadata/images.csv.gz")).decode("utf-8")))}
    os.makedirs(out + "/glb", exist_ok=True); os.makedirs(out + "/img", exist_ok=True)
    got, man = 0, []
    for part in range(10):
        d = gzip.decompress(_get(B + f"listings/metadata/listings_{part}.json.gz")).decode("utf-8")
        for l in d.splitlines():
            if not l.strip(): continue
            r = json.loads(l)
            iid = r.get("item_id")
            if iid in have or iid not in by3d or not r.get("main_image_id"): continue
            m = by3d[iid]; img = imgs.get(r["main_image_id"])
            fn = f"{out}/glb/{iid}.glb"; fi = f"{out}/img/{iid}.jpg"
            try:
                if not os.path.exists(fn):
                    open(fn, "wb").write(_get(B + "3dmodels/original/" + m["path"]))
                if img and not os.path.exists(fi):
                    open(fi, "wb").write(_get(B + "images/original/" + img["path"]))
            except Exception as e:
                print("skip", iid, str(e)[:50]); continue
            man.append({"item_id": iid, "glb": f"{iid}.glb", "image": f"{iid}.jpg" if os.path.exists(fi) else None,
                        "faces": int(m.get("faces") or 0), "vertices": int(m.get("vertices") or 0)})
            got += 1
            if got >= n:
                json.dump(man, open(out + "/manifest.json", "w"), indent=1)
                print("collected", got, "->", out); return 0
    json.dump(man, open(out + "/manifest.json", "w"), indent=1)
    print("collected", got, "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
