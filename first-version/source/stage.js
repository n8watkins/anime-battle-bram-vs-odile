/* Draws any moment of the film: shot, finishing pass, then captions, move names and cards on top. */
(() => {
const cv = document.getElementById('c'), c = cv.getContext('2d', { willReadFrequently: false }), S = Object.fromEntries(META.shots.map(s => [s.n, s]));
const says = s => { const need = s.line.map(l => Math.max(.7, l[1].split(' ').length / 2.6)); if (!need.length) return []; if (s.line_at) return s.line.map((l, i) => [s.line_at[i], Math.min(s.d, s.line_at[i] + need[i] + .25, (s.line_at[i + 1] ?? 1e9) - .06), ...l]); const gap = .15, total = need.reduce((a, b) => a + b) + gap * (need.length - 1); let at = Math.max(.12, Math.min(s.d * .22, s.d - total - .1)); return s.line.map((l, i) => { const r = [at, Math.min(s.d, at + need[i] + .12), ...l]; at += need[i] + gap; return r; }); };
const title = (t, at, out) => { const u = (t - at) / .28, go = R.clamp((t - out) / .14); if (u < 0 || go >= 1) return; const z = 1 + 1.6 * (1 - R.out(R.clamp(u), 3)), words = ['WRONG', 'ISLAND']; c.save(); c.translate(360, 300 - 90 * go * go); c.rotate(-.045); c.scale(z, z); c.globalAlpha = R.clamp(u * 2.5) * (1 - go); words.forEach((w, k) => { const y = k * 150 - 60; R.text(c, w, 9, y + 11, 168, { color: '#d8432b', stroke: '#17110e', w: 26, weight: 900 }); R.text(c, w, 0, y, 168, { color: '#fff0cb', stroke: '#17110e', w: 16, weight: 900 }); }); c.restore(); };
const CARD = .5, endCard = (t, at) => { const u = R.clamp((t - at) / .16); if (u <= 0) return; const z = 1 + .5 * (1 - R.out(u, 3)); c.save(); c.globalAlpha = u; c.translate(340, 664); c.scale(z, z); R.text(c, 'CHAT', 0, 0, 108, { color: '#fff0cb', stroke: '#17110e', w: 22, weight: 900 }); R.text(c, 'DECIDES', 0, 91, 108, { color: '#ffb02e', stroke: '#17110e', w: 22, weight: 900 }); R.text(c, 'TYPE 1, 2, 3 OR 4', 0, 154, 46, { color: '#ffffff', stroke: '#17110e', w: 14, weight: 900 }); c.restore(); };
/* the parts of the screen the phone apps cover with their own buttons and text: nothing that matters goes there */
const guides = () => { c.save(); c.fillStyle = 'rgba(255,0,90,.22)'; c.fillRect(0, 0, 720, 179); c.fillRect(0, 832, 720, 448); c.fillRect(620, 179, 100, 653); c.restore(); };
window.has = n => !!R.shots[n];
window.frame = (n, t, { scale = 1, clean = false, guide = false } = {}) => {
  const s = S[n], sh = R.shots[n]; if (cv.width !== 720 * scale) { cv.width = 720 * scale; cv.height = 1280 * scale; } R.base = scale; c.setTransform(scale, 0, 0, scale, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; c.filter = 'none'; c.clearRect(0, 0, 720, 1280); R.resetLight();
  if (!sh) { R.fill(c, n % 2 ? '#22263e' : '#2c324e'); R.text(c, `${n}`, 360, 560, 150); R.text(c, s.name, 360, 690, 44); }
  else { c.save(); sh.draw(c, t, s.d); c.restore(); c.setTransform(scale, 0, 0, scale, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = 'source-over'; if (sh.finish !== false) R.finish(c, sh.finish || R.finishes[s.style] || {}); if (sh.over) { c.save(); sh.over(c, t, s.d); c.restore(); } }
  if (guide) guides(); if (clean) return; if (s.move && sh?.move !== false) { const mv = sh?.move || {}, a = mv.at ?? s.move_at ?? .3, d = mv.d ?? Math.min(1.6, s.d - a - .1), who = mv.who || s.move_who; if (who && t >= a && t < a + d) R.move(c, who, s.move, (t - a) / d); }
  if (s.card && n === 4) title(t, sh?.titleAt ?? 2.35, sh?.titleOut ?? 3.2); if (s.card && n === 30) endCard(t, CARD);
  for (const [a, b, who, text] of says(s)) if (t >= a && t < Math.min(n === 30 ? CARD : b, sh?.capEnd ?? 1e9)) R.caption(c, who, text, sh?.capY);
};
window.jpg = (n, t, o = {}) => { window.frame(n, t, o); return cv.toDataURL('image/jpeg', o.q || .93).slice(23); };
window.key = n => { const k = R.shots[n]?.key; return k ?? S[n].picture_at ?? S[n].d * .6; };
})();
