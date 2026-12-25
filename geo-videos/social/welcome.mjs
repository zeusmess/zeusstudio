// Welcome carousel (7 x 1080x1350 JPEG) and the "tonight" story card (1080x1920).
// usage: node social/welcome.mjs -> out/social/welcome_1..7.jpg, out/social/story_card.png   (needs the rendered frames in out/3d)
import fs from 'node:fs'; import path from 'node:path';
import { createRequire } from 'node:module'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url)));
const b64 = p => fs.readFileSync(path.join(ROOT, p)).toString('base64');
const face = (w, s, r) => `@font-face{font-family:Cairo;font-weight:${w};src:url(data:font/woff2;base64,${b64(`node_modules/@fontsource/cairo/files/cairo-${s}-${w}-normal.woff2`)}) format('woff2');unicode-range:${r}}`;
const AR = 'U+0600-06FF,U+FE70-FEFF', LA = 'U+0000-00FF,U+2190-2193';
const frame = (s, n) => `data:image/jpeg;base64,${b64(`out/3d/${s}/${String(n).padStart(5, '0')}.jpg`)}`;
const logo = `data:image/png;base64,${b64('logos/A.png')}`;
const css = `${[800, 900].map(w => face(w, 'arabic', AR) + face(w, 'latin', LA)).join('')}
*{box-sizing:border-box;margin:0}body{width:1080px;direction:rtl;font-family:Cairo;color:#fff}
.s{position:relative;width:1080px;height:1350px;overflow:hidden;background:#050a1c}.s.v{height:1920px}
.bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.sh{position:absolute;inset:0;background:linear-gradient(#050a1cf2 0,#050a1cb8 26%,#050a1c00 50%,#050a1c00 74%,#050a1ce6 100%)}
.t{position:absolute;inset:0;padding:84px 64px;display:flex;flex-direction:column;align-items:center;text-align:center}
h1{font-weight:900;font-size:96px;line-height:1.22;text-shadow:0 6px 26px #000a;text-wrap:balance}
.m{margin-top:26px;font-weight:900;font-size:54px;line-height:1.3;padding:8px 34px 14px;border-radius:20px;color:#101010;background:linear-gradient(90deg,#f59e0b,#ffd86b);transform:rotate(-1deg)}
.f{position:absolute;bottom:56px;left:64px;right:64px;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:38px}
.b{display:flex;align-items:center;gap:16px;background:linear-gradient(#ffdf7e,#f39c12);color:#0a1636;border-radius:99px;padding:8px 30px 10px 10px;font-weight:900;flex-direction:row-reverse}
.b img{width:62px;height:62px;border-radius:50%}
.h{direction:ltr;color:#ffd86b;font-size:46px;font-weight:800}
.row{display:flex;gap:28px;width:100%;margin-top:44px}.row div{flex:1;border-radius:34px;padding:30px 10px 38px;font-weight:900;font-size:66px;border:5px solid #ffffffd0;background:#0a1636d9}`;
const brand = `<span class="b"><img src="${logo}"><span>Geo عربي</span></span>`;
const Q = (img, pos, h, m, tr = 'none') => `<div class="s"><img class="bg" src="${img}" style="object-position:${pos};transform:${tr};${tr === 'none' ? '' : '-webkit-mask-image:linear-gradient(#0000,#000 34%)'}"><div class="sh"></div><div class="t"><h1>${h}</h1><div class="m">${m}</div></div><div class="f">${brand}<span>الإجابة في الفيديو</span></div></div>`;
const slides = [
  `<div class="s"><img class="bg" src="${frame('spin-1', 262)}" style="object-position:50% 50%;transform:translateY(190px) scale(1.12)"><div class="sh"></div><div class="t"><div style="font-weight:800;font-size:50px;color:#ffd86b">أهلًا بيك في Geo عربي</div><h1 style="font-size:124px;margin-top:10px">الأرض زي ما عمرك ما شفتها</h1></div><div class="f">${brand}<span style="font-size:48px;font-weight:900">اسحب ←</span></div></div>`,
  Q(frame('deep-1', 446), '50% 0%', 'لو رمينا إيفرست في أعمق نقطة في المحيط؟', 'هيغرق ولا قمته هتطلع بره؟', 'translateY(330px)'),
  Q(frame('core-1', 990), '50% 38%', 'لو حفرنا لحد مركز الأرض؟', 'هنلاقي إيه تحت رجلينا؟'),
  Q(frame('water-1', 900), '50% 38%', 'لو جمعنا مية الأرض كلها في كورة؟', 'هتبقى قد إيه؟'),
  Q(frame('towers-1', 600), '50% 40%', 'كام هرم فوق بعض يوصلوا لبرج خليفة؟', 'خمّن قبل ما تشوف'),
  Q(frame('ice-1', 560), '50% 55%', 'لو جليد القطب الجنوبي ساح كله؟', 'المية هتوصل للدور الكام؟', 'translateY(150px) scale(1.02)'),
  `<div class="s" style="background:radial-gradient(circle at 50% 28%,#1d3f8f,#0b1838 55%,#050a1c)"><div class="t" style="justify-content:space-between;padding:90px 64px 84px"><img src="${logo}" style="width:330px;height:330px;border-radius:50%;border:6px solid #ffd86bcc"><div><h1 style="font-size:104px">تابعنا وخمّن معانا</h1><div class="m" style="display:inline-block">فيديو جديد كل يوم الساعة 7 بالليل</div></div><div><div style="font-weight:900;font-size:70px;line-height:1.3">إنت من أنهي بلد؟</div><div style="font-weight:800;font-size:46px;color:#c9d6f5">اكتبها في الكومنتات</div></div><div style="display:grid;grid-template-columns:auto auto;gap:4px 34px;font-size:44px;font-weight:800;align-items:center"><span>إنستجرام وتيك توك</span><span class="h">@geo.arabic1</span><span>يوتيوب</span><span class="h">@geo_arabic1</span></div></div></div>`];
const story = `<div class="s v"><img class="bg" src="${frame('deep-1', 452)}" style="filter:blur(5px) brightness(.6);transform:scale(1.05)"><div class="t" style="padding:330px 70px;justify-content:center;gap:0"><h1 style="font-size:112px">تفتكر هيحصل إيه؟</h1><div class="row"><div>هيغرق خالص</div><div>قمته هتطلع</div></div><div class="m" style="margin-top:90px;font-size:70px;white-space:nowrap;padding:14px 40px 24px">النهاردة الساعة 7 بالليل</div><div style="font-weight:800;font-size:48px;margin-top:44px">الإجابة على صفحة Geo عربي</div></div></div>`;
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
const shot = async (h, out, o = {}) => { await p.setContent(`<style>${css}</style>${h}`); await p.evaluate(() => Promise.all([document.fonts.ready, ...[...document.images].map(i => i.decode())])); await (await p.$('.s')).screenshot({ path: path.join(ROOT, 'out/social', out), ...o }); };
for (const [i, h] of slides.entries()) await shot(h, `welcome_${i + 1}.jpg`, { type: 'jpeg', quality: 93 });
await shot(story, 'story_card.png');
await b.close();
