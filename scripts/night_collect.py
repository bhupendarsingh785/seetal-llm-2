#!/usr/bin/env python3
"""night_collect.py — raat me naya kaam ka data: Hindi Wikipedia (quality filter).

fetch_wiki.py chala kar naye paragraphs laata hai aur unhe
data-collected/wiki-extra.txt me jodta hai (repo me track hota hai).
Bekar data nahi — fetch_wiki.good() filter lagta hai.
"""
from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "open-raw", "wiki_hi.txt")
OUT = os.path.join(ROOT, "data-collected", "wiki-extra.txt")


def main() -> int:
    n = os.environ.get("NIGHT_COLLECT_REQUESTS", "25")
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "fetch_wiki.py"),
                        "--requests", n, "--sleep", "1"], cwd=ROOT)
    if r.returncode != 0:
        print("fetch_wiki failed:", r.returncode)
        return r.returncode
    if not os.path.exists(RAW):
        print("raw file nahi bana")
        return 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    have = set()
    if os.path.exists(OUT):
        have = {l.strip()[:80] for l in open(OUT, encoding="utf-8") if l.strip()}
    new = []
    for l in open(RAW, encoding="utf-8"):
        t = l.strip()
        if t and t[:80] not in have:
            have.add(t[:80])
            new.append(t)
    if new:
        with open(OUT, "a", encoding="utf-8") as fh:
            for t in new:
                fh.write(t + "\n")
    size = os.path.getsize(OUT) if os.path.exists(OUT) else 0
    print(f"night collect: +{len(new)} paragraphs | wiki-extra {size:,} B")

    # extra sources (rotation: simple-en / en-wiki / arxiv) — ek round me ek source
    import datetime
    extra = ["simple-en", "en-wiki", "arxiv"]
    pick = extra[datetime.date.today().toordinal() % len(extra)]
    r2 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "collect_more.py"),
                         "--source", pick, "--requests", "3"], cwd=ROOT)
    print(f"night collect: extra source {pick} rc={r2.returncode}")

    # GitHub skills (rotation: ek repo per round -> data-collected/github-skills.txt)
    r3 = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "night_skills.py"),
                         "--repos", "1"], cwd=ROOT)
    print(f"night collect: github skills rc={r3.returncode}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
