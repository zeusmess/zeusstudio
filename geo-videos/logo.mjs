// Draws the page logo options (Geo عربي) as 1024x1024 PNGs + a comparison sheet.
// usage: node logo.mjs            -> logos/A.png B.png C.png, logos/sheet.png
//        node logo.mjs A          -> only option A (also logos/A_mark.png: transparent, for the video corner)
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const nm = p => path.join(ROOT, 'node_modules', p);
const font = f => fs.readFileSync(nm(`@fontsource/cairo/files/${f}`)).toString('base64');
const only = process.argv[2];
const out = path.join(ROOT, 'logos');
fs.mkdirSync(out, { recursive: true });

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-arabic-900-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-latin-900-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF;}
@font-face{font-family:Cairo;font-weight:800;src:url(data:font/woff2;base64,${font('cairo-arabic-800-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
html,body{margin:0;background:transparent}</style></head><body><canvas id=c width=1024 height=1024></canvas></body></html>`;

const draw = (opt, LAND, transparent) => {
  const c = document.getElementById('c'), x = c.getContext('2d');
  const S = 1024, C = S / 2;
  x.clearRect(0, 0, S, S);
  const NAVY0 = '#060b1f', NAVY1 = '#13245a', GOLD0 = '#ffd86b', GOLD1 = '#f59e0b';
  const land = topojson.feature(LAND, LAND.objects.land);
  const grad = (y0, y1, a, b) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, a); g.addColorStop(1, b); return g; };
  const globe = (cx, cy, r, rot = [-38, -24]) => {
    const pr = d3.geoOrthographic().rotate(rot).translate([cx, cy]).scale(r).clipAngle(90);
    const p = d3.geoPath(pr, x);
    // glow
    x.save(); x.shadowColor = 'rgba(80,190,255,.55)'; x.shadowBlur = r * .28;
    const og = x.createRadialGradient(cx - r * .35, cy - r * .4, r * .1, cx, cy, r);
    og.addColorStop(0, '#3fa2ff'); og.addColorStop(.6, '#1554c4'); og.addColorStop(1, '#0a2a6e');
    x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fillStyle = og; x.fill(); x.restore();
    x.beginPath(); p(d3.geoGraticule10()); x.strokeStyle = 'rgba(255,255,255,.13)'; x.lineWidth = r * .006; x.stroke();
    x.beginPath(); p(land); x.fillStyle = grad(cy - r, cy + r, '#6ee7a8', '#15a35a'); x.fill();
    x.strokeStyle = 'rgba(255,255,255,.35)'; x.lineWidth = r * .006; x.stroke();
    // centered on the Arab world; no country highlight (avoids drawing disputed borders)
    // shading + rim
    const sh = x.createRadialGradient(cx - r * .4, cy - r * .45, r * .2, cx, cy, r * 1.02);
    sh.addColorStop(0, 'rgba(255,255,255,.18)'); sh.addColorStop(.55, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(0,0,30,.45)');
    x.beginPath(); x.arc(cx, cy, r, 0, 7); x.fillStyle = sh; x.fill();
    x.lineWidth = r * .03; x.strokeStyle = 'rgba(140,220,255,.9)'; x.stroke();
  };
  const bg = (round) => {
    if (transparent) return;
    const g = x.createRadialGradient(C, C * .8, 40, C, C, S * .75); g.addColorStop(0, NAVY1); g.addColorStop(1, NAVY0);
    x.fillStyle = g;
    if (round) { x.beginPath(); x.roundRect(0, 0, S, S, 220); x.fill(); } else x.fillRect(0, 0, S, S);
    // faint stars
    let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 70; i++) { x.globalAlpha = .15 + r() * .4; x.fillStyle = '#fff'; x.beginPath(); x.arc(r() * S, r() * S, r() * 2.2 + .5, 0, 7); x.fill(); }
    x.globalAlpha = 1;
  };
  const text = (s, X, Y, size, fill, { dir = 'ltr', w = 900, stroke, shadow = true } = {}) => {
    x.font = `${w} ${size}px Cairo`; x.direction = dir; x.textAlign = 'center'; x.textBaseline = 'middle';
    if (shadow) { x.shadowColor = 'rgba(0,0,0,.55)'; x.shadowBlur = size * .12; x.shadowOffsetY = size * .04; }
    if (stroke) { x.lineJoin = 'round'; x.lineWidth = size * .12; x.strokeStyle = stroke; x.strokeText(s, X, Y); }
    x.fillStyle = fill; x.fillText(s, X, Y); x.shadowColor = 'transparent'; x.shadowBlur = 0; x.shadowOffsetY = 0;
  };

  if (opt === 'G') { globe(C, C, 470); return; } // globe alone (transparent), used in the video watermark
  if (opt === 'A') { // globe badge + gold ribbon
    bg(false);
    globe(C, C - 60, 330);
    const w = 640, h = 190, y = 760;
    x.save(); x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 40; x.shadowOffsetY = 12;
    x.beginPath(); x.roundRect(C - w / 2, y - h / 2, w, h, h / 2); x.fillStyle = grad(y - h / 2, y + h / 2, GOLD0, GOLD1); x.fill(); x.restore();
    x.lineWidth = 8; x.strokeStyle = 'rgba(255,255,255,.55)'; x.stroke();
    text('Geo عربي', C, y + 6, 128, '#0b1530', { dir: 'rtl', shadow: false });
  }
  if (opt === 'B') { // map pin with globe head
    bg(true);
    const cx = C, cy = 400, R = 250;
    x.save(); x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 50; x.shadowOffsetY = 18;
    x.beginPath(); x.arc(cx, cy, R + 34, Math.PI * .82, Math.PI * .18); x.lineTo(cx, cy + R + 230); x.closePath();
    x.fillStyle = grad(cy - R, cy + R + 230, GOLD0, GOLD1); x.fill(); x.restore();
    globe(cx, cy, R, [-30, -22]);
    text('Geo', 300, 880, 150, '#ffffff');
    text('عربي', 735, 875, 150, GOLD0, { dir: 'rtl' });
  }
  if (opt === 'C') { // wordmark: the "o" of Geo is the globe
    bg(false);
    x.save(); x.translate(0, 0);
    text('Ge', 395, 440, 330, '#ffffff');
    globe(735, 472, 128, [-40, -22]);
    // orbit ring
    x.save(); x.translate(735, 472); x.rotate(-.35); x.beginPath(); x.ellipse(0, 0, 200, 58, 0, Math.PI * 1.05, Math.PI * 1.95, true);
    x.strokeStyle = GOLD0; x.lineWidth = 12; x.lineCap = 'round'; x.stroke(); x.restore();
    x.restore();
    const w = 520, h = 170, y = 760;
    x.beginPath(); x.roundRect(C - w / 2, y - h / 2, w, h, 40); x.fillStyle = grad(y - h / 2, y + h / 2, GOLD0, GOLD1); x.fill();
    text('عربي', C, y + 4, 130, '#0b1530', { dir: 'rtl', shadow: false });
  }
};

const LAND = JSON.parse(fs.readFileSync(nm('world-atlas/land-110m.json'), 'utf8'));
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1024, height: 1024 } });
await p.setContent(html);
await p.addScriptTag({ path: nm('d3/dist/d3.min.js') });
await p.addScriptTag({ path: nm('topojson-client/dist/topojson-client.min.js') });
await p.evaluate(() => document.fonts.load('900 100px Cairo', 'Geo عربي'));
const opts = only ? [only] : ['A', 'B', 'C'];
for (const o of opts) {
  await p.evaluate(([fn, o, L]) => { eval(fn)(o, L, false); }, [`(${draw})`, o, LAND]);
  await (await p.$('canvas')).screenshot({ path: path.join(out, `${o}.png`), omitBackground: true });
  if (only) {
    await p.evaluate(([fn, o, L]) => { eval(fn)(o, L, true); }, [`(${draw})`, o, LAND]);
    await (await p.$('canvas')).screenshot({ path: path.join(out, `${o}_mark.png`), omitBackground: true });
  }
}
await b.close();
console.log('ok', opts.join(','));
