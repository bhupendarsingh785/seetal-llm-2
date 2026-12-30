# kaggle-check khud kyun nahi chala — aur permanent fix (30 Dec 2026)

## Kya hua
- `kaggle-check.yml` me `schedule: cron '*/30 * * * *'` tha
- par schedule runs: 20:18 → 01:28 → **agla nahi** (5+ ghante gap)
- `night` (hourly cron) bhi 03:29, 22:42, 17:11, 08:16 — har 5-8 ghante

## Root cause (GitHub docs)
- `schedule` **high load par delay hota hai aur drop bhi ho sakta hai** — khaas kar har ghante ke shuru me (:00) [cite:3900e95b]
- public repo me 60 din activity na ho to schedule **auto-disable** [cite:a4434ff2]
- schedule sirf default branch par chalta hai [cite:9ea4adfe]

## Fix (permanent, 3 part)
1. **push trigger — har push par** (path filter hataya): koi bhi commit (night, ci, hum) → check chalega
2. **bot ke apne commits skip** (job-level `if:`): "kaggle status", "agla-kadam", "vaani audit",
   "kaggle heal", "kaggle result", "kaggle auto-dispatch" — loop se bachne ke liye
3. **concurrency group `kaggle-check`** (cancel-in-progress: false): do push ek saath aayein to
   ek waqt me ek run — git rebase conflict (jo 04:54 par hua) band
4. cron `13,43 * * * *` (:00 high-load se bachao) — backup ke liye

## Test (30 Dec 04:54-04:56 UTC)
- normal push (docs change) → kaggle-check **khud chala** ✓ (event=push)
- do push ek saath → pehle conflict (failure) → concurrency ke baad **success** ✓

## Rule
- schedule par bharosa nahi — push trigger hi asli engine hai
- agar koi push nahi hua to schedule backup (13,43)
