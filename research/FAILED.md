# Failed experiments archive

Research me jo try kiya aur kaam nahi aaya — likhna zaroori hai (warna dobara
wahi galti).

---

## 1. Looped transformer from scratch (24 Dec 2026)

**Hypothesis:** weight-tied loop (loops=2) se zyada "soch" milegi.
**Kya hua:** 500 steps, dim 128, 4 layers — loops=2 val **4.7422** vs
loops=1 **4.2447**. Kharab.
**Sabak:** loop from scratch lag karta hai (GLM-5.4 ne pre-trained base adapt
kiya; BabyLM: loop = parameter efficiency, compute nahi).

## 2. QK-Norm (24 Dec 2026)

**Hypothesis:** IMU-1 paper (70M, 9000 steps) — −0.63% train loss.
**Kya hua:** hamare 847k / 800 steps par val **+0.0244** (thoda kharab).
**Sabak:** paper ka number apne scale par verify karo.

## 3. EMA / tail weight averaging (24 Dec 2026)

**Hypothesis:** weight averaging se fayda.
**Kya hua:** val +0.0022 — neutral.
**Sabak:** chhote budget par fayda nahi dikha.

## 4. "threads 4 = 35% tez" (24 Dec 2026)

**Kya hua:** naap liya — 512×512 matmul threads 4 = 2.2ms vs threads 1 = 3.1ms.
**Galti:** ek stuck node process (58.8% CPU, 12 ghante) chal raha tha.
**Sahi naap:** model step — threads 1 = 40ms, 2 = 46ms, 4 = 53ms.
**Sabak:** naap se pehle dekho ki machine saaf hai.
