// YouTube thumbnail (1280x720) for the long Arab-world video.
// usage: node thumb-arab.mjs episodes/arab-1.json out/arab-1_thumb.png
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const [epFile = 'episodes/arab-1.json', out = 'out/arab-1_thumb.png'] = process.argv.slice(2);
const ep = JSON.parse(fs.readFileSync(path.resolve(ROOT, epFile), 'utf8'));
const nm = p => path.join(ROOT, 'node_modules', p);
const font = f => fs.readFileSync(nm(`@fontsource/cairo/files/${f}`)).toString('base64');
const globe = fs.readFileSync(path.join(ROOT, 'logos/G.png')).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-arabic-900-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-latin-900-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF,U+2000-206F;}
html,body{margin:0;width:1280px;height:720px;overflow:hidden;background:#04102a}
canvas{position:absolute;left:0;top:0}
.t{position:absolute;left:0;right:0;top:18px;direction:rtl;display:flex;justify-content:center;align-items:center;gap:26px;font-family:Cairo,"Noto Color Emoji";font-weight:900;color:#fff}
.a{font-size:100px;line-height:1;text-shadow:0 8px 30px rgba(0,0,0,.8),0 0 40px rgba(255,200,80,.35)}
.b{display:inline-block;font-size:78px;line-height:1.15;padding:0 30px 10px;border-radius:22px;background:linear-gradient(90deg,#ffd200,#ff8a00);color:#111;transform:rotate(-2deg);box-shadow:0 12px 30px rgba(0,0,0,.5)}
.c{position:absolute;right:40px;top:450px;direction:rtl;font-family:Cairo,'Noto Color Emoji';font-weight:900;font-size:50px;color:#ffe08a;text-shadow:0 6px 20px rgba(0,0,0,.9)}
.flags{position:absolute;left:30px;bottom:24px;right:30px;display:flex;flex-wrap:wrap;gap:6px 8px;justify-content:center;font-family:"Noto Color Emoji";font-size:38px;filter:drop-shadow(0 4px 8px rgba(0,0,0,.6))}
.logo{position:absolute;left:24px;bottom:78px;display:flex;align-items:center;filter:drop-shadow(0 4px 10px rgba(0,0,0,.6))}
.logo img{width:74px;height:74px;z-index:2}
.logo div{margin-left:-20px;padding:0 20px 4px 30px;border-radius:30px;background:linear-gradient(#ffd86b,#f59e0b);font:900 30px Cairo;color:#0b1530;direction:rtl}
</style></head><body><canvas id="c" width="1280" height="720"></canvas>
<div class="t"><div class="a">22 دولة عربية</div><div class="b">في 4 دقايق ⏱️</div></div><div class="c">مين الأكبر؟<br>مين الأقدم؟ 👀</div>
<div class="logo"><img src="data:image/png;base64,${globe}"><div>Geo عربي</div></div>
<div class="flags">${ep.countries.map(c => `<span>${c.flag}</span>`).join('')}</div></body></html>`;
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
await p.setContent(html);
await p.addScriptTag({ path: nm('d3/dist/d3.min.js') });
await p.addScriptTag({ path: nm('topojson-client/dist/topojson-client.min.js') });
await p.evaluate(([topo, ids, also]) => {
  const W = 1280, H = 720, ctx = document.getElementById('c').getContext('2d');
  const cs = topojson.feature(topo, topo.objects.countries).features;
  const arab = { type: 'FeatureCollection', features: cs.filter(f => (f.id != null && ids.includes(+f.id)) || also.includes(f.properties.name)) };
  const P = d3.geoMercator().fitExtent([[30, 175], [1000, 640]], arab), path = d3.geoPath(P, ctx);
  let g = ctx.createRadialGradient(380, 360, 50, 380, 360, 900); g.addColorStop(0, '#0f3d7a'); g.addColorStop(1, '#030b1f');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.beginPath(); path({ type: 'FeatureCollection', features: cs }); ctx.fillStyle = '#25364b'; ctx.fill(); ctx.strokeStyle = 'rgba(170,200,230,.25)'; ctx.stroke();
  ctx.save(); ctx.shadowColor = '#ffcc55'; ctx.shadowBlur = 60; ctx.beginPath(); path(arab);
  g = ctx.createLinearGradient(0, 0, 900, 700); g.addColorStop(0, '#ffe796'); g.addColorStop(1, '#f39a1a'); ctx.fillStyle = g; ctx.fill(); ctx.restore();
  ctx.beginPath(); path(arab); ctx.strokeStyle = 'rgba(120,60,0,.55)'; ctx.lineWidth = 1.4; ctx.stroke();
  // darken right side for the text
  g = ctx.createLinearGradient(0, 0, 0, 200); g.addColorStop(0, 'rgba(3,8,24,.85)'); g.addColorStop(1, 'rgba(3,8,24,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  g = ctx.createLinearGradient(0, 560, 0, 720); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.7)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}, [JSON.parse(fs.readFileSync(nm('world-atlas/countries-50m.json'), 'utf8')), ep.countries.map(c => +c.id), ep.countries.flatMap(c => c.also || [])]);
await p.evaluate(async () => { await document.fonts.load('900 40px Cairo', 'أب'); await document.fonts.ready; });
await p.screenshot({ path: path.resolve(ROOT, out) });
await b.close();
console.log(out);
