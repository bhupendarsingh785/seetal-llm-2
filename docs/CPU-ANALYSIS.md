# CPU analysis — 1 CPU hai, 2 CPU se kya milega? (24 Dec 2026)

Arjun: *"ab to hamen do cpu milane chahiye kyunki hamari do repos hain LLM ki,
check karo acche se kya pata hamare fayda ho jaaye"*

## Naapa — hamare paas kya hai

| check | value |
|---|---|
| `nproc` | **1** |
| `os.sched_getaffinity(0)` | `{0}` |
| `/sys/fs/cgroup/cpuset.cpus.effective` | `0` |
| `/proc/cpuinfo` | 1 processor · `siblings 1` · `cpu cores 1` → **no SMT** |
| model | Intel Xeon |

**1 hi CPU core hai — hyperthreading bhi nahi.**

## 🔴 Bada find — ek stuck process CPU kha raha tha

`ps aux` me mila:

```
node tests/test_robust_vision.js   PID 2603   Dec 23 16:56 se  12h23m   58.8% CPU
```

- `/tmp/gf` (gameforge) ka test — 12 ghante se atka hua
- **wahi test aaj 3 second me 21/21 pass ho jaata hai** → process stale tha
- kill kiya → **wall time 3.64s → 1.81s = 2x tez**

**Matlab: hamare paas 1 CPU tha par mil raha tha ~0.4 CPU.**
Doosra CPU maangne se pehle jo tha wahi wapas mila.

## Thread scaling — pehla naap galat tha

Stuck process ke saath naapa tha: "threads 4 = 35% tez".
Uske marne ke baad **dobara naapa**:

| threads | model step |
|---|---|
| **1** | **40 ms** |
| 2 | 46 ms |
| 4 | 53 ms |

**1 CPU par zyada threads = overhead = dheema.** Ab `set_num_threads(cpu_count)`.
(dono repos me fix.)

## Training ab kitni tez

| | pehle (stuck process ke saath) | ab |
|---|---|---|
| ms/step | 139.6 | **48** |
| 3000 steps | 418.7s | ~144s (estimate) |
| speedup | — | **2.9x** |

## 2 CPU se kya milega? (Amdahl)

Training step = matmul + softmax + AdamW — ~85–90% parallelizable.

```
speedup = 1 / (serial + parallel / 2)
  serial 10%, parallel 90% -> 1.82x
  serial 15%, parallel 85% -> 1.74x
```

**2 CPU → ~1.7–1.8x** (theoretical max 2x).

**Aur ek fayda:** do repos (seetal-llm v1 + seetal-llm-2 v2) **saath me
train** ho sakte hain — abhi ek hi CPU par ek ke baad ek.

## Faisla

| | |
|---|---|
| 1 CPU ab (free) | training 2.9x tez ho gayi |
| 2 CPU chahiye? | **haan, agar available ho** — ~1.8x + parallel repos |
| par pehle | **koi process CPU na kha raha ho** — yeh sabse bada fayda tha |

**Sabak:** naya resource maangne se pehle jo hai usko poora use karo.
1 CPU me se 0.4 mil raha tha — woh 2.5x ka farak tha.
