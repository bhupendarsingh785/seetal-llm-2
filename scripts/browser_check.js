#!/usr/bin/env node
// browser_check.js — SEETAL-LLM dashboard ko Chromium me kai tarike se test karo.
//   node scripts/browser_check.js
// Checks: desktop + mobile viewport, JS off, no external network, DOM, overflow,
//         title/lang, screenshot. Exit 1 agar koi fail ho.
const puppeteer = require('puppeteer-core');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const PAGE = 'file://' + path.join(ROOT, 'docs', 'dashboard.html');
const CANDIDATES = [process.env.CHROME_PATH, '/usr/local/bin/chromium',
  '/usr/bin/chromium', '/usr/bin/chromium-browser', '/usr/bin/google-chrome',
  '/usr/bin/google-chrome-stable'].filter(Boolean);
const EXE = CANDIDATES.find(p => fs.existsSync(p)) || CANDIDATES[0];
const SHOT = path.join(ROOT, 'reports', 'browser-check.png');

async function checkViewport(browser, name, width, height) {
  const page = await browser.newPage();
  const errs = [];
  const extReq = [];
  page.on('pageerror', e => errs.push(String(e.message)));
  page.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  page.on('request', r => { if (!r.url().startsWith('file://')) extReq.push(r.url()); });
  await page.setViewport({ width, height });
  await page.goto(PAGE, { waitUntil: 'domcontentloaded' });
  const dom = await page.evaluate(() => ({
    h1: document.querySelectorAll('h1').length,
    h2: document.querySelectorAll('h2').length,
    tables: document.querySelectorAll('table').length,
    rows: document.querySelectorAll('tr').length,
    text: document.body.innerText.length,
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    title: document.title,
    lang: document.documentElement.lang,
  }));
  await page.close();
  return { name, width, height, errs, extReq, dom };
}

(async () => {
  const browser = await puppeteer.launch({
    executablePath: EXE, headless: 'new',
    args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'],
  });
  const fails = [];
  const out = {};

  out.desktop = await checkViewport(browser, 'desktop', 1280, 800);
  out.mobile = await checkViewport(browser, 'mobile', 390, 844);

  // JS off — static content readable?
  const pageNoJs = await browser.newPage();
  await pageNoJs.setJavaScriptEnabled(false);
  await pageNoJs.goto(PAGE, { waitUntil: 'domcontentloaded' });
  out.nojs = await pageNoJs.evaluate(() => ({
    text: document.body.innerText.length,
    tables: document.querySelectorAll('table').length,
  }));
  await pageNoJs.close();

  // screenshot (desktop)
  const pageShot = await browser.newPage();
  await pageShot.setViewport({ width: 1280, height: 800 });
  await pageShot.goto(PAGE, { waitUntil: 'domcontentloaded' });
  fs.mkdirSync(path.dirname(SHOT), { recursive: true });
  await pageShot.screenshot({ path: SHOT });
  await pageShot.close();
  out.screenshot = fs.statSync(SHOT).size;

  await browser.close();

  for (const v of [out.desktop, out.mobile]) {
    if (v.errs.length) fails.push(`${v.name}: ${v.errs.length} page errors`);
    if (v.extReq.length) fails.push(`${v.name}: external requests ${v.extReq.slice(0, 3)}`);
    if (v.dom.h1 !== 1) fails.push(`${v.name}: h1=${v.dom.h1}`);
    if (v.dom.tables < 2) fails.push(`${v.name}: tables=${v.dom.tables}`);
    if (v.dom.text < 400) fails.push(`${v.name}: text too short (${v.dom.text})`);
    if (v.dom.overflow > 2) fails.push(`${v.name}: horizontal overflow ${v.dom.overflow}px`);
    if (!v.dom.title) fails.push(`${v.name}: no title`);
    if (!v.dom.lang) fails.push(`${v.name}: no lang`);
  }
  if (out.nojs.text < 400) fails.push(`nojs: text too short (${out.nojs.text})`);
  if (out.nojs.tables < 2) fails.push(`nojs: tables=${out.nojs.tables}`);
  if (out.screenshot < 5000) fails.push(`screenshot too small (${out.screenshot} bytes)`);

  fs.writeFileSync(path.join(ROOT, 'reports', 'browser-check.json'),
                   JSON.stringify({ ok: fails.length === 0, fails, ...out }, null, 1));

  console.log('desktop:', JSON.stringify(out.desktop.dom));
  console.log('mobile :', JSON.stringify(out.mobile.dom));
  console.log('nojs   :', JSON.stringify(out.nojs), '| screenshot', out.screenshot, 'bytes');
  console.log('FAILS:', fails.length);
  fails.forEach(f => console.log('  -', f));
  process.exit(fails.length ? 1 : 0);
})();
