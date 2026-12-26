# Night keeper — bina tumhare type kiye raat bhar automatic (26 Dec 2026)

Problem: sandbox ka loop max 120 min chalta hai (job timeout), aur night.yml ka `schedule`
cron irregular (kabhi 5 ghante ka gap). Isliye bina user ke kuch raat bhar nahi chalta tha.

Fix: `.github/workflows/night-keeper.yml` (GitHub Actions par, 24x7 cloud):
- trigger: schedule `*/30 * * * *` + workflow_dispatch + push (keeper file badle to)
- har 30 min: last night.yml run ka createdAt dekho
  - agar koi night run chal raha hai -> skip
  - agar age <= 55 min (3300s) -> skip
  - warna: `gh workflow run night.yml --ref main` (GITHUB_TOKEN, permissions: actions: write)
  - dispatch fail ho to fallback: reports/night-tick.txt push (contents: write)
- concurrency: night-keeper (alag group), night.yml ka `night-rotation` group overlap rokta hai

Verified:
- push-trigger run: age=1578s -> "recent enough - no dispatch" (sahi decision)
- test (STALE_SECS=0): dispatch hua -> night.yml run event=workflow_dispatch 18:32:18Z (state index 13 -> bio-computing)
- phir STALE_SECS hata ke 3300 default wapas

Ab: keeper har 30 min check karega; night stale mile to khud dispatch -> raat bhar rotation chalta rahega
bina kisi tick, bina user ke. Sandbox loop (120 min) ki zaroorat nahi.
