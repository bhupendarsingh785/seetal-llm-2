# AI Research

**Scope:** model architectures, training techniques, efficiency.

**Hamare paas:**
- seetal-llm v1 (numpy, 388,544 params) · seetal-llm-2 v2 (torch, 846,976)
- grown from v1 (971,904) · big (4,972,800) · bridge (v1 → v2 growth)
- experiments: QK-Norm, ReLU², EMA, WSD (ablation: WSD jeeta −0.21)
- looped transformer (loops=2 from scratch: kharab — 4.74 vs 4.24)

**Open questions (queue):**
- tool-verified generation (T1 idea)
- semantic entropy self-check
- loop adapt (pre-trained base par)
- LFM2 hybrid (gated short conv)

**Docs:** BIG-MODEL-SCHOOL.md · OWN-TECH.md · ENTROPY-IN-BIG-MODELS.md · RESEARCH-UPGRADES.md
