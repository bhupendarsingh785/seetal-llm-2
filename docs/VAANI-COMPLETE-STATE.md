# VAANI — adhura kuch nahi (2 Jan 2027)

## Kya poora hai
| Hisa | Halat |
|---|---|
| Voices | 102 (72 kirdaar + 30 profile) — ids unique, names unique |
| Bhav | 11 — matrix 102 x 11 = 1122 rows, 0 dup |
| Combos | 1122/1122 unique (base+pitch+rate+bhav) |
| base_voice | sab 4 Kokoro Hindi me (23 convert kiye, original `teacher_voice` me) |
| Profile engine | pitch + formant + reverb + breath + octave layer |
| Checker | `scripts/vaani_check.py` -> VAANI CHECK OK |
| Bhav matrix builder | `scripts/voice_bhav_matrix.py` |
| ckpt pipeline | `scripts/vaani_ckpt.py` + engine hook + `.github/workflows/vaani-ckpt.yml` |
| 30-voice demo | `30-awaaz-bhav.mp3` (30/30, 123 s) |
| 30-profile demo | **NAHI bana** (agla) |
| Story audio (user script) | 129 lines — job chal raha hai (resume) |
| VAANI ckpt asset | **release me nahi** — workflow chalne par aayega |

## Baaki (kram se)
1. Story 129 lines poore -> mp3 -> deliver
2. 30 profile ka demo mp3 (raakshas, bhoot, phusphus, cheekh...)
3. `vaani-ckpt.yml` chale -> release me `vaani-ckpt.pth` -> engine apne aap use kare
4. Har cheez ke baad: `python3 scripts/vaani_check.py` = VAANI CHECK OK
