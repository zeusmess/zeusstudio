// Stage 1 (muse-test): re-render ONE حارة frame with the repo's own timeline.
// Same setup as page5/tools/film.cjs (native @napi-rs/canvas + page5/tools/animate.js),
// but writes a single full-size PNG instead of video parts.
// Usage: WORK=<studio-cache> NODE_PATH=<node_modules> node hara-frame.cjs ep07 12.5 out.png
const fs = require('node:fs'), path = require('node:path');
const { createCanvas, loadImage, GlobalFonts } = require('@napi-rs/canvas');
const [slug, tArg, outFile] = process.argv.slice(2);
const t = Number(tArg);
const repo = path.resolve(__dirname, '../../..');
const dir = path.join(process.env.WORK, slug);
const cfg = require(path.join(repo, 'page5/episodes', slug + '.json'));
const canvas = createCanvas(1080, 1920);
for (const name of ['Cairo-Black', 'Lalezar'])
  GlobalFonts.registerFromPath(path.join(repo, 'page5/assets/fonts', name + '.ttf'), name.split('-')[0]);
global.__CFG = cfg; global.document = { querySelector: () => canvas }; global.images = {}; global.window = global;
(async () => {
  for (const file of fs.readdirSync(path.join(dir, 'assets')))
    images[file.split('.')[0]] = await loadImage(path.join(dir, 'assets', file));
  require(path.join(repo, 'page5/tools/animate.js'));
  paint(t);
  fs.writeFileSync(outFile, canvas.toBuffer('image/png'));
  console.log('wrote', outFile, slug, 't=' + t);
})().catch(e => { console.error(e); process.exitCode = 1; });
