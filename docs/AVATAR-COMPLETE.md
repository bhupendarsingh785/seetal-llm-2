# SEETAL Avatar — poora report (27 Dec 2026)

URL: **https://seetal-device.pages.dev/avatar.html**
(Cloudflare Pages project `seetal-device`)

Ye file batati hai: avatar me kya-kya hai, kaise bana hai, kahan-kahan rehta hai,
kaun se bugs mile aur theek hue, aur kya sudhar sakte hain.

---

## 1. Ek line me
Phone browser me ek glowing avatar (SEETAL ki image) jo bole (browser TTS),
sune (browser mic) aur SEETAL se chat karke jawab bole (Cloudflare Worker + Workers AI).

## 2. Files
| File | Kya |
|---|---|
| `web/avatar.html` | poora page (~9.6 KB, single file — HTML + CSS + JS) |
| `web/seetal-avatar.png` | avatar image (512x512, ~89 KB) — PIL se banayi |
| `docs/AVATAR-PAGE.md` | chhoti notes (deploy steps, bugs) |
| `docs/AVATAR-COMPLETE.md` | ye report |

Server side: Cloudflare Worker `seetal-api` (https://seetal-api.seetal-sw.workers.dev) ka
`POST /chat` route + D1 table `notes`.

## 3. Page me kya-kya hai (HTML)
- **header** — title "SEETAL — AVATAR", sub, aur **status pill** (#state):
  states: `taiyaar` (idle) · `sun rahi hoon` (listening) · `soch rahi hoon` (thinking) ·
  `bol rahi hoon` (speaking) · `error`
- **#warn** — mic ke liye HTTPS + Chrome/Edge chahiye (warna dikhta hai)
- **.stage** — 2 rings (CSS animation) + `<img id="orb" class="orb" src=".../seetal-avatar.png">` + **#say** (jo bol rahi hai wo text)
- **.quick** — 3 quick buttons: "Namaste Swag" · "Kaise ho?" · "Ye kaise chalta hai?"
- **#text** — textarea (jo likhoge wahi bolegi)
- **#speak** ("Bolo 🔊") — chat + bol
- **#mic** ("Mic 🎤") — suno (SpeechRecognition)
- **#chaton** — checkbox "SEETAL se chat karke jawab lo (Worker /chat)" — default ON
- **#voice** — voice picker (browser ki voices; `hi` wali pehle select hoti hai)
- **#log** — last 5 log lines (suna / bola / SEETAL reply / error)
- **#note** — note: koi server nahi, koi key nahi; live streaming nahi

## 4. CSS (look)
- Dark navy theme (`--bg:#070d18`, accent cyan `#22d3ee`)
- **Animations**: `breathe` (3.2s scale 1→1.06 — saans), `speak` (0.55s scale 1.02→1.14 — bolte waqt),
  `ring` (2 rings 3s/4.4s)
- `.orb.speaking` / `.orb.listening` classes JS se lagti hain
- `img.orb { object-fit:cover; border-radius:50%; box-shadow glow }`
- Mobile-first: max-width 560px, bade buttons

## 5. JS — teen hisse
### (a) Awaaz (bolna) — browser ka `speechSynthesis`
- `loadVoices()` — voices list + `hi` wali select
- `speak(text)` — `SpeechSynthesisUtterance`, `u.lang = 'hi-IN'` (voice mila to uska lang),
  `rate=1, pitch=1`
  - `onstart` → state "bol rahi hoon", orb me `.speaking`
  - `onend` → state "taiyaar"
  - `onerror` → state "error" + log
### (b) Mic (sunna) — `SpeechRecognition` / `webkitSpeechRecognition`
- `lang = 'hi-IN'`, `interimResults = true`, `continuous = false`
- `onresult` → text box me transcript; final aane par `chatAndSpeak(t)`
- `onerror` → log + state error
- `Rec` na ho to button disabled ("Mic nahi") + warn
### (c) Chat — `chatAndSpeak(t)`
```
fetch('https://seetal-api.seetal-sw.workers.dev/chat',
      {method:'POST', headers:{'Content-Type':'application/json'},
       body: JSON.stringify({message: t})})
  .then(r => r.json())
  .then(d => { reply = d.reply; log('SEETAL: ...'); speak(reply); })
  .catch(e => { log('chat error'); speak(t); });   // fallback: jo bola wahi dohra
```
- `chatOn` unchecked → sirf `speak(t)` (bina chat)
- Bolo button, quick buttons aur mic final — teeno `chatAndSpeak` use karte hain

## 6. Chat backend — Cloudflare Worker `/chat`
- URL: `https://seetal-api.seetal-sw.workers.dev/chat` (public route, **rate limit 60 req/min per IP**)
- Body: `{ "message": "..." }` (max 500 chars) → Response: `{ "reply": "..." }`
- Model: Workers AI **`@cf/meta/llama-3.3-70b-instruct-fp8-fast`**
- System prompt: "Tum SEETAL ho — Swag ki Hinglish dost. Chhota (2-4 line) Hinglish me jawab do. Sach bolo."
- `max_tokens: 220`
- Har chat D1 `notes` me log hoti hai: `kind='chat'`, `text=message`, `meta={reply}`
- Bindings: D1 `DB` (seetal-db) · KV `KV` (seetal-kv) · rate limit `RATE_LIMITER` · AI `AI`

## 7. Avatar image — kaise banayi
`web/seetal-avatar.png` (512x512) — Python **PIL** se, koi AI image-gen nahi
(Workers AI image models MCP se blocked the: "does not run models that generate images").
Steps (script `scripts` me nahi, one-off):
1. background `#070d18`
2. 3 cyan rings (radius 246/214/184, alpha blend)
3. soft hair glow — blurred ellipse (GaussianBlur 38), color `#127896`
4. silhouette: head ellipse + neck rect + shoulders ellipse → blur 5 → `#3cc8e1` composite
5. inner light core: blur 22 → `#c8f8ff` composite
6. vignette: big blurred ellipse se edges dark
Page me image GitHub raw se aati hai:
`https://raw.githubusercontent.com/bhupendarsingh785/seetal-llm-2/main/web/seetal-avatar.png`

## 8. Hosting — Cloudflare Pages (direct upload)
- Project `seetal-device`; files: `/index.html` (device-connect) · `/device-connect.html` · `/avatar.html`
- Asset hash rule: `sha256(base64(content) + ".html").hex[:32]`  (ext me dot hota hai!)
- Flow: `GET .../upload-token` → `POST /pages/assets/check-missing` → `POST /pages/assets/upload`
  (`[{key, value(base64), metadata:{contentType}, base64:true}]`) → `POST /pages/assets/upsert-hashes`
  → `POST .../deployments` **multipart/form-data** me: `manifest` = JSON **string** field + `branch=main`
- Last deployment: `f7536ffc-c921-4870-b58c-b88003879868` (success), avatar.html hash `5434aac8...`

## 9. Bugs jo mile aur theek hue
1. **`chatAndSpeak` call hota tha par function define nahi tha** (patch ka leading-space mismatch) →
   page par chat kaam nahi karta tha; fix: function (fetch ke saath) add, Bolo button bhi `chatAndSpeak`.
2. `@cf/meta/llama-3.1-8b-instruct` deprecated (AiError 5028) → naya model.
3. Workers AI binding ka response `{choices:[{message:{content}}]}` (purana `{response}` nahi) → dono handle.
4. Pages deployment plain JSON body se 400 (8000096) → multipart FormData me manifest string.
5. Asset hash me ext `.html` (dot ke saath) — bina dot ke galat hash banta hai.

## 10. Verification (jo chalaya)
- Chromium (puppeteer): page load — JS error 0; quick button click → `OPTIONS` + `POST /chat` request gaya
  (sandbox network block → "chat error" + fallback speak) ✓
- Supabase probe → `/chat` 200 → reply: "Namaste, main theek hu, dhanyavad! Aap kaise ho?" ✓
- Page live: https://seetal-device.pages.dev/avatar.html (text me chat checkbox dikhta hai) ✓
- Deployment stage: success ✓

## 11. Kya sudhar sakta hai (ideas)
- **Memory**: abhi har message independent; Worker D1 me chat log hoti hai par prompt me
  purani baatein nahi jaati → last N messages bhejo.
- **Voice quality**: browser TTS phone ke hisaab se alag (Android/iOS) → koi neural TTS API
  (jaise Sarvam) add kar sakte hain.
- **Avatar animation**: abhi sirf pulse; bolte waqt lips/scale waveform se jod sakte hain
  (Web Audio AnalyserNode se volume nikaal kar orb scale karo).
- **Auth**: `/chat` public hai (rate limited) — key wala mode bhi ho sakta hai.
- **Wake word**: "SEETAL" bole to sunna shuru (abhi button dabana padta hai).
- **Image**: abhi GitHub raw se; Pages asset me daal sakte hain (bada file upload).
- **Hindi voice**: agar phone me `hi-IN` voice nahi hai to English voice Hindi text padhti hai —
  check karo.
