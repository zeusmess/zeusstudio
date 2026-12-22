// Renders the page watermark (logo A in small: globe + gold name pill) as a transparent 1080x1920 PNG.
// Needs logos/G.png (node logo.mjs G).
// usage: node watermark.mjs "Geo عربي" out/watermark.png
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const [name = 'Geo عربي', out = 'out/watermark.png', VW = '1080', VH = '1920'] = process.argv.slice(2);
const W = +VW, H = +VH, LAND = W > H;
const font = f => fs.readFileSync(path.join(ROOT, 'node_modules/@fontsource/cairo/files', f)).toString('base64');
const globe = fs.readFileSync(path.join(ROOT, 'logos/G.png')).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-arabic-900-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-latin-900-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF,U+2000-206F;}
html,body{margin:0;width:${W}px;height:${H}px;background:transparent}
.wm{position:absolute;${LAND ? 'left:36px;bottom:30px;transform:scale(.75);transform-origin:0 100%;' : 'left:50%;top:1770px;transform:translate(-50%,-50%);'}display:flex;align-items:center;opacity:.93;filter:drop-shadow(0 4px 10px rgba(0,0,0,.55))}
.wm img{width:92px;height:92px;position:relative;z-index:2;margin-left:-4px}
.pill{margin-left:-26px;padding:2px 26px 6px 38px;border-radius:40px;background:linear-gradient(#ffd86b,#f59e0b);border:3px solid rgba(255,255,255,.6);
 font:900 36px Cairo;color:#0b1530;direction:rtl;white-space:nowrap}
</style></head><body><div class="wm"><img src="data:image/png;base64,${globe}"><div class="pill">${name}</div></div></body></html>`;
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: W, height: H } });
await p.setContent(html);
await p.evaluate(() => document.fonts.ready);
await p.screenshot({ path: path.resolve(out), omitBackground: true });
await b.close();
console.log(out);
