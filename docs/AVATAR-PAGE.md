# Avatar page — phone par bolti hui tasvir (27 Dec 2026)

URL: https://seetal-device.pages.dev/avatar.html (same Cloudflare Pages project `seetal-device`)
File: web/avatar.html

## Kya karta hai
- Glowing orb (CSS animation) — bolte waqt pulse, sunte waqt glow.
- **Awaaz**: browser ka `speechSynthesis` (koi server, koi key nahi). Hindi voice (`hi-IN`) select hoti hai.
- **Mic**: `SpeechRecognition` / `webkitSpeechRecognition` (Chrome/Edge, HTTPS) → transcript → speak.
- Quick lines (Namaste Swag / Kaise ho? / Ye kaise chalta hai?), voice picker, status pill, log.
- Sach: ye **live streaming nahi** — har baar button dabao tab bolti hai.

## Deploy (Cloudflare Pages direct upload)
- asset hash = sha256(base64(content) + ".html").hex[:32]  (ext me dot hota hai!)
- upload-token -> check-missing -> upload -> upsert-hashes
- **deployment = multipart/form-data** (FormData): manifest = JSON **string** field + branch field.
  (JSON body ya manifest as Blob -> HTTP 400 code 8000096 "manifest field was expected")
- manifest: {"/index.html": e8c66d..., "/device-connect.html": e8c66d..., "/avatar.html": 270df17...}
- deployment id c7bd7794-4ae7-469b-864d-8d32e3ec5fdd -> live
- Verified: web_get_contents -> title "SEETAL — Avatar (awaaz)" ✓

## Chat se joda (27 Dec 2026)
- Worker me naya **POST /chat** route (public, rate-limited 60/min/IP):
  body `{message}` -> Workers AI `@cf/meta/llama-3.3-70b-instruct-fp8-fast` -> `{reply}`.
  Har chat D1 `notes` me kind="chat" ke saath log hota hai.
- AI binding: worker metadata me `{type: "ai", name: "AI"}`.
- **Bug 1:** `@cf/meta/llama-3.1-8b-instruct` deprecated (AiError 5028) -> naya model use karo
  (list: GET /accounts/{id}/ai/models/search?task=Text Generation, name field).
- **Bug 2:** AI binding ka response shape `{choices:[{message:{content}}]}` ho sakta hai
  (purana `{response}` nahi) -> dono handle karo.
- Page: "SEETAL se chat karke jawab lo" checkbox (default ON) -> fetch POST /chat -> reply speak.
  Fail ho to jo bola wahi dohra deti hai (fallback).
- Verified: probe5 -> /chat 200 -> reply "Namaste, main theek hu, dhanyavad! Aap kaise ho?"
- Deploy: avatar hash 1d6b84977ed429c0f10754a2ea0b365e -> deployment 1010a035.

## SEETAL ki image (27 Dec 2026)
- `web/seetal-avatar.png` (512x512, ~89 KB) — PIL se banayi: glowing cyan silhouette
  (head + neck + shoulders + soft hair glow + rings + vignette). Workers AI image-gen MCP me blocked tha.
- Page me: `<img id="orb" class="orb" src="https://raw.githubusercontent.com/.../web/seetal-avatar.png">`
  (GitHub raw se serve — Pages asset upload me 89KB PNG inline karna bhaari tha).
- CSS: img.orb { object-fit:cover } + wahi breathe/speak animation.
- Deploy: avatar.html hash 7a8d4c6942aad429c8defcd4dcfe95c6 -> deployment 58576b8b -> success.
