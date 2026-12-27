# Training bundle — ek jagah sab kuchh (27 Dec 2026)

## Kya tha problem
Dataset `seetal-data` me 6 .txt files thin, par train script sirf `corpus-open.txt` +
`hindi-gyan.txt` padhta tha — **hindi-behaviour / bhavna / physics-math / sab / varnmala
(17 MB) padhi hi nahi ja rahi thi**.
Aur `hindi-sab.txt` hi baaki sab ka superset hai → 49.7% lines duplicate.

## Setup (step by step)
1. **Dedupe**: saari .txt (val chhod kar) ki lines ka sha1 — pehli baar aayi line rakhi,
   dobara aayi hata di → **148,110 duplicate lines hate**
2. **train-bundle.txt**: 149,844 unique lines · **10.32 M chars** · ~6.9 M tokens (est.)
3. **train script**: pehle `train-bundle.txt` padhta hai (fallback: saari .txt)
4. **val**: `corpus-open-val.txt` (waisi hi)
5. **dataset**: `seetal-data` me bundle + tokenizer + val
6. **kernel**: `seetal-gpu-v2` push (code.zip me naya script)

## Kya bundle me hai
- corpus-open.txt (open Hindi + Hinglish)
- hindi-sab / behaviour / bhavna / physics-math / varnmala
- hindi-gyan.txt (66 docs + video notes + swag-nirdesh)
- (dedupe ke baad, koi line do baar nahi)
