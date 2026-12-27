# Kaun se platform par login karna hai — aur mujhe kya dena hai (27 Dec 2026)

Har line: **platform** — login kaise — mujhe kya dena hai (uske baad main khud connect kar lungi).

| # | Platform | Login kaise | Mujhe kya dena hai |
|---|---|---|---|
| 1 | **Google Colab** | Google account (phone me already) | kuch nahi — bas notebook khol kar T4 + Run all; screenshot ya error bhej do |
| 2 | **Kaggle** | account + phone verify | phone verify karke bolo "ho gaya" |
| 3 | **Hugging Face** | email se account | **HF token** (read) — Settings → Access Tokens → New token |
| 4 | **Lightning AI** | signup + phone verify | "ho gaya" — phir main steps dunga |
| 5 | **Oracle Cloud** | signup + card verification | "ho gaya" — ARM VM ka details |
| 6 | **Modal** | signup + card | "ho gaya" |
| 7 | **IndiaAI portal** | DigiLocker / e-Pramaan login | "ho gaya" + approval ID |
| 8 | **NSM PARAM** | nsmindia.in institutional email | "ho gaya" |
| 9 | **GitHub** | ✅ already connected | — |
| 10 | **Cloudflare** | ✅ already connected (MCP) | — |
| 11 | **Supabase** | ✅ already connected (MCP) | — |
| 12 | **GitHub Actions** | ✅ GitHub ke saath hi | — |

## Kya dena safe hai / kya nahi
- **Token** (HF) — mujhe de sakte ho, main use karke login karungi; chat me paste karo to turant baad me rotate kar dena.
- **Password kabhi nahi** — password chat me mat bhejo.
- **Card / OTP** — mujhe kabhi nahi; wo sirf tumhare phone par.

## Ek baar connect hone ke baad
`python3 scripts/platforms.py` — status apne aap badal jayega ("not signed up" → "configured").
