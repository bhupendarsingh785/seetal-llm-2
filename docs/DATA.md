# Data — sources, license, quality filter (24 Dec 2026)

Arjun: *"bekar data nahin lena hai"*

## Sources (sab open)

| dataset | source | license | kitna |
|---|---|---|---|
| Hindi text corpus 24M (sample) | `mgks/hindi-text-corpus-24M-cleaned` | **CC BY-NC 4.0** | 8,027 docs · 1.69M chars |
| English → Hinglish | `findnitai/english-to-hinglish` | **Apache-2.0** | 151,521 docs · 7.73M chars |
| Hindi Wikipedia | hi.wikipedia.org API | **CC BY-SA 4.0** | 2,092 docs · 1.47M chars |

**24 Dec 2026 — corpus 2.3x:** 6.26 MB → **14.3 MB** train · val 1.57 MB
(145,537 train docs · 16,103 val docs, document-level split).

## Quality filter — bekar data hatao

**Hindi sample** — sab `quality_score >= 0.8` (min 0.8, mean 0.924) —
pehle se filtered. 8029 → 8027 (2 duplicate/too-short).

**Hindi Wikipedia** — `scripts/fetch_wiki.py` (200 requests × 20 intros = 3286):
filter `good()` — **3286 → 2092** (36% hataya):
- length >= 200 chars (stub nahi)
- Devanagari ratio >= 0.5 (Hindi text)
- digits < 15% (list/table nahi)
- commas < 5% (list nahi)

**Hinglish** — 189,102 → 151,521 (len < 20 hata, dedupe).

**Sab par:** strip, min length 20, md5 exact dedupe, hash-based
document-level split (90/10).

## Data git me NAHI

`data/*.txt` · `data/open-raw/` · `checkpoints*/` gitignored (DATA-RULE).

## License note

CC BY-NC 4.0 = research/non-commercial → commercial use se pehle hatana.
CC BY-SA 4.0 (Wikipedia) = attribution + share-alike.
Apache-2.0 = free use, attribution.
