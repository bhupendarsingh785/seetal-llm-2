# Avatar — spec audit (paste-1-35, 499 lines) + jo fix hua (27 Dec 2026)

Spec: "SEETAL NATURAL HUMAN-LIKE VOICE & CONVERSATIONAL AVATAR" — 12 phases.
Ye doc: spec me kya galat/possible nahi, hamare code me kya gap tha, kya theek hua,
aur kya abhi bhi baaki hai (PASS / PARTIAL / NOT TESTED).

## 1. Spec me jo galat ya is setup me possible nahi
- "Existing conversation history" / "D1 conversation storage" — **pehle nahi tha**:
  /chat har message ko akela bhejta tha (koi history nahi), D1 me sirf log hota tha (kind=chat).
  Ab history add ho gayi (localStorage → request body → Worker messages).
- "Why SEETAL repeats the microphone button requirement" — sahi: mic button hi tha (koi
  continuous listening nahi). Ab "sunte raho" checkbox (jawab ke baad mic auto-on).
- "Why it hears its own speaker output" — hamare page me mic sirf button se chalta hai aur
  bolne ke waqt listening band rehti hai. Ab mic dabate hi `speechSynthesis.cancel()` (barge-in).
- "Why the Hindi voice changes across devices" — **sach hai**: browser TTS voice device/browser
  par depend karta hai. Kokoro/Piper jaise model se hi fix hoga (model + hosting chahiye) →
  abhi NOT TESTED.
- "Why responses are short" — sahi: system prompt "2-4 line" + `max_tokens: 220`.
  Ab adaptive prompt + `max_tokens: 500`.
- "Why emotional speech is missing" — browser `speechSynthesis` me emotion control nahi →
  NOT IMPLEMENTED (spec khud kehta hai: jhooth mat bolo).
- "Why avatar animation is disconnected from speech" — partly connected: orb par
  `speaking` class lagti hai (pulse animation). Lip sync nahi.
- "Silero VAD / WebRTC VAD", "wake-word SEETAL", "echoCancellation constraints",
  "full-duplex", "streaming TTS", "latency/WER metrics" — abhi implement nahi.
- Spec ka "do not delete working functions / do not duplicate" — follow kiya (koi module nahi hata).

## 2. Is turn me kya theek hua
| Fix | Kahan | Status |
|---|---|---|
| Conversation history (last 8 msgs, localStorage, 12 tak save) | avatar.html + Worker | **PASS** — probe6: reply me "Swag" aaya |
| Adaptive system prompt (2-4 line hata) + max_tokens 500 | Worker /chat | **PASS** — jawab lamba aaya |
| History validation (sirf user/assistant roles, 800 char cap) | Worker | **PASS** |
| Barge-in: mic dabate hi bolna band (`speechSynthesis.cancel()`) | avatar.html | **PASS** (code; phone par test baaki) |
| "sunte raho" continuous listening toggle (onend → mic auto) | avatar.html | **PARTIAL** — code hai, phone par test nahi |
| "Naya chat" (history clear) | avatar.html | **PASS** |
| D1 chat log meta me hist count | Worker | **PASS** |
| Worker /chat test | probe6 → 200, reply me history ka naam | **PASS** |
| Page load + click test (Chromium) | JS error 0, POST body me history [] | **PASS** |

## 3. Abhi bhi baaki (honest)
- VAD (Silero/WebRTC), wake-word "SEETAL" — **NOT IMPLEMENTED**
- Echo cancellation constraints (getUserMedia constraints) — **NOT IMPLEMENTED**
  (SpeechRecognition khud mic leta hai — constraints dena alag rasta hai)
- Lip sync / viseme, emotion-based face — **NOT IMPLEMENTED**
- Neural TTS (Kokoro/Piper) — **NOT TESTED** (model + hosting chahiye)
- Phone par asli test (mic permission, speaker echo, Bluetooth) — **NOT TESTED**
  (sandbox me mic/voice nahi)
- Metrics: latency, WER, time-to-first-audio — **NOT TESTED**

## 4. Deploy
- Worker `seetal-api`: /chat ab {message, history} leta hai (max_tokens 500, naya prompt).
- Page: avatar.html hash `8d6b6c23ea2f2c54b6cf56adacb4abf2` → deployment `1af2271d` → success.
- Live: https://seetal-device.pages.dev/avatar.html

## VAD / continuous listening (27 Dec 2026) — add
Page me naya: checkbox **"VAD continuous listening — bolo, apne aap sunegi (echo cancel on)"** (`#vadon`).
Kaam kaise karta hai (alag `<script>` block):
- `getUserMedia({audio: {echoCancellation: true, noiseSuppression: true, autoGainControl: true}})`
- `AudioContext` + `AnalyserNode` (fftSize 512) → har 60ms RMS
- `VAD_THRESH = 0.02` · `SPEECH_MS = 250` · `SILENCE_MS = 900`
- rms > thresh 250ms → speech → `SpeechRecognition` start (lang hi-IN, continuous)
- silence 900ms → recognition stop; final result → `window.__chatAndSpeak(t)`
- SEETAL bol rahi ho (`speechSynthesis.speaking`) → VAD ignore (apni awaaz nahi sunta)
- checkbox off → tracks stop, AudioContext close, state idle
- Main script se expose: `window.__log`, `__setState`, `__chatAndSpeak`, `__speak`
- **Verified (Chromium + fake media device)**: checkbox on → state "VAD sun raha hai",
  log "VAD on — bolo, apne aap sunegi"; off → "VAD off"; JS error 0 ✓
- **NOT TESTED**: asli phone mic par threshold tuning (0.02 shor wale kamre me badalna padega),
  barge-in while speaking, Bluetooth/headphone echo.
- Deploy: avatar hash 142442b9 → deployment 27b84f0d → success.

## Barge-in + lip sync (27 Dec 2026) — add
- **Barge-in** (VAD script): jab SEETAL bol rahi ho aur rms > `BARGE_THRESH = 0.05`
  lagataar `BARGE_MS = 350ms` → `speechSynthesis.cancel()` → log "barge-in — bolna band"
  → turant recognition start. (Normal VAD threshold 0.02 se zyada — echo se bachne ke liye.)
- **Lip sync**: `<div id="mouth">` orb ke neeche (34x8 px, cyan glow).
  - `u.onboundary` (word boundary event) → mouth scale 0.45–1.0
  - boundary event na aaye to fallback: har 110ms random scale (0.35–1.0)
  - `u.onstart` → mouth dikhta hai; `u.onend`/`u.onerror` → chhup jaata hai
- Verified (Chromium): page load error 0 · mouth element hai (opacity 0) ·
  `__speak()` call par error nahi · VAD on/off chal raha hai
- Deploy: avatar hash f96dd4fc → deployment c93e0a66 → success
- NOT TESTED: asli phone par boundary events, barge-in echo, threshold tuning

## Phone par VAD test kaise karun (steps)
1. Phone me **Chrome/Edge** kholo: https://seetal-device.pages.dev/avatar.html (HTTPS hai ✓)
2. Mic permission **Allow** karo (prompt aayega)
3. "**VAD continuous listening**" checkbox ON karo → status pill "VAD sun raha hai",
   log "VAD on — bolo, apne aap sunegi" dikhna chahiye
4. Bolo (2–3 shabd), phir ~1 sec chup raho → text box me text, phir jawab
5. **Threshold tuning** (file me ek line): shor wale kamre me baar-baar trigger ho to
   `VAD_THRESH = 0.02` → `0.04`; awaaz na pakde to `0.01`
6. **Barge-in test**: jawab chalte waqt tez bolo → bolna band + log "barge-in — bolna band"
7. Apni awaaz se trigger ho (echo) → headphone lagao ya `BARGE_THRESH` badhao
8. Tab background me mat chhodo — Android Chrome background me mic band kar deta hai
   (spec ne bhi ye limitation kahi hai)
