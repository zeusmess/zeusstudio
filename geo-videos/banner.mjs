// YouTube channel banner (cover) for Geo عربي: 2560x1440 PNG.
// Everything that must be readable sits inside YouTube's safe area (1546x423, centred),
// which is the only part shown on every device; the rest is decoration seen on TV/desktop.
// usage: node banner.mjs            -> logos/banner.png
//        node banner.mjs --guides   -> logos/banner_guides.png (safe-area outlines, for checking)
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const nm = p => path.join(ROOT, 'node_modules', p);
const font = f => fs.readFileSync(nm(`@fontsource/cairo/files/${f}`)).toString('base64');
const guides = process.argv.includes('--guides');
const W = 2560, H = 1440;

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-arabic-900-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-latin-900-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF;}
@font-face{font-family:Cairo;font-weight:700;src:url(data:font/woff2;base64,${font('cairo-arabic-700-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
@font-face{font-family:Cairo;font-weight:700;src:url(data:font/woff2;base64,${font('cairo-latin-700-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF;}
html,body{margin:0}</style></head><body><canvas id=c width=${W} height=${H}></canvas></body></html>`;

const draw = (LAND, guides) => {
  const c = document.getElementById('c'), x = c.getContext('2d');
  const W = c.width, H = c.height, CX = W / 2, CY = H / 2;
  const NAVY0 = '#060b1f', NAVY1 = '#13245a', GOLD0 = '#ffd86b', GOLD1 = '#f59e0b';
  const land = topojson.feature(LAND, LAND.objects.land);
  const grad = (y0, y1, a, b) => { const g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, a); g.addColorStop(1, b); return g; };
  const text = (s, X, Y, size, fill, { dir = 'rtl', w = 900, align = 'center', shadow = true } = {}) => {
    x.font = `${w} ${size}px Cairo`; x.direction = dir; x.textAlign = align; x.textBaseline = 'middle';
    if (shadow) { x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = size * .14; x.shadowOffsetY = size * .05; }
    x.fillStyle = fill; x.fillText(s, X, Y);
    x.shadowColor = 'transparent'; x.shadowBlur = 0; x.shadowOffsetY = 0;
    return x.measureText(s).width;
  };

  // background
  const bg = x.createRadialGradient(CX, CY, 80, CX, CY, W * .62);
  bg.addColorStop(0, NAVY1); bg.addColorStop(1, NAVY0);
  x.fillStyle = bg; x.fillRect(0, 0, W, H);
  let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 260; i++) { x.globalAlpha = .12 + r() * .45; x.fillStyle = '#fff'; x.beginPath(); x.arc(r() * W, r() * H, r() * 2.6 + .6, 0, 7); x.fill(); }
  x.globalAlpha = 1;

  // faint world map across the whole banner
  const flat = d3.geoEquirectangular().fitExtent([[-60, 60], [W + 60, H + 140]], { type: 'Sphere' });
  const fp = d3.geoPath(flat, x);
  x.beginPath(); fp(d3.geoGraticule10()); x.strokeStyle = 'rgba(120,180,255,.07)'; x.lineWidth = 1.5; x.stroke();
  x.beginPath(); fp(land); x.fillStyle = 'rgba(90,200,150,.10)'; x.fill(); x.strokeStyle = 'rgba(140,230,190,.18)'; x.lineWidth = 2; x.stroke();

  // gold dashed "routes" from Cairo to far places (decoration)
  const cairo = [31.24, 30.04];
  const dests = [[-74, 40.7], [139.7, 35.7], [151.2, -33.9], [-46.6, -23.5], [-0.1, 51.5], [18.4, -33.9]];
  x.setLineDash([10, 14]); x.lineCap = 'round';
  for (const d of dests) {
    x.beginPath(); fp({ type: 'LineString', coordinates: [cairo, d] });
    x.strokeStyle = 'rgba(255,216,107,.35)'; x.lineWidth = 3.5; x.stroke();
    const [px, py] = flat(d); x.setLineDash([]);
    x.beginPath(); x.arc(px, py, 7, 0, 7); x.fillStyle = 'rgba(255,216,107,.7)'; x.fill(); x.setLineDash([10, 14]);
  }
  x.setLineDash([]);
  const [cx0, cy0] = flat(cairo);
  x.beginPath(); x.arc(cx0, cy0, 11, 0, 7); x.fillStyle = GOLD0; x.fill();

  // darken the band behind the safe area so the text reads cleanly
  const band = x.createLinearGradient(0, CY - 330, 0, CY + 330);
  band.addColorStop(0, 'rgba(6,11,31,0)'); band.addColorStop(.25, 'rgba(6,11,31,.72)');
  band.addColorStop(.75, 'rgba(6,11,31,.72)'); band.addColorStop(1, 'rgba(6,11,31,0)');
  x.fillStyle = band; x.fillRect(0, CY - 330, W, 660);

  // globe (same look as the page logo), right side of the safe area
  const globe = (gx, gy, R, rot) => {
    const pr = d3.geoOrthographic().rotate(rot).translate([gx, gy]).scale(R).clipAngle(90);
    const p = d3.geoPath(pr, x);
    x.save(); x.shadowColor = 'rgba(80,190,255,.6)'; x.shadowBlur = R * .35;
    const og = x.createRadialGradient(gx - R * .35, gy - R * .4, R * .1, gx, gy, R);
    og.addColorStop(0, '#3fa2ff'); og.addColorStop(.6, '#1554c4'); og.addColorStop(1, '#0a2a6e');
    x.beginPath(); x.arc(gx, gy, R, 0, 7); x.fillStyle = og; x.fill(); x.restore();
    x.beginPath(); p(d3.geoGraticule10()); x.strokeStyle = 'rgba(255,255,255,.14)'; x.lineWidth = R * .007; x.stroke();
    x.beginPath(); p(land); x.fillStyle = grad(gy - R, gy + R, '#6ee7a8', '#15a35a'); x.fill();
    x.strokeStyle = 'rgba(255,255,255,.35)'; x.lineWidth = R * .007; x.stroke();
    const sh = x.createRadialGradient(gx - R * .4, gy - R * .45, R * .2, gx, gy, R * 1.02);
    sh.addColorStop(0, 'rgba(255,255,255,.18)'); sh.addColorStop(.55, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(0,0,30,.45)');
    x.beginPath(); x.arc(gx, gy, R, 0, 7); x.fillStyle = sh; x.fill();
    x.lineWidth = R * .03; x.strokeStyle = 'rgba(140,220,255,.9)'; x.stroke();
  };
  const GX = 1838, GY = CY + 5, GR = 160;
  // orbit ring behind + in front of the globe
  const ring = (front) => {
    x.save(); x.translate(GX, GY); x.rotate(-.32);
    x.beginPath(); x.ellipse(0, 0, GR * 1.3, GR * .38, 0, front ? 0 : Math.PI, front ? Math.PI : Math.PI * 2);
    x.strokeStyle = GOLD0; x.lineWidth = 9; x.lineCap = 'round'; x.stroke(); x.restore();
  };
  ring(false); globe(GX, GY, GR, [-38, -24]); ring(true);

  // text block, right-aligned against the globe (Arabic reads right to left)
  const RX = 1580;
  // title: "Geo" white + "عربي" on a gold pill
  x.font = '900 125px Cairo';
  const pillTxt = 'عربي'; const pw = x.measureText(pillTxt).width + 70, ph = 145, py = CY - 112;
  x.save(); x.shadowColor = 'rgba(0,0,0,.5)'; x.shadowBlur = 30; x.shadowOffsetY = 10;
  x.beginPath(); x.roundRect(RX - pw, py - ph / 2, pw, ph, ph / 2); x.fillStyle = grad(py - ph / 2, py + ph / 2, GOLD0, GOLD1); x.fill(); x.restore();
  x.lineWidth = 6; x.strokeStyle = 'rgba(255,255,255,.55)'; x.stroke();
  text(pillTxt, RX - pw / 2, py + 6, 112, '#0b1530', { shadow: false });
  text('Geo', RX - pw - 24, py + 3, 128, '#ffffff', { dir: 'ltr', align: 'right' });

  // tagline
  text('جغرافيا بالعربي في أقل من دقيقة', RX, CY + 28, 66, '#ffffff', { align: 'right', w: 900 });
  // schedule line
  const sy = CY + 125;
  const sTxt = 'فيديو جديد كل يوم الساعة 7 بالليل';
  x.font = '700 44px Cairo'; x.direction = 'rtl';
  const sw = x.measureText(sTxt).width + 100;
  x.beginPath(); x.roundRect(RX - sw, sy - 37, sw, 74, 37);
  x.fillStyle = 'rgba(255,216,107,.12)'; x.fill(); x.lineWidth = 3; x.strokeStyle = 'rgba(255,216,107,.7)'; x.stroke();
  // little bell-ish dot
  x.beginPath(); x.arc(RX - 36, sy, 11, 0, 7); x.fillStyle = GOLD0; x.fill();
  text(sTxt, RX - 62, sy + 3, 44, GOLD0, { align: 'right', w: 700, shadow: false });

  if (guides) {
    x.lineWidth = 4; x.setLineDash([16, 12]);
    x.strokeStyle = '#ff3b3b'; x.strokeRect(CX - 773, CY - 211.5, 1546, 423);   // all devices
    x.strokeStyle = '#ffae00'; x.strokeRect(CX - 1235, CY - 211.5, 2470, 423);  // desktop max
    x.strokeStyle = '#3bff6b'; x.strokeRect(CX - 1007, CY - 211.5, 2014, 423);  // tablet
    x.setLineDash([]);
  }
};

const LAND = JSON.parse(fs.readFileSync(nm('world-atlas/land-110m.json'), 'utf8'));
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: W, height: H } });
await p.setContent(html);
await p.addScriptTag({ path: nm('d3/dist/d3.min.js') });
await p.addScriptTag({ path: nm('topojson-client/dist/topojson-client.min.js') });
await p.evaluate(() => Promise.all([document.fonts.load('900 100px Cairo', 'Geo عربي'), document.fonts.load('700 100px Cairo', 'Geo عربي')]));
await p.evaluate(([fn, L, g]) => { eval(fn)(L, g); }, [`(${draw})`, LAND, guides]);
const outFile = path.join(ROOT, 'logos', guides ? 'banner_guides.png' : 'banner.png');
await (await p.$('canvas')).screenshot({ path: outFile });
await b.close();
console.log('ok', outFile);
