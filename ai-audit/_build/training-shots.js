// Screenshots of every step of the main audit, for rep training in Sales Ops (the Training course and Marcus's audit practice).
// Run from the repo root: ai-audit/_build/tests/serve.sh node ai-audit/_build/training-shots.js
// Writes ai-audit/training/NN.jpg and ai-audit/training/steps.json. The audit-training workflow runs it on every change
// to the main audit, so the training always shows the audit as it is now. Uses a demo business, so no scan is spent.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const OUT = path.join(__dirname, '..', 'training'), DEMO = process.env.DEMO || 'hello-smooth';
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch();
  const c = await b.newContext({ viewport: { width: 1600, height: 900 }, deviceScaleFactor: 1 });
  const p = await c.newPage(); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://localhost:9314/ai-audit/?b=' + DEMO); await p.waitForTimeout(4000);
  const steps = []; let last = '';
  const grab = async () => p.evaluate(() => {
    const t = s => (document.querySelector(s)?.innerText || '').replace(/\s+/g, ' ').trim();
    return { chapter: t('.chap .on').replace(/^\d+\s*/, ''), id: location.hash.slice(1), title: t('#stage .ttl') || t('#stage .rt') || t('#stage h1') || t('#stage h2'), sig: document.body.innerText.replace(/\s+/g, ' ').slice(0, 400) };
  });
  for (let i = 0; i < 60; i++) {
    await p.keyboard.press('ArrowRight'); await p.waitForTimeout(i < 2 ? 9000 : 1800);
    const g = await grab();
    if (g.sig === last) break;
    last = g.sig;
    const n = String(steps.length + 1).padStart(2, '0');
    await p.screenshot({ path: path.join(OUT, n + '.jpg'), type: 'jpeg', quality: 78 });
    const inCh = steps.filter(s => s.id === g.id).length;
    steps.push({ n: steps.length + 1, id: g.id, chapter: g.chapter, step: inCh + 1, title: g.title, img: n + '.jpg' });
  }
  await b.close();
  if (errs.length) { console.error('page errors:', errs.slice(0, 3)); process.exit(1); }
  if (steps.length < 8) { console.error('only', steps.length, 'steps captured'); process.exit(1); }
  for (const f of fs.readdirSync(OUT)) if (/^\d+\.jpg$/.test(f) && !steps.some(s => s.img === f)) fs.unlinkSync(path.join(OUT, f));
  // The version changes only when the steps (names and order) change, not on every re-shoot.
  const version = crypto.createHash('sha256').update(JSON.stringify(steps.map(s => [s.id, s.step, s.title]))).digest('hex').slice(0, 12);
  fs.writeFileSync(path.join(OUT, 'steps.json'), JSON.stringify({ version, demo: DEMO, url: 'https://audit.localairegistry.com/ai-audit/?b=' + DEMO, steps }, null, 1) + '\n');
  console.log('ok', steps.length, 'steps, version', version);
})();
