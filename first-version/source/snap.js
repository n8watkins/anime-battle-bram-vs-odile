// node snap.js page.html out.png [width height] : screenshot a local page and print any script error
const { chromium } = require('playwright'); const path = require('path');
(async () => { const [, , page, out, w = 1440, h = 1280] = process.argv; const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  p.on('pageerror', e => console.log('PAGE ERROR', e.message)); p.on('console', m => m.type() === 'error' && console.log('CONSOLE', m.text())); await p.goto('file://' + path.resolve(page)); await p.waitForTimeout(150); await p.screenshot({ path: out }); await b.close(); console.log('ok', out); })();
