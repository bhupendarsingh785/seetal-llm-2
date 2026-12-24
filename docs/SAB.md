# सब कुछ एक साथ — combined skill training (24 Dec 2026)

Arjun: "Jo ek AI ko data chahiye vah data sabko le kar acche se train karo
ise, bekar ki chijon ko mat karna"

## Problem

Pehle har skill alag fine-tune thi — `varnmala.pt`, `bhavna.pt`,
`behaviour.pt`, `physics-math.pt` — koi EK model sab skills nahi jaanta tha.

## Fix — sab datasets ek training me

`scripts/build_sab.py` → `data/hindi-sab.txt`:
varnmala + bhavna + behaviour + physics-math (4 part, 3.38M tokens)

### Jo galtiyan mili aur theek hui

1. **varnmala ka abhyas hi nahi tha** — sirf 4854 tokens (0.22%) → combined me
   model ne seekha hi nahi (0/63). Fix: build_varnmala me ABHYAS_REPEAT=150
   (baaki datasets jaisa).
2. **bhavna me hard/baseline ka bhed tha** — 150× sirf hard lines, baaki 10× →
   fix: sab content lines barabar 150× (test_abhyas + verify_abhyas update).
3. **bhavna ka eval marker galat tha** — "—" marker se do lines ka prompt same
   ("क्रोध —" भाव aur षड्रिपु dono me) → 90.5% dikhta tha. Sahi marker
   `--marker "मतलब:"` → **95/95 = 100%**.
4. **eval report ka naam** — `--tag` option (eval-<data>-sab.json), single-skill
   reports na mitein.
5. **continue training** — `--base` option (sab.pt se aur 3000 steps).

## Training

`python3 scripts/train_varnmala.py --data data/hindi-sab.txt --out checkpoints/sab.pt --steps 30000 --max-seq 128`
phir: `--base checkpoints/sab.pt --steps 3000 --seed 11` → final `sab.pt`

| steps | epochs | val | varnmala | bhavna* | behaviour | physics-math |
|---|---|---|---|---|---|---|
| 8000 | 2.4 | 0.048 | 0/63 | — | — | — |
| 16000 | 6.0 | 0.044 | 63/63 | — | 65/65 | 258/258 |
| 30000 | 9.1 | 0.044 | 63/63 | 95/95 | 64/65 | 258/258 |
| **+3000 (final)** | | **0.047** | **63/63** | **95/95** | **65/65** | **258/258** |

*bhavna sahi marker se (मतलब:). **Total 481/481 = 100%.**

## Tests

`tests/test_sab.py` (5) — chaaro part present, size = sum, sample lines,
4 headers, content line count match.
`tests/test_abhyas.py` + `scripts/verify_abhyas.py` — barabar 150× invariant.
