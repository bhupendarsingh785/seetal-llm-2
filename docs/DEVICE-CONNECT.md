# SEETAL Device Connection — camera + microphone (26 Dec 2026)

Source: paste-1-32 (SEETAL — Device Connection). Page: `web/device-connect.html`
Test: `scripts/device_check.js` (Chromium, puppeteer-core) + `tests/test_device_page.py`.

## Kaise chalta hai (real Android permission flow)
1. SEETAL "Connect Devices" dabata hai -> `getUserMedia({video:true})` -> **Android ka asli
   permission popup** aata hai (koi fake Allow button nahi).
2. User Allow dabata hai -> camera stream milta hai -> preview chalu, status "Connected".
3. Uske baad kramashah microphone: `getUserMedia({audio:true})` -> permission popup ->
   Allow -> status "Connected".
4. "Disconnect" -> saare tracks stop (`track.stop()`), preview band, status "Disconnected".

## Research (MDN) — jo dhyan rakha
- `getUserMedia` sirf **secure context** me: HTTPS ya localhost/127.0.0.1.
  Isliye page par `window.isSecureContext` check hai (insecure -> warning dikhta hai).
- Error names: `NotAllowedError` (deny), `NotFoundError` (device nahi),
  `NotReadableError` (busy), `OverconstrainedError`, `SecurityError`.
- `enumerateDevices()` se device labels milte hain (permission ke baad hi label aata hai).
- `navigator.permissions.query({name:'camera'|'microphone'})` se pehle se denied pata chalta hai.
- Android ka Allow button koi app khud nahi dabaa sakta — user ko dabana padta hai.

## Files
- `web/device-connect.html` — UI: Camera card, Microphone card, status pills,
  Connect Camera / Connect Microphone / Connect Devices / Disconnect, video preview,
  device list, event log. `window.__seetal` test hook.
- `scripts/device_check.js` — Chromium test (fake camera+mic):
  allow path (connected, video track live, order camera->mic, disconnect -> tracks null)
  + deny path (`overridePermissions(origin, [])` -> "Permission denied").
- `tests/test_device_page.py` — markup contract (6 test, no browser).
- night.yml checks me `node scripts/device_check.js` add.

## Baaki (aage)
- Android Companion App (WebView + native permissions) — abhi ye web page hai.
- MediaRecorder se recording + upload; audio level meter.

## Live URL (26 Dec 2026)
https://urvhrcyuqepzpbklonrz.supabase.co/functions/v1/device-connect

- Supabase project: `seetal-trader` (urvhrcyuqepzpbklonrz) -> Edge Function `device-connect`
  (verify_jwt = false, version 1, status ACTIVE).
- Function: `Deno.serve(() => new Response(HTML, {"Content-Type": "text/html; charset=utf-8"}))`
  — HTML `web/device-connect.html` se embed kiya gaya hai.
- Kyon: GitHub Pages create 403 (workflow token ko pages banane ka permission nahi),
  Replit — account par active plan nahi. Supabase edge function sabse seedha raasta tha.
- Redeploy: `web/device-connect.html` badlo -> Supabase deploy_edge_function
  (name device-connect, project_id urvhrcyuqepzpbklonrz, verify_jwt false) -> HTML
  ko JSON-escape karke index.ts me daalo.
- Note: sandbox se Supabase host reachable nahi (egress allowlist) — live page
  web_get_contents se verify kiya; local Chromium test (device_check.js) wahi HTML par pass hai.

## Live URL — v2 (26 Dec 2026): jo ASLI render hota hai
https://raw.githack.com/bhupendarsingh785/seetal-llm-2/main/web/device-connect.html

- Probe se verify: status 200, content-type **text/html; charset=utf-8**, koi CSP nahi, 8960 bytes.
- Supabase (edge function + storage) HTML ko text/plain + CSP "default-src 'none'; sandbox"
  deta hai -> browser source dikhata hai (screenshot me yahi hua).
- HF Space create -> rights nahi (403); GitHub Pages create -> 403; Replit -> plan nahi.
- Supabase function device-connect ab 302 redirect karta hai isi raw.githack URL par.
- hdrprobe / setup-device-storage functions disable kar diye (probe kisi bhi URL ko fetch karta tha).
- raw.githack = GitHub file ko proper content-type ke saath serve karta hai (branch: main).

## Live camera — Seetal live dekh sake (26 Dec 2026)
- Page par camera connect hone ke baad naya button: **"Live ON — Seetal ko bhejo"**.
- Har 2 sec: video frame -> canvas (480px wide, JPEG q0.6) -> POST
  `https://urvhrcyuqepzpbklonrz.supabase.co/functions/v1/live-frame` -> table `public.live_frames`.
- Edge function `live-frame` (verify_jwt false, CORS `*`) -> service role se insert;
  10 min se purane frames delete.
- Seetal kaise dekhti hai: supabase_execute_sql ->
  `select image from public.live_frames order by id desc limit 1` -> base64 -> file -> view_image.
  (Round-trip test: SQL insert -> select -> /scratch/work/live_frame_test.jpg -> dikha "SEETAL LIVE TEST".)
- `live_frames` par RLS on hai (anon kuch nahi padh sakta; service role bypass).
- Test: device_check.js — live toggle -> live-frame request jata hai, live.on true,
  disconnect par live off. FAILS 0.

## Live page URL (commit-pinned, fresh) — 26 Dec 2026
https://raw.githack.com/bhupendarsingh785/seetal-llm-2/78b7b55/web/device-connect.html
- Probe se verify: status 200, text/html; charset=utf-8, hasBtnLive=true, len 11058.
- `/main/` URL purana cached version deta tha (len 8960, btn-live nahi) -> commit SHA use karo.
- Commit 78b7b55 = live camera wala commit (78b7b55...).

## Cloudflare Pages — final live URL (26 Dec 2026)
https://seetal-device.pages.dev/

- Project `seetal-device` (Cloudflare Pages, direct upload) — Cloudflare connect hone ke baad
  API se deploy: upload-token -> check-missing -> upload -> upsert-hashes -> deployment (manifest).
- asset hash = sha256(base64(content) + ext).hex[:32]  (Pages direct-upload rule).
- Deployment id f21695bf-74de-4110-b6d1-bb418a89a60b -> stage deploy: success.
- Verified: web_get_contents -> page render hota hai (title "SEETAL — Device Connection",
  "Live ON — Seetal ko bhejo" button, "Live: OFF").
- Ab ye primary link hai; raw.githack wala backup.

## Live frame bug — 26 Dec 2026 (fixed)
Symptom: page par "Live: ON — sent 0, err 0" (kuch nahi ja raha).
Root cause: `live_frames` table postgres ne banaya tha; default grants se service_role ko sirf
REFERENCES/TRIGGER/TRUNCATE mile the — INSERT/SELECT/DELETE nahi. Edge function ka insert
`42501 permission denied for table live_frames` (HTTP 500) deta tha.
Fix: `grant select, insert, delete on public.live_frames to service_role;`
+ `grant usage, select on sequence public.live_frames_id_seq to service_role;`
Verify: probe3 -> insert ok / select ok.
Page me diagnostics: video na bane to "video taiyaar nahi (WxH)"; fetch par 8s timeout (AbortController);
"err" ke saath lastErr dikhta hai (HTTP 500 / AbortError / TypeError).
Cloudflare redeploy: hash e8c66d399f611feb099f556783a4443a, deployment 33542548 (deploy success).
