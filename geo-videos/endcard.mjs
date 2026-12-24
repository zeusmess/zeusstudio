// End card appended to every video: "هتلاقينا برضه على" + YouTube / TikTok / Instagram handles.
// usage: node endcard.mjs -> logos/endcard_h.png (1920x1080), logos/endcard_v.png (1080x1920)
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const nm = p => path.join(ROOT, 'node_modules', p);
const font = f => fs.readFileSync(nm(`@fontsource/cairo/files/${f}`)).toString('base64');
const logo = fs.readFileSync(path.join(ROOT, 'logos/A.png')).toString('base64');
const HANDLES = { yt: '@geo_arabic1', tt: '@geo.arabic1', ig: '@geo.arabic1' };
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-arabic-900-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-latin-900-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF;}
@font-face{font-family:Cairo;font-weight:800;src:url(data:font/woff2;base64,${font('cairo-latin-800-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF;}
html,body{margin:0}</style></head><body><canvas id=c></canvas><img id=logo src="data:image/png;base64,${logo}"></body></html>`;

const draw = (W, H, HANDLES) => {
  const c = document.getElementById('c'); c.width = W; c.height = H; const x = c.getContext('2d');
  const V = H > W, u = V ? W / 1080 : H / 1080;
  const g = x.createRadialGradient(W / 2, H * .4, 40, W / 2, H / 2, Math.max(W, H) * .75);
  g.addColorStop(0, '#16306e'); g.addColorStop(.6, '#0b1838'); g.addColorStop(1, '#050a1c'); x.fillStyle = g; x.fillRect(0, 0, W, H);
  let s = 5; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 180; i++) { x.globalAlpha = .12 + r() * .5; x.fillStyle = '#fff'; x.beginPath(); x.arc(r() * W, r() * H, r() * 2.2 + .4, 0, 7); x.fill(); }
  x.globalAlpha = 1;
  const L = document.getElementById('logo');
  const ls = V ? 520 * u : 400 * u, lx = V ? W / 2 : W * .27, ly = V ? 470 * u : H / 2;
  x.save(); x.beginPath(); x.arc(lx, ly, ls / 2, 0, 7); x.clip(); x.drawImage(L, lx - ls / 2, ly - ls / 2, ls, ls); x.restore();
  x.strokeStyle = 'rgba(255,216,107,.8)'; x.lineWidth = 5 * u; x.beginPath(); x.arc(lx, ly, ls / 2, 0, 7); x.stroke();
  const txt = (t, X, Y, size, col, w = 900, align = 'center', dir = 'rtl') => { x.font = `${w} ${size}px Cairo`; x.textAlign = align; x.textBaseline = 'middle'; x.direction = dir; x.fillStyle = col; x.fillText(t, X, Y); };
  const cx = V ? W / 2 : W * .66;
  let y = V ? 900 * u : 250 * u;
  txt('هتلاقينا برضه على', cx, y, 92 * u, '#ffd86b'); y += (V ? 150 : 160) * u;
  const icon = (k, X, Y, S) => {
    x.save(); x.translate(X, Y);
    if (k === 'yt') { x.fillStyle = '#ff0033'; x.beginPath(); x.roundRect(-S / 2, -S * .36, S, S * .72, S * .2); x.fill(); x.fillStyle = '#fff'; x.beginPath(); x.moveTo(-S * .12, -S * .18); x.lineTo(S * .2, 0); x.lineTo(-S * .12, S * .18); x.closePath(); x.fill(); }
    if (k === 'ig') { const gg = x.createLinearGradient(-S / 2, S / 2, S / 2, -S / 2); gg.addColorStop(0, '#feda75'); gg.addColorStop(.35, '#fa7e1e'); gg.addColorStop(.6, '#d62976'); gg.addColorStop(1, '#4f5bd5');
      x.fillStyle = gg; x.beginPath(); x.roundRect(-S / 2, -S / 2, S, S, S * .28); x.fill(); x.strokeStyle = '#fff'; x.lineWidth = S * .08;
      x.beginPath(); x.roundRect(-S * .3, -S * .3, S * .6, S * .6, S * .17); x.stroke(); x.beginPath(); x.arc(0, 0, S * .14, 0, 7); x.stroke(); x.fillStyle = '#fff'; x.beginPath(); x.arc(S * .19, -S * .19, S * .04, 0, 7); x.fill(); }
    if (k === 'tt') { x.fillStyle = '#000'; x.beginPath(); x.roundRect(-S / 2, -S / 2, S, S, S * .24); x.fill();
      const note = (dx, dy, col) => { x.save(); x.translate(dx, dy); x.strokeStyle = col; x.lineWidth = S * .1; x.lineCap = 'round'; x.beginPath(); x.moveTo(S * .05, -S * .28); x.lineTo(S * .05, S * .12); x.stroke();
        x.beginPath(); x.arc(-S * .07, S * .12, S * .12, 0, 7); x.stroke(); x.beginPath(); x.moveTo(S * .05, -S * .28); x.quadraticCurveTo(S * .1, -S * .12, S * .26, -S * .1); x.stroke(); x.restore(); };
      note(-S * .025, S * .02, '#25f4ee'); note(S * .025, -S * .02, '#fe2c55'); note(0, 0, '#fff'); }
    x.restore();
  };
  const rows = [['yt', 'يوتيوب', HANDLES.yt], ['tt', 'تيك توك', HANDLES.tt], ['ig', 'إنستجرام', HANDLES.ig]];
  const rw = (V ? 900 : 1000) * u, rh = 170 * u;
  for (const [k, name, h] of rows) {
    x.save(); x.fillStyle = 'rgba(8,14,32,.85)'; x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 30 * u; x.beginPath(); x.roundRect(cx - rw / 2, y - rh / 2, rw, rh, rh / 2); x.fill(); x.restore();
    const bg = x.createLinearGradient(cx - rw / 2, 0, cx + rw / 2, 0); bg.addColorStop(0, '#ffd86b'); bg.addColorStop(1, '#f59e0b'); x.strokeStyle = bg; x.lineWidth = 4 * u; x.beginPath(); x.roundRect(cx - rw / 2, y - rh / 2, rw, rh, rh / 2); x.stroke();
    icon(k, cx + rw / 2 - 100 * u, y, 104 * u);
    txt(name, cx + rw / 2 - 180 * u, y, 60 * u, '#ffffff', 900, 'right');
    txt(h, cx - rw / 2 + 60 * u, y + 4 * u, 62 * u, '#ffd86b', 800, 'left', 'ltr');
    y += (V ? 215 : 225) * u;
  }
};

const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1920, height: 1920 } });
await p.setContent(html);
await p.evaluate(async () => { await document.fonts.load('900 100px Cairo', 'هتلاقينا Geo'); await document.fonts.load('800 100px Cairo', '@geo'); await document.getElementById('logo').decode(); });
for (const [n, W, H] of [['h', 1920, 1080], ['v', 1080, 1920]]) {
  await p.evaluate(([fn, W, H, HD]) => eval(fn)(W, H, HD), [`(${draw})`, W, H, HANDLES]);
  await (await p.$('canvas')).screenshot({ path: path.join(ROOT, `logos/endcard_${n}.png`) });
}
await b.close(); console.log('ok');
