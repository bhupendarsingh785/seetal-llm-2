const puppeteer = require('/tmp/sllm2/node_modules/puppeteer-core');
(async () => {
  const b = await puppeteer.launch({
    executablePath: '/usr/local/bin/chromium',
    args: ['--no-sandbox', '--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream',
           '--use-file-for-fake-audio-capture=/scratch/work/fake_vad.wav', '--autoplay-policy=no-user-gesture-required']
  });
  const p = await b.newPage();
  await p.evaluateOnNewDocument(() => {
    window.__recStarts = 0; window.__recStops = 0;
    class FakeRec { start() { window.__recStarts++; if (this.onstart) this.onstart(); } stop() { window.__recStops++; if (this.onend) this.onend(); } }
    window.SpeechRecognition = FakeRec; window.webkitSpeechRecognition = FakeRec;
  });
  const errs = []; p.on('pageerror', e => errs.push(String(e)));
  await p.goto('file://../web/avatar.html', {waitUntil: 'load'});
  await p.evaluate(() => { const v = document.getElementById('vadon'); v.checked = true; v.dispatchEvent(new Event('change')); });
  const seen = [];
  for (let i = 0; i < 20; i++) {
    await new Promise(r => setTimeout(r, 500));
    seen.push(await p.evaluate(() => window.__recStarts + '/' + window.__recStops + ' ' + document.getElementById('state').dataset.state));
  }
  console.log(JSON.stringify({seen: [...new Set(seen)], recStarts: await p.evaluate(() => window.__recStarts), recStops: await p.evaluate(() => window.__recStops), errs: errs.slice(0,3)}));
  await b.close();
})();
