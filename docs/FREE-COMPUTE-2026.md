# Free CPU / GPU routes — poora scan (27 Dec 2026)

## GPU (free) — checked Dec 2026
| Route | GPU | Free allowance | Card? | Hamare liye |
|---|---|---|---|---|
| **Google Colab** | T4 16 GB | limits publish nahi, session max 12 h | nahi | **pehla** — notebook ready |
| **Lightning AI** | T4/L4/A100-40 | ⚠️ 11 Dec 2026 se free credits pricing page par "not included" — sirf 1 free CPU Studio (4 h restart); GPU paid ~$0.55/h T4 | phone | backup |
| Kaggle | 2× T4 16 GB | ~30 GPU h/week, 12 h session | phone verify | **hamara account blocked** |
| HF ZeroGPU | RTX PRO 6000 48 GB (half) | 5 min/din (free), 2 min signed-out | nahi | bahut kam — sirf demo |
| Modal | T4–H100 | $30/month compute | haan | paid-ish |
| Paperspace | M4000 8 GB | queue, 6 h | ? | kamzor |
| SageMaker Studio Lab | — | **naye customers band** | — | nahi |
| GCP/AWS/Azure trial | GPU nahi | $300 / $100 / $200 | haan | GPU nahi milta |

## CPU (free, always-on)
| Route | Spec | Note |
|---|---|---|
| **Oracle Cloud Always Free** | 2 OCPU / 12 GB ARM (1,500 OCPU-h + 9,000 GB-h/month), 200 GB disk, 10 TB egress | **Jun 2026 me aadha** (4/24 → 2/12); card verification; idle rule: 7 din 95p CPU<20% → reclaim |
| Google Cloud free | 1× e2-micro (1 GB), US regions | chhota cron box |
| GitHub Actions | 2,000 min/month (public repo free) | hamara night rotation isi par |
| AWS free plan | $100 credit | GPU quota 0 |
| Cloudflare Workers | free tier | hamara /chat Worker |

## Faisla (VAANI ke liye)
1. **Colab free T4** — abhi ka raasta (notebook: notebooks/vaani-kokoro-colab.ipynb)
2. ~~Lightning AI free credits~~ — 11 Dec 2026 se nahi (galat info thi, sudhara)
3. **Oracle Always Free** — 12 GB RAM ARM box: teacher data (10,240 clips) + night training CPU par
4. HF ZeroGPU — 5 min/din: inference demo ke liye hi

## Kya chahiye (user side)
- Colab: Google account (ho gaya) → T4 select
- Lightning AI: signup + phone → 1 free CPU Studio (GPU paid)
- Oracle Cloud: signup + card verification (free tier) → ARM VM banao
