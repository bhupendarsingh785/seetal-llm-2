#!/usr/bin/env node
// device_check.js — web/device-connect.html ko Chromium me test karo (real getUserMedia).
//   node scripts/device_check.js
// 1) fake camera/mic + auto-allow -> Connect -> Connected, video stream live, Disconnect -> stopped
// 2) permission deny -> "Permission denied"
const puppeteer = require('puppeteer-core');
const http = require('http');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const PAGE = path.join(ROOT, 'web', 'device-connect.html');
const CANDIDATES = [process.env.CHROME_PATH, '/usr/local/bin/chromium',
  '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/google-chrome',
  '/usr/bin/google-chrome-stable'].filter(Boolean);
const EXE = CANDIDATES.find(p => fs.existsSync(p)) || CANDIDATES[0];

function startServer() {
  return new Promise(resolve => {
    const srv = http.createServer((req, res) => {
      const body = fs.readFileSync(PAGE);
      res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(body);
    });
    srv.listen(0, '127.0.0.1', () => resolve(srv));
  });
}

async function state(page) {
  return await page.evaluate(() => ({
    cam: document.getElementById('status-camera').dataset.state,
    mic: document.getElementById('status-mic').dataset.state,
    camText: document.getElementById('status-camera').textContent,
    micText: document.getElementById('status-mic').textContent,
    conn: document.getElementById('conn-state').textContent,
    videoHidden: document.getElementById('preview').hidden,
    hasStream: !!document.getElementById('preview').srcObject,
    log: [...document.querySelectorAll('#log li')].map(li => li.textContent),
  }));
}

async function waitState(page, kind, want, ms = 8000) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    const s = await state(page);
    if (s[kind] === want) return s;
    await new Promise(r => setTimeout(r, 100));
  }
  throw new Error(`timeout: ${kind} != ${want}; abhi: ${JSON.stringify(await state(page))}`);
}

(async () => {
  const fails = [];
  const ok = (cond, msg) => { if (!cond) fails.push(msg); };
  const srv = await startServer();
  const origin = `http://127.0.0.1:${srv.address().port}`;

  // ---- 1) allow path (fake camera + mic) ----
  const browser = await puppeteer.launch({
    executablePath: EXE, headless: 'new',
    args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
           '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
           '--autoplay-policy=no-user-gesture-required'],
  });
  try {
    const page = await browser.newPage();
    const errs = [];
    const liveReqs = [];
    page.on('pageerror', e => errs.push(String(e.message)));
    page.on('console', m => { if (m.type() === 'error' && !m.text().includes('Failed to load resource')) errs.push('console: ' + m.text()); });
    page.on('request', r => { if (r.url().includes('/live-frame')) liveReqs.push(r.url()); });
    await page.setViewport({ width: 390, height: 844 });
    await page.goto(origin + '/device-connect.html', { waitUntil: 'domcontentloaded' });

    let s = await state(page);
    ok(s.cam === 'prompt' && s.mic === 'prompt', 'initial state prompt nahi: ' + JSON.stringify(s));
    ok(s.camText.includes('Permission required'), 'initial label galat: ' + s.camText);

    await page.click('#btn-connect');
    await waitState(page, 'cam', 'connected');
    await waitState(page, 'mic', 'connected');
    s = await state(page);                 // dono connect ke baad ka fresh state
    ok(s.hasStream, 'video.srcObject null hai');
    ok(s.videoHidden === false, 'video hidden hai connected ke baad');
    ok(s.log.indexOf('Camera connected') < s.log.indexOf('Microphone connected'),
       'order galat (camera pehle hona chahiye)');
    ok(s.conn.includes('Camera + Microphone connected'), 'conn-state: ' + s.conn);

    const live = await page.evaluate(() => {
      const st = window.__seetal.streams;
      return {
        v: st.camera && st.camera.getVideoTracks().map(t => t.readyState),
        a: st.mic && st.mic.getAudioTracks().map(t => t.readyState),
        camState: window.__seetal.state.camera,
      };
    });
    ok(live.v && live.v[0] === 'live', 'video track live nahi: ' + JSON.stringify(live));
    ok(live.a && live.a[0] === 'live', 'audio track live nahi: ' + JSON.stringify(live));

    // ---- live capture ----
    const frame = await page.evaluate(() => window.__seetal.grabFrame());
    ok(typeof frame === 'string' && frame.startsWith('data:image/jpeg'), 'grabFrame data URL nahi: ' + String(frame).slice(0, 40));
    await page.click('#btn-live');
    await new Promise(r => setTimeout(r, 2500));
    const liveState = await page.evaluate(() => ({
      on: window.__seetal.live.on, sent: window.__seetal.live.sent,
      err: window.__seetal.live.err,
      text: document.getElementById('live-state').textContent,
    }));
    ok(liveState.on === true, 'live.on true nahi: ' + JSON.stringify(liveState));
    ok(liveReqs.length >= 1, 'live-frame request nahi gaya');
    ok(liveState.text.indexOf('Live: ON') === 0, 'live-state text: ' + liveState.text);

    await page.click('#btn-disconnect');
    const liveAfter = await page.evaluate(() => window.__seetal.live.on);
    ok(liveAfter === false, 'disconnect ke baad live.on true hai');
    s = await state(page);
    ok(s.cam === 'disconnected' && s.mic === 'disconnected', 'disconnect ke baad: ' + JSON.stringify(s));
    ok(!s.hasStream, 'disconnect ke baad bhi stream hai');
    const stopped = await page.evaluate(() => window.__seetal.streams.camera === null &&
      window.__seetal.streams.mic === null);
    ok(stopped, 'streams null nahi hue');
    ok(errs.length === 0, 'page errors: ' + JSON.stringify(errs));
  } finally {
    await browser.close();
  }

  // ---- 2) deny path (koi permission nahi) ----
  const browser2 = await puppeteer.launch({
    executablePath: EXE, headless: 'new',
    args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage',
           '--use-fake-device-for-media-stream'],
  });
  try {
    const page = await browser2.newPage();
    await browser2.defaultBrowserContext().overridePermissions(origin, []);
    await page.goto(origin + '/device-connect.html', { waitUntil: 'domcontentloaded' });
    await page.click('#btn-camera');
    const s = await waitState(page, 'cam', 'denied', 8000);
    ok(s.camText.includes('Permission denied'), 'deny label galat: ' + s.camText);
  } finally {
    await browser2.close();
  }

  srv.close();
  if (fails.length) {
    console.log('FAILS: ' + fails.length);
    fails.forEach(f => console.log(' - ' + f));
    process.exit(1);
  }
  console.log('FAILS: 0');
  console.log('device_check OK — connect/disconnect/deny sab pass');
})().catch(e => { console.error('ERROR', e); process.exit(1); });
