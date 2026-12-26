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
