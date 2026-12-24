// Instagram profile picture for the page (Geo عربي), in the night/gold look of the long videos.
// usage: node profile.mjs   -> logos/profile.png (1080x1080) 
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const nm = p => path.join(ROOT, 'node_modules', p);
const font = f => fs.readFileSync(nm(`@fontsource/cairo/files/${f}`)).toString('base64');
const out = path.join(ROOT, 'logos');
const ep = JSON.parse(fs.readFileSync(path.join(ROOT, 'episodes/arab-1.json'), 'utf8'));
const IDS = ep.countries.map(c => +c.id);

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-arabic-900-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-latin-900-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF;}
html,body{margin:0;background:#000}</style></head><body><canvas id=c width=1080 height=1080></canvas></body></html>`;

const draw = (W, IDS) => {
  const c = document.getElementById('c'), x = c.getContext('2d');
  const S = 1080, C = S / 2;
  const geoms = W.objects.countries.geometries;
  const land = topojson.merge(W, geoms);
  // the Arab world as ONE outline (no borders drawn inside it)
  const arab = topojson.merge(W, geoms.filter(g => IDS.includes(+g.id) || g.properties.name === 'W. Sahara'));
  // background: deep navy with a soft blue glow and stars
  const bg = x.createRadialGradient(C, C * .9, 30, C, C, S * .72);
  bg.addColorStop(0, '#16306e'); bg.addColorStop(.55, '#0b1838'); bg.addColorStop(1, '#050a1c');
  x.fillStyle = bg; x.fillRect(0, 0, S, S);
  let s = 11; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 160; i++) { const a = .15 + r() * .6, px = r() * S, py = r() * S, pr = r() * 2.2 + .4;
    x.globalAlpha = a; x.fillStyle = '#fff'; x.beginPath(); x.arc(px, py, pr, 0, 7); x.fill(); }
  x.globalAlpha = 1;

  const cx = C, cy = 465, R = 345;
  const pr = d3.geoOrthographic().rotate([-22, -24]).translate([cx, cy]).scale(R).clipAngle(90);
  const p = d3.geoPath(pr, x);
  // atmosphere halo
  const halo = x.createRadialGradient(cx, cy, R * .9, cx, cy, R * 1.32);
  halo.addColorStop(0, 'rgba(90,160,255,.55)'); halo.addColorStop(1, 'rgba(90,160,255,0)');
  x.fillStyle = halo; x.beginPath(); x.arc(cx, cy, R * 1.32, 0, 7); x.fill();
  // ocean
  const og = x.createRadialGradient(cx - R * .35, cy - R * .4, R * .1, cx, cy, R);
  og.addColorStop(0, '#2f6fd6'); og.addColorStop(.6, '#123f93'); og.addColorStop(1, '#081f55');
  x.beginPath(); x.arc(cx, cy, R, 0, 7); x.fillStyle = og; x.fill();
  x.beginPath(); p(d3.geoGraticule10()); x.strokeStyle = 'rgba(255,255,255,.08)'; x.lineWidth = 2; x.stroke();
  // land (slate) then the Arab world in glowing gold, as one shape (no inner borders)
  x.beginPath(); p(land); x.fillStyle = '#3a4d68'; x.fill(); x.strokeStyle = 'rgba(255,255,255,.25)'; x.lineWidth = 1.5; x.stroke();
  const gg = x.createLinearGradient(0, cy - R * .6, 0, cy + R * .3); gg.addColorStop(0, '#ffe08a'); gg.addColorStop(1, '#f5a623');
  x.save(); x.shadowColor = 'rgba(255,200,80,1)'; x.shadowBlur = 45;
  x.beginPath(); p(arab); x.fillStyle = gg; x.fill(); x.fill(); x.restore();
  x.beginPath(); p(arab); x.strokeStyle = 'rgba(255,245,210,.9)'; x.lineWidth = 2.5; x.lineJoin = 'round'; x.stroke();
  // shading + gold rim
  const sh = x.createRadialGradient(cx - R * .4, cy - R * .45, R * .2, cx, cy, R * 1.02);
  sh.addColorStop(0, 'rgba(255,255,255,.2)'); sh.addColorStop(.55, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(0,0,30,.5)');
  x.beginPath(); x.arc(cx, cy, R, 0, 7); x.fillStyle = sh; x.fill();
  const rg = x.createLinearGradient(cx - R, cy - R, cx + R, cy + R); rg.addColorStop(0, '#ffe08a'); rg.addColorStop(1, '#e08a10');
  x.save(); x.shadowColor = 'rgba(255,190,60,.8)'; x.shadowBlur = 25; x.lineWidth = 12; x.strokeStyle = rg;
  x.beginPath(); x.arc(cx, cy, R + 14, 0, 7); x.stroke(); x.restore();

  // name pill
  const w = 640, h = 190, y = 840;
  x.save(); x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 40; x.shadowOffsetY = 14;
  const pg = x.createLinearGradient(0, y - h / 2, 0, y + h / 2); pg.addColorStop(0, '#ffdf7e'); pg.addColorStop(1, '#f39c12');
  x.beginPath(); x.roundRect(C - w / 2, y - h / 2, w, h, h / 2); x.fillStyle = pg; x.fill(); x.restore();
  x.lineWidth = 7; x.strokeStyle = 'rgba(255,255,255,.7)'; x.beginPath(); x.roundRect(C - w / 2, y - h / 2, w, h, h / 2); x.stroke();
  x.font = '900 132px Cairo'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.direction = 'rtl';
  x.fillStyle = '#0a1636'; x.fillText('Geo عربي', C, y + 8);
};

const W = JSON.parse(fs.readFileSync(nm('world-atlas/countries-50m.json'), 'utf8'));
const b = await chromium.launch();
const pg = await b.newPage({ viewport: { width: 1080, height: 1080 } });
await pg.setContent(html);
await pg.addScriptTag({ path: nm('d3/dist/d3.min.js') });
await pg.addScriptTag({ path: nm('topojson-client/dist/topojson-client.min.js') });
await pg.evaluate(() => document.fonts.load('900 100px Cairo', 'Geo عربي'));
await pg.evaluate(([fn, W, IDS]) => { eval(fn)(W, IDS); }, [`(${draw})`, W, IDS]);
await (await pg.$('canvas')).screenshot({ path: path.join(out, 'profile.png') });
await b.close();
console.log('ok');
