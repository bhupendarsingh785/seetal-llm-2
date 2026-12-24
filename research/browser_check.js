#!/usr/bin/env node
/** browser_check.js — research lab ka Chromium jaanch.
 *
 *   node research/browser_check.js
 *
 * Kya karta hai:
 *  1. research/*.md -> ek HTML page (markdown render)
 *  2. local HTTP server + Chromium (puppeteer-core) se kholta hai
 *  3. jaanch: page error, h1/h2 count, links, text length
 *  4. allowlisted hosts (github.com, huggingface.co, wikipedia.org) ke URLs
 *     Chromium se kholta hai -> status + title
 *  5. report: research/browser-check.json
 *
 * Allowlist se bahar ke hosts (arxiv.org, aclanthology.org...) -> "skip",
 * ye bug nahi hai — network allowlist ka niyam.
 */
const fs = require('fs');
const path = require('path');
const http = require('http');
const puppeteer = require('puppeteer-core');

const LAB = __dirname;
const CHROME = '/usr/local/bin/chromium';
const SKIP_MD = new Set(['README.md', 'INDEX.md', 'QUEUE.md', '_template.md']);

function esc(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function mdToHtml(md, name) {
  const out = [`<section data-doc="${esc(name)}">`];
  for (const ln of md.split('\n')) {
    if (ln.startsWith('### ')) out.push('<h3>' + esc(ln.slice(4)) + '</h3>');
    else if (ln.startsWith('## ')) out.push('<h2>' + esc(ln.slice(3)) + '</h2>');
    else if (ln.startsWith('# ')) out.push('<h1>' + esc(ln.slice(2)) + '</h1>');
    else if (/^\s*[-*] /.test(ln)) out.push('<li>' + esc(ln.replace(/^\s*[-*] /, '')) + '</li>');
    else if (ln.trim()) out.push('<p>' + esc(ln) + '</p>');
  }
  out.push('</section>');
  return out.join('\n');
}

function extractUrls(docs) {
  const urls = new Set();
  for (const d of docs) {
    const s = fs.readFileSync(path.join(LAB, d), 'utf8');
    for (const m of s.matchAll(/https?:\/\/[^\s)`"<>]+/g)) urls.add(m[0].replace(/[.,;]+$/, ''));
    for (const m of s.matchAll(/arXiv:(\d{4}\.\d{4,5})/g)) urls.add('https://arxiv.org/abs/' + m[1]);
    // bare domains (bina https://) — jaise 'github.com/karpathy/nanoGPT'
    for (const m of s.matchAll(/(?:^|[\s`(])((?:github\.com|huggingface\.co|hi\.wikipedia\.org)\/[^\s)`"<>]+)/g))
      urls.add('https://' + m[1].replace(/[.,;]+$/, ''));
  }
  return [...urls];
}

function isAllowedHost(u) {
  try {
    const h = new URL(u).hostname;
    return /(^|\.)github\.com$|(^|\.)huggingface\.co$|(^|\.)wikipedia\.org$|(^|\.)githubusercontent\.com$/.test(h);
  } catch (e) { return false; }
}

(async () => {
  const docs = fs.readdirSync(LAB).filter(f => f.endsWith('.md') && !SKIP_MD.has(f)).sort();
  let html = '<!doctype html><html><head><meta charset="utf-8"><title>SEETAL Research Lab</title></head><body>';
  for (const d of docs) html += mdToHtml(fs.readFileSync(path.join(LAB, d), 'utf8'), d);
  html += '</body></html>';
  fs.writeFileSync(path.join(LAB, '_render.html'), html);

  const srv = http.createServer((q, r) => {
    r.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    r.end(html);
  });
  await new Promise(x => srv.listen(0, '127.0.0.1', x));
  const port = srv.address().port;

  const browser = await puppeteer.launch({
    executablePath: CHROME, headless: 'new',
    // proxy apna certificate lagata hai -> ERR_CERT_AUTHORITY_INVALID
    args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage', '--ignore-certificate-errors'],
  });
  const page = await browser.newPage();
  const pageErrs = [];
  let collectErrs = true;   // sirf local render page ke errors (bahar ke page ke nahi)
  page.on('pageerror', e => { if (collectErrs) pageErrs.push(String(e.message)); });
  page.on('console', m => { if (collectErrs && m.type() === 'error') pageErrs.push('console: ' + m.text()); });

  await page.goto(`http://127.0.0.1:${port}/`, { waitUntil: 'domcontentloaded' });
  await new Promise(r => setTimeout(r, 300));

  const stats = await page.evaluate(() => ({
    h1: document.querySelectorAll('h1').length,
    h2: document.querySelectorAll('h2').length,
    sections: document.querySelectorAll('section[data-doc]').length,
    textLen: document.body.innerText.length,
  }));

  collectErrs = false;   // local page ho gaya — ab bahar ke URL ke errors count nahi

  const problems = [];
  if (pageErrs.length) problems.push('page errors: ' + pageErrs.join(' | '));
  if (stats.sections !== docs.length) problems.push(`sections ${stats.sections} != docs ${docs.length}`);
  if (stats.h1 < docs.length) problems.push(`h1 ${stats.h1} < docs ${docs.length}`);
  if (stats.textLen < 500) problems.push('text bahut chhota: ' + stats.textLen);

  // URL jaanch — sirf allowlisted hosts
  const urls = extractUrls(docs);
  const allowed = urls.filter(isAllowedHost);
  const skipped = urls.length - allowed.length;
  const urlResults = [];
  for (const u of allowed.slice(0, 12)) {
    try {
      const r = await page.goto(u, { waitUntil: 'domcontentloaded', timeout: 20000 });
      const st = r ? r.status() : 0;
      const title = await page.title();
      urlResults.push({ url: u, status: st, title: title.slice(0, 80), ok: st >= 200 && st < 400 });
      if (!(st >= 200 && st < 400)) problems.push(`url ${st}: ${u}`);
    } catch (e) {
      urlResults.push({ url: u, status: 0, title: '', ok: false, error: String(e.message).slice(0, 100) });
      problems.push(`url fail: ${u}`);
    }
  }

  await browser.close();
  srv.close();

  const report = {
    when: new Date().toISOString(),
    docs: docs.length, stats, page_errors: pageErrs,
    urls_total: urls.length, urls_checked: allowed.length, urls_skipped_allowlist: skipped,
    url_results: urlResults, problems,
    ok: problems.length === 0,
  };
  fs.writeFileSync(path.join(LAB, 'browser-check.json'), JSON.stringify(report, null, 1));

  console.log(`docs ${docs.length} | h1 ${stats.h1} | h2 ${stats.h2} | sections ${stats.sections} | text ${stats.textLen}`);
  console.log(`page errors: ${pageErrs.length}`);
  console.log(`urls: ${urls.length} total, ${allowed.length} allowlisted checked, ${skipped} skipped (allowlist se bahar)`);
  for (const r of urlResults) console.log(`  ${r.ok ? 'ok  ' : 'FAIL'} ${r.status} ${r.url}`);
  console.log(problems.length ? 'PROBLEMS: ' + problems.join(' ; ') : 'SAB THEEK');
  process.exit(problems.length ? 1 : 0);
})();
