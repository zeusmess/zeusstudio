// Stage 1 (muse-test): re-render ONE Geo frame with the repo's own browser 3D.
// Same scene/overlay assembly as geo-videos/web3d/batch/render.cjs, but everything is
// inlined into one page (no localhost server): the sandboxed Chromium on this machine
// cannot reach 127.0.0.1, which is how render.cjs serves its files.
// Usage: WORK=<studio-cache> CHROMIUM_PATH=<chromium> NODE_PATH=<node_modules> \
//        node geo-frame.cjs sky-1 12.0 out.png
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [slug, tArg, outFile] = process.argv.slice(2);
const t = Number(tArg);
const repo = path.resolve(__dirname, '../../..');
const geo = path.join(repo, 'geo-videos');
const read = f => fs.readFileSync(path.join(geo, f), 'utf8');
const nm = f => path.join(geo, 'node_modules', f);
const b64 = f => fs.readFileSync(f).toString('base64');
const cfg = JSON.parse(read('episodes/' + slug + '.json'));
cfg.proj = { fps: 30, frames: { 1: {} } };
const workDir = path.join(process.env.WORK || '/tmp/studio', slug);

(async () => {
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM_PATH,
    args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader',
           '--disable-accelerated-2d-canvas', '--disable-background-timer-throttling'],
  });
  try {
    const p = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
    p.on('pageerror', e => console.error('pageerror:', e.message));
    p.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });

    // Watermark (mark.png), generated exactly like render.cjs if not cached.
    if (!fs.existsSync(path.join(workDir, 'mark.png'))) {
      fs.mkdirSync(workDir, { recursive: true });
      const wm = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
      const source = read('watermark.mjs'), template = source.split('const html = `')[1].split('`;')[0];
      const font = f => b64(nm('@fontsource/cairo/files/' + f));
      const globe = b64(path.join(geo, 'logos/G.png'));
      const body = template.replaceAll('${W}', 1080).replaceAll('${H}', 1920)
        .replace('${name}', 'Geo عربي').replace('${globe}', globe)
        .replace(/\$\{font\('([^']+)'\)\}/g, (_, f) => font(f))
        .replace(/\$\{LAND [^}]+ : '([^']+)'\}/, '$1');
      await wm.setContent(body); await wm.evaluate(() => document.fonts.ready);
      await wm.screenshot({ path: path.join(workDir, 'mark.png'), omitBackground: true });
      await wm.close();
    }

    // earth.html, with the same edits render.cjs makes, then space.js + <slug>.js injected.
    let earth = read('web3d/earth.html')
      .replace('antialias:true', 'antialias:false').replace('anisotropy=16', 'anisotropy=4')
      .replace('document.body.append(r.domElement);', '')
      .replace("'/blender/tex/earth.jpg'", "'data:image/jpeg;base64," + b64(path.join(geo, 'blender/tex/earth.jpg')) + "'")
      .replace('window.ready=1;', () => read('web3d/batch/space.js') + '\n' +
        (slug === 'planets-1' ? read('web3d/planets-proof.js').split('// Rotate the surface')[0] : '') + '\n' +
        read('web3d/batch/' + slug + '.js') + '\nwindow.ready=1;');
    // Module body only; three.js comes from an inlined blob instead of an import map.
    earth = earth.split('<script type="module">')[1].split('</script>')[0]
      .replace("import * as T from 'three';",
        "const T = await import(URL.createObjectURL(new Blob([atob(window.__THREE_B64)],{type:'text/javascript'})));");

    let fonts = '';
    for (const weight of [700, 800, 900]) for (const script of ['arabic', 'latin']) {
      const font = 'cairo-' + script + '-' + weight + '-normal.woff2';
      fonts += '<style>@font-face{font-family:Cairo;font-weight:' + weight +
        ';src:url(data:font/woff2;base64,' + b64(nm('@fontsource/cairo/files/' + font)) +
        ');unicode-range:' + (script == 'latin' ? 'U+0000-00FF,U+2000-206F'
          : 'U+0600-06FF,U+0750-077F,U+0870-08FF,U+FB50-FDFF,U+FE70-FEFF') + '}</style>';
    }
    const html = '<meta charset="UTF-8"><canvas id="c" width="1080" height="1920"></canvas>' + fonts +
      '<script>window.__CFG=' + JSON.stringify(cfg) + ';window.__THREE_B64=' +
      JSON.stringify(b64(nm('three/build/three.module.js'))) + ';</script>' +
      '<script type="module">' + earth + '</script>';
    await p.setContent(html);
    await p.waitForFunction(() => window.ready);
    for (const f of ['d3/dist/d3.min.js', 'topojson-client/dist/topojson-client.min.js'])
      await p.addScriptTag({ path: nm(f) });
    await p.evaluate(async ([data, markB64]) => {
      window.__DATA = data;
      for (const w of [700, 800, 900]) await document.fonts.load(w + ' 46px Cairo', 'أبجد 123');
      window.mark = new Image(); mark.src = 'data:image/png;base64,' + markB64; await mark.decode();
      document.querySelector('#c').getContext('2d', { alpha: false, willReadFrequently: true });
    }, [Object.fromEntries(['countries', 'land'].map(k =>
          [k, JSON.parse(read('node_modules/world-atlas/' + k + '-50m.json'))])),
        b64(path.join(workDir, 'mark.png'))]);
    await p.addScriptTag({ path: path.join(geo, 'common.js') });
    await p.evaluate(() => { const post = G.post; G.post = () => post(0); }); // fixed grain phase, as render.cjs
    await p.addScriptTag({ path: path.join(geo, 'scenes/geo3d.js') });
    await p.addScriptTag({ path: path.join(geo, 'web3d/batch/beats.js') });
    await p.evaluate(() => {
      let prev = -1;
      const frame = document.createElement('canvas'); frame.width = 1080; frame.height = 1920;
      const bgContext = frame.getContext('2d', { alpha: false, willReadFrequently: true });
      window.paint = t => {
        const at = stageTime(t, __CFG.slug);
        if (at !== prev) { bg(at); bgContext.drawImage(__BG3D, 0, 0); prev = at; }
        window.__BG3D = frame; SCENE.render(t); G.ctx.drawImage(mark, 0, 0);
      };
      const T = __CFG.timemap; window.story = t => t; if (!T) return;
      const n = T.length, d = [], m = [];
      for (let i = 0; i < n - 1; i++) d.push((T[i + 1][1] - T[i][1]) / (T[i + 1][0] - T[i][0]));
      m[0] = d[0]; m[n - 1] = d[n - 2];
      for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : 2 / (1 / d[i - 1] + 1 / d[i]);
      window.story = t => { let i = T.findIndex(k => k[0] > t); if (i < 0) return T[n - 1][1]; i = Math.max(1, i) - 1;
        const h = T[i + 1][0] - T[i][0], u = (t - T[i][0]) / h;
        return T[i][1] * (1 + 2 * u) * (1 - u) ** 2 + h * m[i] * u * (1 - u) ** 2 +
               T[i + 1][1] * u * u * (3 - 2 * u) + h * m[i + 1] * u * u * (u - 1); };
      const draw = paint; window.paint = t => draw(story(t));
    });
    const png = Buffer.from(await p.evaluate(t => {
      paint(t); return document.getElementById('c').toDataURL('image/png').split(',')[1];
    }, t), 'base64');
    fs.writeFileSync(outFile, png);
    console.log('wrote', outFile, slug, 't=' + t, png.length, 'bytes');
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
