#!/usr/bin/env python3
"""ledger_pdf.py — evidence ledger se PDF task report.

    python3 scripts/ledger_pdf.py [out.pdf]
"""
from __future__ import annotations

import json
import os
import sys
from collections import defaultdict

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, "reports", "evidence-ledger.jsonl")


def main() -> int:
    out = sys.argv[1] if len(sys.argv) > 1 else "/scratch/output/SEETAL-TASK-REPORT.pdf"
    rows = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()] if os.path.exists(LEDGER) else []
    g = defaultdict(list)
    for r in rows:
        g[r["status"]].append(r)

    ss = getSampleStyleSheet()
    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=16 * mm)
    story = [Paragraph("SEETAL — Task Report (evidence ledger)", ss["Title"]), Spacer(1, 6 * mm),
             Paragraph(f"Total rows: {len(rows)}", ss["Normal"]), Spacer(1, 4 * mm)]
    for st in ("VERIFIED_COMPLETE", "PARTIALLY_COMPLETED", "BLOCKED", "NOT_EXECUTED", "FAILED", "UNVERIFIED"):
        if st not in g:
            continue
        story.append(Paragraph(f"{st} ({len(g[st])})", ss["Heading2"]))
        for r in g[st]:
            ev = (r.get("evidence") or "").replace("&", "&amp;").replace("<", "&lt;")
            story.append(Paragraph(f"- <b>{r['task']}</b>: {ev}", ss["Normal"]))
        story.append(Spacer(1, 3 * mm))
    doc.build(story)
    print("PDF:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
