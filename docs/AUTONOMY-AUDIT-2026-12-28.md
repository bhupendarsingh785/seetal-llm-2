# SEETAL — Autonomy Audit (read-only + fixes)

Date: 2026-12-28 (UTC) · Repo: bhupendarsingh785/seetal-llm-2 · Branch: main · Commit: 69b1b2d (audit start)

Verdict: **PARTIALLY AUTONOMOUS** (details in section J).

---

## 1. GitHub state (verified)

| Item | Value | Evidence |
|---|---|---|
| Repo | bhupendarsingh785/seetal-llm-2 (public) | gh api repos/... full_name |
| Branch | main | git branch |
| Commit (audit start) | 69b1b2df21ef1d5221f7e31f3756ce0f29a99288 | git rev-parse HEAD |
| Permissions | admin, maintain, push, pull, triage | gh api repos/... permissions |
| Workflows (files) | 10 files in .github/workflows | ls .github/workflows |
| Workflows (GitHub) | 10, all "active" | gh workflow list |
| Total runs | 546 | gh api .../actions/runs total_count |
| API rate limit | 5000/h, 4993 remaining | gh api rate_limit |
| Secrets list | **NOT VERIFIED** — API 403 (App has no secrets scope) | gh secret list → 403 |
| KAGGLE_API_TOKEN works | verified: token set: yes, username bhupendra785, quota printed | kaggle-check run 52194963772 |
| Actions billing/minutes | **NOT VERIFIED** — 403 | gh api billing/actions → 403 |

## 2. Workflows (10)

| File | Trigger | Cron (UTC) | Last run | Result |
|---|---|---|---|---|
| ci.yml | push, pull_request, dispatch | — | 52194702518 | success |
| kaggle-agent.yml | push (kaggle/task.txt, agent.py, kernel2/**) | — | 52194702697 | failure → see fixes |
| kaggle-check.yml | dispatch, schedule, push | `*/30 * * * *` | 52194963772 | success |
| kaggle-probe.yml | dispatch, push | — | 52103468697 | success (GPU probe) |
| kaggle-train.yml | dispatch, push | — | 52193027720 | success (pushed kernel v4) |
| night-keeper.yml | schedule, dispatch, push | `*/30 * * * *` | 52170010714 | success |
| night.yml | schedule, dispatch, push | `13 * * * *` | 52194852988 | in_progress (after fix) |
| pages.yml | push, dispatch | — | 52051695874 | failure (403 Pages API) |
| train.yml | push, dispatch | — | 52120575131 | success |
| voice-health.yml | schedule, dispatch, push | `30 2 * * *` | 52060149100 | failure (git) → fixed |

Cron is UTC (GitHub Actions schedule always UTC).

## 3. Phone independence

- No process runs on the phone: everything is GitHub-hosted runners (`ubuntu-latest`) + Kaggle servers.
- No Termux, no local Python/Node, no mobile service, no local file, no local server needed.
- GitHub Actions schedules run on GitHub's servers — phone off / internet off does not stop them.
- Kaggle kernel runs on Kaggle's GPU machine — independent of the phone.
- Caveat: GitHub `schedule` cron is best-effort (can be delayed); observed gap: kaggle-check cron did not fire between 23:05 and 00:08 UTC.

## 4. Kaggle GPU — verified

| Item | Value | Evidence |
|---|---|---|
| Account | bhupendra785 | kaggle config view (log) |
| Quota | 30.00h, used 0.20h, 29.80h left, refresh 2027-01-02 | kaggle quota |
| Kernel | bhupendra785/seetal-gpu-v2 | metadata |
| Accelerator | GPU T4 x2 (enable_gpu true, machine_shape NvidiaTeslaT4) | kernel metadata pulled |
| Dataset sources | bhupendra785/seetal-code, bhupendra785/seetal-data | metadata pulled |
| GPU proof | probe: torch 2.11.0+cu130, cuda True, device_count 2, GPU 0/1 Tesla T4, CUDA_OK | probe log |
| Mount path | `/kaggle/input/datasets/<slug>` (was the bug) | kernel log: inputs: ['/kaggle/input/datasets'] |
| Status now | **RUNNING** | kaggle-agent run 52194702697 log |
| Training log | not visible yet — Kaggle saves log only after the session ends | kaggle kernels logs → "The log is empty. A queued or running session has no saved log yet" |
| Checkpoint | `/kaggle/working/out/model.pt` + kaggle_report.json, pushed to repo reports/kaggle-{size}-model.pt when GITHUB_TOKEN secret present | seetal_train_gpu.py lines 146-166 |
| Resume | NOT implemented (no resume-from-checkpoint) | seetal_train_gpu.py |

## 5. What "QUEUED" meant

Kaggle kernel queue (not GitHub). The kernel version is submitted and accepted by Kaggle; it waits for a GPU worker.
States seen: QUEUED → RUNNING (now). It started on its own once a worker was free.
Verified: 15:30 UTC push → queued ~2h15 → (v1 ran, error) → after fixes v4 queued → RUNNING at ~00:20 UTC.

## 6. Night automation

- `night`: hourly at :13 UTC, timeout 350 min, concurrency group `night-rotation` (cancel-in-progress false → no duplicate runs).
  Runs: download dataset → build datasets → `agent.py night-step` (train next dataset, CPU) → collect data → checks → commit.
- `night-keeper`: every 30 min; if night's last run is completed and older than 3300 s → `gh workflow run night.yml`; else skip.
  So it can restart a missed night run (dispatch), not a stuck one.
- Was broken: `build datasets` step failed with `ModuleNotFoundError: pandas`, then `pyarrow`.
  Fixed today: install line now `pip install -q 'tokenizers<1.0' numpy kaggle pandas pyarrow`.
  Last night run: build datasets step **success**, job in progress.

## 7. Data & checkpoints

- Dataset: `bhupendra785/seetal-data` (train-bundle.txt 14.7 MB + val + tokenizer + hindi-*.txt) and `bhupendra785/seetal-code` (code.zip content), Kaggle datasets.
- Training output: `/kaggle/working/out` on the Kaggle runner → Kaggle kernel output (persisted with the kernel version).
- Push to repo: reports/kaggle-{size}-model.pt + kaggle_report.json (needs GITHUB_TOKEN Kaggle secret).
- Checkpoints in repo: checkpoints/*.pt (8 files, 3.4–3.9 MB).
- Backup: git repo (every change committed); Kaggle dataset versions.
- Not present: resume from checkpoint, checkpoint integrity hash check.

## 8. Errors: detection vs recovery

| Case | Detected? | Auto recovery? |
|---|---|---|
| Workflow failure | yes (Actions shows failure) | no auto-retry |
| Night missed/stale | yes (night-keeper) | yes — re-dispatch |
| Kaggle kernel ERROR | yes (kaggle-check status json) | no auto re-push |
| GPU not available | yes (`BLOCKED_NO_GPU` in script, probe) | no (waits) |
| Dataset missing | yes (FileNotFoundError in log) | no |
| Auth failure | shows in log | no — needs user |
| Rate limit | 403/429 in log | no |
| Timeout | yes | no |
| OOM | would show in log | no |
| Checkpoint corruption | no | no |
| Duplicate night | yes (concurrency group) | prevented |
| Storage full | no | no |
| Dependency missing | yes (ModuleNotFoundError) | fixed once (pandas/pyarrow) |

## 9. Capability classification

- VERIFIED: read repo/files/workflows/logs; trigger workflow (via push); Kaggle submit/status; read Kaggle logs; run tests; edit code; verify own work.
- PARTIALLY VERIFIED: kernel restart (can push a new version; cannot cancel a queued session — API 403); GPU availability check (probe only).
- NOT VERIFIED: GitHub secrets list; Actions billing/minutes; kernel log while running.
- NOT POSSIBLE: GitHub Pages (App lacks Pages permission — 403).

## 10. Fixes made during audit (commit 7eb5308, b92f469, cff4a24)

1. night.yml — added `pandas` then `pyarrow` to pip install (build datasets step now passes).
2. voice-health.yml — `git pull --rebase --autostash` (was failing: unstaged changes).
3. kaggle/agent.py — KERNEL/OLD_KERNEL/DATASET from singh7850 → bhupendra785 (agent was 403 on old kernels).

---

## FINAL REPORT

### A. Verified claims
- 10 workflow files, all active on GitHub ✓
- 4 cron schedules: kaggle-check */30, night :13 hourly, night-keeper */30, voice-health 02:30 UTC ✓
- GPU works: 2× Tesla T4, CUDA_OK ✓
- Training is now RUNNING (v4) ✓
- Dataset + bundle in Kaggle dataset ✓ (train-bundle.txt 14.7 MB)
- No phone/local process needed ✓

### B. False / misleading claims I made earlier
- "sab 10 workflows active hain" — true as status, but 4 were FAILING (night, voice-health, pages, kaggle-agent). I did not check the runs. Corrected today.
- "night rotation chal raha hai (36 rounds)" — the 36 rounds are old; night has failed since 2026-12-26 18:32 UTC until the fix today.
- "QUEUED → apne aap shuru hogi" — happened, but after 3 failed attempts (mount path bug); it was not guaranteed then.

### C. Unverified
- GitHub Actions minutes/billing (403).
- Secrets list (403) — only that KAGGLE_API_TOKEN works (log evidence).
- Kernel log while running.
- Kaggle session time limit / whether 20000 steps fit in one session.

### D. Active infrastructure now
- GitHub Actions: ubuntu-latest runners (temporary, per run)
- Kaggle kernel bhupendra785/seetal-gpu-v2: RUNNING on 2× T4
- Repo commits push state: reports/kaggle-status.json etc.

### E. Phone independence
Yes — phone off is fine. Scheduled: kaggle-check, night, night-keeper, voice-health. Push-triggered: ci, kaggle-train, kaggle-probe, kaggle-agent, train, pages.
Caveat: GitHub cron can be delayed (observed gap), night-keeper compensates for night only.

### F. Training status
RUNNING (started ~00:20 UTC 2026-12-28), kernel v4, GPU T4 x2, quota 29.80h left.

### G. Remaining work
- Verify training log/steps once the session ends; check checkpoint + report.
- pages.yml fails (403) — needs Pages permission.
- kaggle-agent exit 1 when kernel is RUNNING (kernels_ok only COMPLETE) — cosmetic; consider treating RUNNING as ok.
- No auto-retry for Kaggle kernel ERROR; no resume from checkpoint; no integrity check.

### H. Risks
- Kaggle session limit (if steps don't finish in one session, progress is lost — no resume).
- GitHub cron delay (best effort).
- Token expiry → all Kaggle steps fail (needs user).
- Actions minutes limit unknown (free tier 2000 min/month for private; public repo = free) — repo is public → Actions free.

### I. Required permissions / user actions
- None right now for training.
- Optional: Pages permission for pages.yml; GitHub App scopes to read secrets/billing.

### J. Final verdict
**PARTIALLY AUTONOMOUS** — the training pipeline and schedules run without the phone; recovery is partial (night only); Kaggle kernel errors and token expiry need the user.
