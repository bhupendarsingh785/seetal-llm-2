#!/usr/bin/env python3
"""lab.py — SEETAL research lab ka toolkit.

Research karna aasan ho — queue, template, check, index, aur fetch tools.

    python3 research/lab.py list                 # queue dekho
    python3 research/lab.py new "topic"          # naya research note
    python3 research/lab.py done <slug>          # complete mark karo
    python3 research/lab.py check                # sab docs ki jaanch
    python3 research/lab.py index                # INDEX.md banao
    python3 research/lab.py gh "query"           # GitHub repo search
    python3 research/lab.py hf "query"           # HuggingFace dataset search
    python3 research/lab.py wiki "title"         # Hindi Wikipedia summary
    python3 research/lab.py browser              # Chromium: docs render + source links
    python3 research/lab.py verify               # Independent verification (docs + 278 formulas)

Niyam (research/README.md): yahan sirf research — code baad me.
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

LAB = os.path.dirname(os.path.abspath(__file__))
QUEUE = os.path.join(LAB, "QUEUE.md")
INDEX = os.path.join(LAB, "INDEX.md")
TEMPLATE = os.path.join(LAB, "_template.md")
UA = "SeetalResearchLab/1.0 (https://github.com/bhupendarsingh785/seetal-llm-2)"


def _read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def _write(p, s):
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(s)


def _slug(topic):
    s = topic.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "note"


# ── QUEUE ─────────────────────────────────────────────────────────
def queue_rows():
    """QUEUE.md ke rows -> [{'done': bool, 'slug': str, 'text': str}]"""
    if not os.path.exists(QUEUE):
        return []
    rows = []
    for ln in _read(QUEUE).splitlines():
        m = re.match(r"\s*[-*]\s*\[( |x|X)\]\s*(.+)$", ln)
        if m:
            done = m.group(1).lower() == "x"
            text = m.group(2).strip()
            rows.append({"done": done, "text": text, "slug": _slug(text)})
    return rows


def cmd_list(_a):
    rows = queue_rows()
    if not rows:
        print("queue khaali — `lab.py new \"topic\"` se shuru karo")
        return 0
    for r in rows:
        print(f"  [{'x' if r['done'] else ' '}] {r['text']}")
    open_n = sum(1 for r in rows if not r["done"])
    print(f"\n  {len(rows)} total · {open_n} baaki · {len(rows)-open_n} complete")
    return 0


def cmd_new(a):
    topic = " ".join(a.topic)
    slug = _slug(topic)
    path = os.path.join(LAB, slug.upper().replace("-", "_") + ".md")
    if os.path.exists(path):
        print(f"pehle se hai: {os.path.basename(path)}")
    else:
        tmpl = _read(TEMPLATE) if os.path.exists(TEMPLATE) else "# {topic}\n"
        _write(path, tmpl.replace("{topic}", topic)
                          .replace("{date}", time.strftime("%Y-%m-%d")))
        print(f"note bana: research/{os.path.basename(path)}")
    if not any(r["slug"] == slug for r in queue_rows()):
        with open(QUEUE, "a", encoding="utf-8") as fh:
            fh.write(f"- [ ] {topic}\n")
        print("queue me joda")
    return 0


def cmd_done(a):
    slug = _slug(a.slug)
    if not os.path.exists(QUEUE):
        print("QUEUE.md nahi hai")
        return 1
    lines = _read(QUEUE).splitlines()
    hit = False
    for i, ln in enumerate(lines):
        m = re.match(r"\s*[-*]\s*\[( |x|X)\]\s*(.+)$", ln)
        if m and _slug(m.group(2)) == slug:
            lines[i] = ln.replace("[ ]", "[x]", 1)
            hit = True
    if not hit:
        print(f"queue me nahi mila: {slug}")
        return 1
    _write(QUEUE, "\n".join(lines) + "\n")
    print(f"done: {slug}")
    return 0


# ── CHECK — research note ki sehat ────────────────────────────────
def check_doc(path):
    """Ek doc ke problems (list of str). Khaali list = theek."""
    name = os.path.basename(path)
    # archive/charter docs — research note nahi, structure rule alag
    if name in ("README.md", "INDEX.md", "QUEUE.md", "_template.md",
                "FAILED.md", "LAB-CHARTER.md"):
        return []
    s = _read(path)
    probs = []
    if not s.lstrip().startswith("# "):
        probs.append("title (# ) nahi hai")
    if not re.search(r"(?i)sources?|source:", s):
        probs.append("sources section nahi hai")
    if not re.search(r"(?i)humare liye|humare kaam", s):
        probs.append("'humare liye' section nahi hai")
    if not re.search(r"20\d\d", s):
        probs.append("date nahi hai")
    if len(s) < 500:
        probs.append(f"bahut chhota ({len(s)} chars)")
    return probs


def cmd_check(_a):
    files = sorted(f for f in os.listdir(LAB) if f.endswith(".md"))
    bad = 0
    for f in files:
        probs = check_doc(os.path.join(LAB, f))
        if probs:
            bad += 1
            print(f"  FAIL {f}")
            for p in probs:
                print(f"       - {p}")
        else:
            print(f"  ok   {f}")
    print(f"\n{len(files)-bad}/{len(files)} docs theek")
    return 1 if bad else 0


# ── INDEX ─────────────────────────────────────────────────────────
def cmd_index(_a):
    rows = []
    for f in sorted(os.listdir(LAB)):
        if not f.endswith(".md") or f in ("INDEX.md", "README.md", "QUEUE.md",
                                           "_template.md"):
            continue
        s = _read(os.path.join(LAB, f))
        title = next((ln[2:].strip() for ln in s.splitlines()
                      if ln.startswith("# ")), f)
        dates = re.findall(r"20\d\d-\d\d-\d\d", s)
        rows.append((f, title, dates[-1] if dates else "-", len(s)))
    out = ["# Research index (auto — lab.py index)", ""]
    out.append("| file | title | date | size |")
    out.append("|---|---|---|---|")
    for f, t, d, n in rows:
        out.append(f"| `{f}` | {t} | {d} | {n} |")
    q = queue_rows()
    out.append("")
    out.append(f"Queue: {sum(1 for r in q if not r['done'])} baaki · "
               f"{sum(1 for r in q if r['done'])} complete")
    _write(INDEX, "\n".join(out) + "\n")
    print(f"INDEX.md likha ({len(rows)} docs)")
    return 0


# ── FETCH TOOLS ───────────────────────────────────────────────────
def _get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def cmd_gh(a):
    q = urllib.parse.quote(" ".join(a.query))
    d = _get(f"https://api.github.com/search/repositories?q={q}&sort=stars&per_page=10")
    for r in d.get("items", [])[:10]:
        lic = (r.get("license") or {}).get("spdx_id") or "-"
        print(f"  {r['full_name']:45s} ⭐{r['stargazers_count']:6d} {lic:12s} "
              f"{(r.get('description') or '')[:60]}")
    print(f"  total: {d.get('total_count', 0)}")
    return 0


def cmd_hf(a):
    q = urllib.parse.quote(" ".join(a.query))
    d = _get(f"https://huggingface.co/api/datasets?search={q}&limit=10")
    for x in d[:10]:
        print(f"  {x.get('id', '?'):50s} dl {x.get('downloads', 0)}")
    return 0


def cmd_wiki(a):
    title = urllib.parse.quote(" ".join(a.query))
    u = ("https://hi.wikipedia.org/w/api.php?action=query&prop=extracts"
         f"&explaintext=1&exintro=1&titles={title}&format=json")
    d = _get(u)
    pages = d.get("query", {}).get("pages", {})
    for p in pages.values():
        print(p.get("title"), "—")
        print((p.get("extract") or "(khaali)")[:1500])
    return 0


def cmd_browser(_a):
    """Chromium se research docs + allowlisted sources jaancho."""
    import subprocess
    js = os.path.join(LAB, "browser_check.js")
    if not os.path.exists(js):
        print("browser_check.js nahi mila")
        return 1
    r = subprocess.run(["node", js], cwd=LAB)
    return r.returncode


def cmd_verify(_a):
    """Independent Verification Department — docs + 278 formula bank."""
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(LAB, "verify.py")], cwd=LAB)
    return r.returncode


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="lab.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(fn=cmd_list)
    p = sub.add_parser("new"); p.add_argument("topic", nargs="+"); p.set_defaults(fn=cmd_new)
    p = sub.add_parser("done"); p.add_argument("slug"); p.set_defaults(fn=cmd_done)
    sub.add_parser("check").set_defaults(fn=cmd_check)
    sub.add_parser("index").set_defaults(fn=cmd_index)
    p = sub.add_parser("gh"); p.add_argument("query", nargs="+"); p.set_defaults(fn=cmd_gh)
    p = sub.add_parser("hf"); p.add_argument("query", nargs="+"); p.set_defaults(fn=cmd_hf)
    p = sub.add_parser("wiki"); p.add_argument("query", nargs="+"); p.set_defaults(fn=cmd_wiki)
    sub.add_parser("browser").set_defaults(fn=cmd_browser)
    sub.add_parser("verify").set_defaults(fn=cmd_verify)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
