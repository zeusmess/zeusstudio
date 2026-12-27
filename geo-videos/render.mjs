// Renders an episode to MP4.
// Usage:
//   node render.mjs episodes/cairo.json                 -> out/<slug>.mp4 (+ _no_music.mp4)
//   node render.mjs episodes/cairo.json --stills 1,5,9  -> out/stills/<slug>_<t>.png
//   options: --fps 60  --from 0 --to 34
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { geoDistance } from 'd3-geo';
import * as topo from 'topojson-client';

// Playwright is preinstalled globally (resolved through NODE_PATH); fall back to a local install.
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(`--${k}`); return i >= 0 ? args[i + 1] : d; };
const epFile = args.find(a => a.endsWith('.json')) || 'episodes/cairo.json';
const ep = JSON.parse(fs.readFileSync(path.resolve(ROOT, epFile), 'utf8'));
const fps = +opt('fps', ep.fps || 60);
const VW = ep.width || 1080, VH = ep.height || 1920;
const nm = p => path.join(ROOT, 'node_modules', p);
const readJSON = p => JSON.parse(fs.readFileSync(nm(p), 'utf8'));

const type = ep.type || 'antipode';
const CFG = { ...ep };
// 3D background: a Blender frame sequence (+ proj.json with screen positions of key 3D points per frame)
const BG3D = ep.bg3d ? { dir: path.resolve(ROOT, ep.bg3d), fps: 0 } : null;
// Optional time map (ep.timemap = [[videoT, storyT], ...], piecewise linear): stretches the story (3D background +
// overlay) so it follows a voiceover. Sound cues are written in story time and mapped back to video time.
const TM = ep.timemap || null;
const interp = (pts, x, a, b) => {
  if (x <= pts[0][a]) return pts[0][b] + (x - pts[0][a]);
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][a]) {
    const p0 = pts[i - 1], p1 = pts[i]; return p0[b] + (p1[b] - p0[b]) * (x - p0[a]) / (p1[a] - p0[a]);
  }
  const l = pts[pts.length - 1]; return l[b] + (x - l[a]);
};
const story = t => TM ? interp(TM, t, 0, 1) : t;
const video = t => TM ? interp(TM, t, 1, 0) : t;
if (BG3D) {
  const proj = JSON.parse(fs.readFileSync(path.join(BG3D.dir, 'proj.json'), 'utf8'));
  BG3D.fps = proj.fps; CFG.proj = proj;
  BG3D.last = Math.max(...Object.keys(proj.frames).map(Number));
}
if (type === 'antipode') {
  // ---- geography: antipode and nearest land (computed, not hand-typed) ----
  const anti = { lat: -ep.city.lat, lon: ep.city.lon > 0 ? ep.city.lon - 180 : ep.city.lon + 180 };
  const land10 = readJSON('world-atlas/land-10m.json');
  let best = Infinity;
  for (const f of topo.feature(land10, land10.objects.land).features) {
    const g = f.geometry, polys = g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
    for (const p of polys) for (const ring of p) for (const v of ring) { const d = geoDistance([anti.lon, anti.lat], v); if (d < best) best = d; }
  }
  anti.nearestKm = Math.round(best * 6371);
  console.log(`antipode ${anti.lat.toFixed(4)}, ${anti.lon.toFixed(4)} — nearest land ≈ ${anti.nearestKm} km`);
  CFG.anti = anti;
}

// ---- page ----
const font = (f) => fs.readFileSync(nm(`@fontsource/cairo/files/${f}`)).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Cairo;font-weight:700;src:url(data:font/woff2;base64,${font('cairo-arabic-700-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+0750-077F,U+0870-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200E,U+2010-2011,U+204F,U+2E41;}
@font-face{font-family:Cairo;font-weight:700;src:url(data:font/woff2;base64,${font('cairo-latin-700-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD;}
@font-face{font-family:Cairo;font-weight:800;src:url(data:font/woff2;base64,${font('cairo-arabic-800-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+0750-077F,U+0870-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200E,U+2010-2011,U+204F,U+2E41;}
@font-face{font-family:Cairo;font-weight:800;src:url(data:font/woff2;base64,${font('cairo-latin-800-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-arabic-900-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+0750-077F,U+0870-08FF,U+FB50-FDFF,U+FE70-FEFF,U+200C-200E,U+2010-2011,U+204F,U+2E41;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-latin-900-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD;}
html,body{margin:0;background:#000}canvas{display:block}
</style></head><body><canvas id="c" width="${VW}" height="${VH}"></canvas>
<div style="font-family:Cairo;position:absolute;opacity:0"><b style="font-weight:700">أ1</b><b style="font-weight:800">أ1</b><b style="font-weight:900">أ1</b></div></body></html>`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: 1 });
await page.setContent(html);
await page.addScriptTag({ path: nm('d3/dist/d3.min.js') });
await page.addScriptTag({ path: nm('topojson-client/dist/topojson-client.min.js') });
await page.evaluate(([cfg, countries, land]) => { window.__CFG = cfg; window.__DATA = { countries, land }; },
  [CFG, readJSON('world-atlas/countries-50m.json'), readJSON('world-atlas/land-50m.json')]);
// collage episodes: paper-collage fonts (KEY/CAP) + cut-out pieces (collage/pieces/*.png)
if (ep.collage) {
  const cdir = path.join(ROOT, 'collage'), b64 = f => fs.readFileSync(f).toString('base64');
  const fontCss = ['KEY', 'CAP'].map(n => `@font-face{font-family:${n};src:url(data:font/ttf;base64,${b64(path.join(cdir, 'fonts', n + '.ttf'))}) format('truetype');}`).join('');
  await page.addStyleTag({ content: fontCss });
  const names = Object.keys(JSON.parse(fs.readFileSync(path.join(cdir, 'pieces', 'pieces.json'), 'utf8')));
  const pieces = Object.fromEntries(names.map(n => [n, 'data:image/png;base64,' + b64(path.join(cdir, 'pieces', n + '.png'))]));
  await page.evaluate(async P => {
    window.__PIECES = {};
    for (const [n, src] of Object.entries(P)) { const im = new Image(); im.src = src; await im.decode(); window.__PIECES[n] = im; }
    for (const n of ['KEY', 'CAP']) await document.fonts.load(`60px ${n}`, 'كلمة 123');
  }, pieces);
}
// burned captions: ep.caps = file with [[videoStart, videoEnd, text], ...] (voice/caps.py), mapped to story time
if (ep.caps) {
  const caps = JSON.parse(fs.readFileSync(path.resolve(ROOT, ep.caps), 'utf8')).map(([a, b, s]) => [story(a), story(b), s]);
  await page.evaluate(c => { window.__CFG.caps = c; }, caps);
}
await page.evaluate(async () => { for (const w of [700, 800, 900]) await document.fonts.load(`${w} 40px Cairo`, 'أبجد 123'); await document.fonts.load('40px "Noto Color Emoji"', '🌍'); await document.fonts.ready; });
let TL;
if (type === 'antipode') {
  await page.addScriptTag({ path: path.join(ROOT, 'scene.js') });
  TL = await page.evaluate(() => window.__TL);
} else {
  await page.addScriptTag({ path: path.join(ROOT, 'common.js') });
  if (ep.icons) await page.evaluate(async src => {
    window.__ICONS = {};
    for (const [k, u] of Object.entries(src)) { const im = new Image(); im.src = u; await im.decode(); window.__ICONS[k] = im; }
  }, Object.fromEntries(Object.entries(ep.icons).map(([k, f]) => [k, `data:image/png;base64,${fs.readFileSync(path.resolve(ROOT, f)).toString('base64')}`])));
  await page.addScriptTag({ path: path.join(ROOT, 'scenes', `${type}.js`) });
  TL = await page.evaluate(() => { window.render = window.SCENE.render; return { end: window.SCENE.duration }; });
  if (TM) TL.end = video(TL.end);
}
const sceneCues = type === 'antipode' ? null : await page.evaluate(() => ({ cues: window.SCENE.cues, drops: window.SCENE.drops || [] }));
if (sceneCues && TM) { for (const c of sceneCues.cues) c.t = video(c.t); sceneCues.drops = sceneCues.drops.map(d => d.map(video)); }
const canvas = await page.$('canvas');
let bgShown = -1;
async function setBg(t) {
  if (!BG3D) return;
  const f = Math.min(BG3D.last, Math.max(1, Math.floor(t * BG3D.fps) + 1));
  if (f === bgShown) return;
  let file = path.join(BG3D.dir, `${String(f).padStart(5, '0')}.jpg`);
  for (let g = f; !fs.existsSync(file) && g > 1; g--) file = path.join(BG3D.dir, `${String(g - 1).padStart(5, '0')}.jpg`);
  const b64 = fs.readFileSync(file).toString('base64');
  await page.evaluate(async b => { const im = new Image(); im.src = 'data:image/jpeg;base64,' + b; await im.decode(); window.__BG3D = im; }, b64);
  bgShown = f;
}
const outDir = path.join(ROOT, 'out');
fs.mkdirSync(outDir, { recursive: true });

const stills = opt('stills');
if (stills) {
  fs.mkdirSync(path.join(outDir, 'stills'), { recursive: true });
  for (const s of stills.split(',').map(Number)) {
    await setBg(story(s)); await page.evaluate(t => window.render(t), story(s));
    const f = path.join(outDir, 'stills', `${ep.slug}_${s.toFixed(2)}.png`);
    await canvas.screenshot({ path: f });
    console.log(f);
  }
  await browser.close();
  process.exit(0);
}

const from = +opt('from', 0), to = +opt('to', TL.end);
const nFrames = Math.round((to - from) * fps);
const silent = path.join(outDir, `${ep.slug}_video.mp4`);
// Page watermark ("brand" in the episode, default "Geo عربي"; "brand": false turns it off).
const brand = ep.brand === undefined ? 'Geo عربي' : ep.brand;
const wmArgs = [];
if (brand) {
  const wm = path.join(outDir, `${ep.slug}_watermark.png`);
  spawnSync('node', [path.join(ROOT, 'watermark.mjs'), brand, wm, String(VW), String(VH)], { stdio: 'inherit' });
  wmArgs.push('-i', wm, '-filter_complex', '[0:v][1:v]overlay=0:0');
}
const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', ...wmArgs,
  '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-movflags', '+faststart', silent], { stdio: ['pipe', 'inherit', 'inherit'] });
const t0 = Date.now();
for (let i = 0; i < nFrames; i++) {
  const t = from + i / fps;
  await setBg(story(t));
  await page.evaluate(tt => window.render(tt), story(t));
  const buf = await canvas.screenshot({ type: 'jpeg', quality: 94 });
  if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  if (i % fps === 0) process.stdout.write(`\rframe ${i}/${nFrames}  ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
ff.stdin.end();
await new Promise(r => ff.on('close', r));
await browser.close();
console.log(`\nvideo done in ${((Date.now() - t0) / 1000).toFixed(0)}s`);

// ---- audio ----
const cuesFile = path.join(outDir, `${ep.slug}_cues.json`);
fs.writeFileSync(cuesFile, JSON.stringify({ duration: to - from, offset: from, tl: TL, ...(sceneCues || {}) }));
for (const [suffix, music] of [['', '1'], ['_no_music', '0']]) {
  const wav = path.join(outDir, `${ep.slug}${suffix}.wav`);
  const a = spawnSync('python3', [path.join(ROOT, type === 'antipode' ? 'audio.py' : 'sfx.py'), cuesFile, wav, music], { stdio: 'inherit' });
  if (a.status !== 0) throw new Error('audio failed');
  const out = path.join(outDir, `${ep.slug}${suffix}.mp4`);
  spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', silent, '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], { stdio: 'inherit' });
  fs.rmSync(wav);
  console.log(out);
}
fs.rmSync(silent);
