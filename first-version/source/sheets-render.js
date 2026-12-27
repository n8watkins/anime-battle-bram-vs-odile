/* Reference sheets (1800 x 1200, no text).
   node sheets-render.js                       all seven -> ../sheets/*.jpg
   node sheets-render.js wherry pip            only these
   node sheets-render.js wherry --crop 1000,0,800,700 --z 1.5 --out /tmp/x.jpg     look closely at one part (sheet pixels, zoomed) */
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const a = process.argv.slice(2), opt = k => { const i = a.indexOf('--' + k); return i < 0 ? null : a[i + 1]; }, names = []; for (let i = 0; i < a.length; i++) { if (a[i].startsWith('--')) i++; else names.push(a[i]); }
(async () => {
  const b = await chromium.launch({ args: ['--disable-gpu', '--force-color-profile=srgb'] }), p = await b.newPage(); p.on('pageerror', e => { console.log('PAGE ERROR', e.message, (e.stack || '').split('\n').slice(1, 4).join(' ')); process.exitCode = 1; });
  await p.goto('file://' + path.join(__dirname, 'sheets.html')); const out = path.join(__dirname, '..', 'sheets'); fs.mkdirSync(out, { recursive: true });
  for (const n of names.length ? names : ['wherry', 'tamsin', 'unlit', 'weapons', 'pip', 'bo', 'vigil']) {
    try { const crop = opt('crop')?.split(',').map(Number), t = Date.now(), im = await p.evaluate(([n, crop, z]) => window.sheet(n, crop, z), [n, crop, +(opt('z') || 1)]), f = opt('out') || path.join(out, n + '.jpg'); fs.writeFileSync(f, Buffer.from(im, 'base64')); console.log('wrote', f, Date.now() - t, 'ms'); }
    catch (e) { console.log(n, 'FAILED', e.message.split('\n').slice(0, 5).join(' | ')); process.exitCode = 1; } }
  await b.close();
})();
