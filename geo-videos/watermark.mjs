// Renders the page watermark as a transparent 1080x1920 PNG (to overlay on finished videos).
// usage: node watermark.mjs "Geo عربي" out/watermark.png
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(fileURLToPath(import.meta.url));
const [name = 'Geo عربي', out = 'out/watermark.png'] = process.argv.slice(2);
const font = f => fs.readFileSync(path.join(ROOT, 'node_modules/@fontsource/cairo/files', f)).toString('base64');
const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-arabic-900-normal.woff2')}) format('woff2');unicode-range:U+0600-06FF,U+FE70-FEFF;}
@font-face{font-family:Cairo;font-weight:900;src:url(data:font/woff2;base64,${font('cairo-latin-900-normal.woff2')}) format('woff2');unicode-range:U+0000-00FF,U+2000-206F;}
html,body{margin:0;width:1080px;height:1920px;background:transparent}
.wm{position:absolute;left:50%;top:1770px;transform:translate(-50%,-50%);display:flex;align-items:center;gap:12px;
 padding:6px 26px 8px;border-radius:40px;background:rgba(6,10,28,.45);border:2px solid rgba(255,255,255,.28);
 font:900 34px Cairo,"Noto Color Emoji";color:rgba(255,255,255,.88);direction:rtl;white-space:nowrap;text-shadow:0 2px 8px rgba(0,0,0,.6)}
</style></head><body><div class="wm"><span>🌍</span><span>${name}</span></div></body></html>`;
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
await p.setContent(html);
await p.evaluate(() => document.fonts.ready);
await p.screenshot({ path: path.resolve(out), omitBackground: true });
await b.close();
console.log(out);
