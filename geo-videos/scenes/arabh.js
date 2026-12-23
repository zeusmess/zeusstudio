/* «الوطن العربي في 4 دقايق» — hybrid: cinematic night-map look (v1) + paper-collage pieces (v2), landscape 1920x1080.
   Look from the collage-world skill: charcoal paper sky, one big gold sun, torn white paper, perforated stamps,
   B&W cut-out landmarks (collage/pieces), ink seals, torn-paper transitions; maps are drawn as cut paper. */
(() => {
  const { W, H, CFG, ctx: OUTX, countries, borders, land, grat, clamp, lerp, seg, E, fmt, iso } = G;
  let X = OUTX;
  const C = CFG.countries, N = C.length, AFR = new Set(CFG.africa.map(Number));
  const P = window.__PIECES || {};
  const GOLD = '#F5B400';
  // ---------------- maths / noise ----------------
  const rnd = s => { const v = Math.sin(s * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
  const vn = (x, s) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(rnd(i + s * 57.3), rnd(i + 1 + s * 57.3), u) - .5; };
  const rough = (x, s) => vn(x / 90, s) * 26 + vn(x / 23, s + 3) * 13 + vn(x / 6, s + 7) * 7;
  const pr = (t, a, d) => clamp((t - a) / d), cub = u => 1 - (1 - u) ** 3, io = E.inOut, back = (u, k = 1.6) => 1 + (k + 1) * (u - 1) ** 3 + k * (u - 1) ** 2;
  const rad = d => d * Math.PI / 180, S = Math.sin;
  const mk = (w, h) => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h)); c.g = c.getContext('2d'); return c; };
  // ---------------- paper textures ----------------
  function noiseCanvas(w, h, seed, lo = 0, hi = 255) { const c = mk(w, h), d = c.g.createImageData(w, h); for (let i = 0; i < w * h; i++) { const v = lo + (hi - lo) * rnd(i * .7531 + seed * 13.7); d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255; } c.g.putImageData(d, 0, 0); return c; }
  function makeTex(col, k, seed) {
    const c = mk(1024, 1024), g = c.g; g.fillStyle = col; g.fillRect(0, 0, 1024, 1024); g.globalCompositeOperation = 'overlay';
    for (const [w, a] of [[7, .34], [26, .3], [110, .22]]) { g.globalAlpha = a * k; g.drawImage(noiseCanvas(w, w, seed + w), 0, 0, 1024, 1024); }
    g.globalAlpha = .16 * k; g.drawImage(noiseCanvas(512, 512, seed + 5), 0, 0, 1024, 1024); g.globalCompositeOperation = 'source-over';
    for (let i = 0; i < 260; i++) { const x = rnd(i + seed) * 1024, y = rnd(i * 3.1 + seed) * 1024, a = rnd(i * 7.7) * 6.28, l = 5 + 16 * rnd(i * 1.9); g.globalAlpha = .1 * k * rnd(i * 5.3); g.strokeStyle = i % 2 ? '#fff' : '#000'; g.lineWidth = 1.1; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l * Math.cos(a), y + l * S(a), x + l * 1.5 * Math.cos(a + .7), y + l * 1.5 * S(a + .7)); g.stroke(); }
    return c;
  }
  const TEX = { ink: makeTex('#0a1428', .9, 1), char: makeTex('#111f3c', .9, 2), gold: makeTex(GOLD, .7, 5), deep: makeTex('#08101f', .9, 3), white: makeTex('#f1f0ea', .55, 6), grey: makeTex('#c9c8c2', .8, 7), sea: makeTex('#0b2a56', .8, 8), land: makeTex('#2c3d52', .8, 9), ws: makeTex('#3c4f69', .8, 10), teal: makeTex('#1f8a78', .7, 11), tealD: makeTex('#1d5f5a', .8, 12), orange: makeTex('#ef8a3a', .7, 13) };
  const PAT = {}; const pat = n => (PAT[n] ||= X.createPattern(TEX[n], 'repeat'));
  const patOn = (g, n) => g.createPattern(TEX[n], 'repeat');
  const shade = (k, x = 9, y = 16) => { X.shadowColor = `rgba(0,0,0,${Math.min(.62, .5 * k)})`; X.shadowBlur = 26 * k; X.shadowOffsetX = x * k; X.shadowOffsetY = y * k; };
  const noShade = () => { X.shadowColor = 'transparent'; X.shadowBlur = 0; X.shadowOffsetX = 0; X.shadowOffsetY = 0; };
  // cut-out pieces get a thin white paper rim
  const A = {};
  for (const [n, im] of Object.entries(P)) { const m = 6, c = mk(im.width + 2 * m, im.height + 2 * m), g = c.g; for (let k = 0; k < 16; k++) g.drawImage(im, m + 3.5 * Math.cos(k * Math.PI / 8), m + 3.5 * S(k * Math.PI / 8)); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#EDECE6'; g.fillRect(0, 0, c.width, c.height); g.globalCompositeOperation = 'source-over'; g.drawImage(im, m, m); A[n] = c; }
  function spr(n, { x = 0, y = 0, s = 1, r = 0, ax = .5, ay = 1, sh = .8, a = 1, sx = 1 } = {}) {
    const c = A[n]; if (!c || a <= 0 || s <= 0) return; X.save(); X.globalAlpha *= a; X.translate(x, y); X.rotate(rad(r)); X.scale(s * sx, s); if (sh) shade(sh); X.drawImage(c, -c.width * ax, -c.height * ay); X.restore();
  }
  // ---------------- world pieces ----------------
  let NOW = 0; const STARS = Array.from({ length: 260 }, (_, i) => [rnd(i * 1.3) * 1920, rnd(i * 2.7 + 4) * 1080, Math.pow(rnd(i * 5.1), 5) * 2.4 + .5, rnd(i * 9.3) * 6]);
  function sky(n = 'ink', glow) { X.fillStyle = pat(n); X.fillRect(0, 0, W, H); { const b = X.createRadialGradient(W * .5, H * .42, 0, W * .5, H * .42, W * .75); b.addColorStop(0, 'rgba(30,70,150,.35)'); b.addColorStop(1, 'rgba(0,0,0,0)'); X.fillStyle = b; X.fillRect(0, 0, W, H); } for (const [x, y, z, ph] of STARS) { X.fillStyle = `rgba(255,255,255,${.25 + .45 * (.5 + .5 * S(NOW * (1 + ph * .3) + ph))})`; X.fillRect(x, y, z, z); } if (glow) { const g = X.createRadialGradient(glow[0], glow[1], 40, glow[0], glow[1], glow[2]); g.addColorStop(0, `rgba(245,180,0,${glow[3] || .2})`); g.addColorStop(1, 'rgba(0,0,0,0)'); X.fillStyle = g; X.fillRect(0, 0, W, H); } }
  function sun(x, y, r, t, n = 'gold') {
    if (r <= 1) return; X.save(); X.translate(x, y); X.save(); shade(.7, 0, 0); X.beginPath(); for (let i = 0; i <= 180; i++) { const a = i / 180 * 6.2832, q = r + vn(i / 3, 9) * r * .008; X.lineTo(q * Math.cos(a), q * S(a)); } X.fillStyle = pat(n); X.fill(); X.restore();
    X.strokeStyle = GOLD; X.lineWidth = 2.5; X.globalAlpha = .8; X.beginPath(); X.arc(0, 0, r * 1.07, 0, 7); X.stroke(); X.rotate(t * .12); for (let i = 0; i < 48; i++) { X.rotate(6.2832 / 48); X.lineWidth = i % 4 ? 2 : 5; X.beginPath(); X.moveTo(r * 1.1, 0); X.lineTo(r * (i % 4 ? 1.13 : 1.18), 0); X.stroke(); } X.restore();
  }
  function ground(y, n, seed, slope = 0, rim = 'white') {
    const Pth = (dy, s) => { X.beginPath(); X.moveTo(-160, H + 200); for (let x = -160; x <= W + 160; x += 8) X.lineTo(x, y + dy + slope * (x - W / 2) + rough(x, s)); X.lineTo(W + 160, H + 200); X.closePath(); };
    X.save(); shade(1, 0, -10); Pth(-9, seed + .5); X.fillStyle = pat(rim); X.fill(); noShade(); Pth(0, seed); X.fillStyle = pat(n); X.fill(); X.restore();
  }
  function sheetPath(w, h, seed, g) { const st = 8, k = .42; X.beginPath(); for (let x = -w / 2; x < w / 2; x += st) X.lineTo(x, -h / 2 - g + rough(x, seed) * k); for (let y = -h / 2; y < h / 2; y += st) X.lineTo(w / 2 + g + rough(y, seed + 11) * k, y); for (let x = w / 2; x > -w / 2; x -= st) X.lineTo(x, h / 2 + g + rough(x, seed + 23) * k); for (let y = h / 2; y > -h / 2; y -= st) X.lineTo(-w / 2 - g + rough(y, seed + 37) * k, y); X.closePath(); }
  function sheet(x, y, w, h, { n = 'white', r = 0, seed = 1, rim = 'white', sh = 1, sx = 1, s = 1, a = 1 } = {}) { if (sx <= 0 || s <= 0 || a <= 0) return; X.save(); X.globalAlpha *= a; X.translate(x, y); X.rotate(rad(r)); X.scale(s * sx, s); shade(sh); sheetPath(w, h, seed + 2, 5); X.fillStyle = pat(rim); X.fill(); noShade(); sheetPath(w, h, seed, 0); X.fillStyle = pat(n); X.fill(); X.restore(); }
  // text (fonts KEY heavy, CAP medium) — right aligned by default (RTL)
  function tx(s, x, y, { size = 60, font = 'KEY', col = '#121212', align = 'center', a = 1, max = 0, r = 0, sh = 0, sc = 1 } = {}) {
    if (a <= 0) return 0; X.save(); X.globalAlpha *= a; X.translate(x, y); if (r) X.rotate(rad(r)); X.scale(sc, sc); X.font = `${size}px ${font}, "Noto Color Emoji"`; X.direction = 'rtl'; X.textAlign = align; X.textBaseline = 'middle';
    let w = X.measureText(s).width; if (max && w > max) { X.scale(max / w, max / w); w = max; } if (sh) { X.shadowColor = 'rgba(0,0,0,.5)'; X.shadowBlur = 14; X.shadowOffsetY = 6; } X.fillStyle = col; X.fillText(s, 0, size * .06); X.restore(); return w;
  }
  const tw = (s, size, font = 'KEY') => { X.save(); X.font = `${size}px ${font}, "Noto Color Emoji"`; X.direction = 'rtl'; const w = X.measureText(s).width; X.restore(); return w; };
  // a word / phrase on a torn strip of paper that unrolls from the right
  function label(s, x, y, u, { size = 64, bg = 'white', col = '#121212', r = 0, seed = 3, font = 'KEY', max = 1500, pad = .55 } = {}) {
    if (u <= 0) return; const w = Math.min(max, tw(s, size, font)) + size * pad * 2, h = size * 1.45, sx = back(clamp(u), 1.2);
    sheet(x, y, w, h, { n: bg, seed, r, sx, rim: bg === 'white' ? 'grey' : 'white', sh: .9 });
    tx(s, x + (1 - clamp(u * 1.4)) * 40, y, { size, col, font, r, a: clamp((u - .25) * 2), max });
  }
  // perforated postage stamp with a flag (or emoji)
  const STAMPS = {};
  function stampCanvas(em, bg = 'gold') {
    const key = em + bg; if (STAMPS[key]) return STAMPS[key];
    const c = mk(260, 320), g = c.g; g.fillStyle = patOn(g, 'white'); g.fillRect(0, 0, 260, 320); g.fillStyle = patOn(g, bg); g.fillRect(22, 22, 216, 276);
    g.strokeStyle = 'rgba(0,0,0,.35)'; g.lineWidth = 2; g.strokeRect(34, 34, 192, 252); g.font = '150px "Noto Color Emoji"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(em, 130, 168);
    g.globalCompositeOperation = 'destination-out'; for (let i = 0; i <= 13; i++) for (const y of [0, 320]) { g.beginPath(); g.arc(i * 20, y, 6.5, 0, 7); g.fill(); } for (let i = 0; i <= 16; i++) for (const x of [0, 260]) { g.beginPath(); g.arc(x, i * 20, 6.5, 0, 7); g.fill(); }
    return (STAMPS[key] = c);
  }
  function stamp(em, x, y, s = 1, r = 0, a = 1, bg = 'gold') { if (a <= 0 || s <= 0) return; const c = stampCanvas(em, bg); X.save(); X.globalAlpha *= a; X.translate(x, y); X.rotate(rad(r)); X.scale(s, s); shade(.9); X.drawImage(c, -130, -160); X.restore(); }
  // ink seal that slams in
  function seal(text, x, y, r, rot, u, col = GOLD) { if (u <= 0) return; X.save(); X.translate(x, y); X.rotate(rad(rot)); const s = lerp(2.4, 1, E.outExpo(clamp(u))); X.scale(s, s); X.globalAlpha *= clamp(u * 4); X.strokeStyle = X.fillStyle = col; X.lineWidth = 8; X.beginPath(); X.arc(0, 0, r, 0, 7); X.stroke(); X.lineWidth = 3; X.beginPath(); X.arc(0, 0, r * .86, 0, 7); X.stroke(); for (let i = 0; i < 36; i++) { X.save(); X.rotate(i / 36 * 6.2832); X.fillRect(r * .9, -3, 6, 6); X.restore(); } X.font = `${r * .5}px KEY, "Noto Color Emoji"`; X.textAlign = 'center'; X.textBaseline = 'middle'; X.direction = 'rtl'; const w = X.measureText(text).width, k = Math.min(1, r * 1.45 / w); X.scale(k, k); X.fillText(text, 0, r * .05); X.restore(); }
  // patterned ribbon
  const RIB = (() => { const c = mk(2600, 120), g = c.g; g.fillStyle = patOn(g, 'ink'); g.fillRect(0, 0, 2600, 120); const q = 8; const D = ['....a....', '...a.a...', '..a.b.a..', '.a.bbb.a.', 'a.bb.bb.a', '.a.bbb.a.', '..a.b.a..', '...a.a...', '....a....'];
    for (let x = 0; x < 2600; x += 100) D.forEach((row, j) => [...row].forEach((ch, i) => { if (ch !== '.') { g.fillStyle = ch === 'a' ? GOLD : '#f1f0ea'; g.fillRect(x + 6 + i * q, 24 + j * q, q - 1.5, q - 1.5); } }));
    for (const y of [6, 108]) for (let x = 0; x < 2600; x += 13) { g.fillStyle = GOLD; g.fillRect(x, y, 8, 4); } return c; })();
  function ribbon(x, y, r, s = 1, shift = 0) { X.save(); X.translate(x, y); X.rotate(rad(r)); X.scale(s, s); shade(.8); X.drawImage(RIB, -1300 + shift % 100, -60); X.restore(); }
  function burst(x, y, t, t0, r = 110, n = 14) { const u = pr(t, t0, .4); if (t < t0 || u >= 1) return; X.save(); X.strokeStyle = GOLD; X.lineCap = 'round'; X.lineWidth = 10 * (1 - u); for (let i = 0; i < n; i++) { const a = i / n * 6.2832 + .1, a0 = r * (.7 + .9 * cub(u)), a1 = a0 + r * .5 * (1 - u); X.beginPath(); X.moveTo(x + a0 * Math.cos(a), y + a0 * S(a)); X.lineTo(x + a1 * Math.cos(a), y + a1 * S(a)); X.stroke(); } X.restore(); }
  // birds: two poses flapping
  function bird(x, y, s, t, ph = 0, flip = false) { const up = Math.floor(t * 7 + ph) % 2 === 0; spr(up ? 'birdUp' : 'birdDown', { x, y, s, sx: flip ? -1 : 1, ay: .5, sh: .5 }); }

  // ---------------- v1 pieces: glass panel, gradient bars, ripples ----------------
  const GR = { gold: ['#ffe08a', '#f0a020'], teal: ['#3fd0b0', '#1b8f86'], orange: ['#ffb36b', '#e06a2a'] };
  const lg = (c, x0, x1) => { const g = X.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, c[0]); g.addColorStop(1, c[1]); return g; };
  function glass(cx, cy, w, h, { a = 1, sx = 1, r = 34, accent = GR.gold } = {}) {
    if (a <= 0 || sx <= 0) return; X.save(); X.globalAlpha *= a; X.translate(cx, cy); X.scale(sx, 1);
    shade(1.1); X.beginPath(); X.roundRect(-w / 2, -h / 2, w, h, r); X.fillStyle = 'rgba(8,14,32,.9)'; X.fill(); noShade();
    X.save(); X.clip(); X.globalAlpha *= .55; X.fillStyle = pat('ink'); X.fillRect(-w / 2, -h / 2, w, h); X.restore();
    const hl = X.createLinearGradient(0, -h / 2, 0, h / 2); hl.addColorStop(0, 'rgba(120,170,255,.16)'); hl.addColorStop(.35, 'rgba(255,255,255,0)'); X.fillStyle = hl; X.beginPath(); X.roundRect(-w / 2, -h / 2, w, h, r); X.fill();
    const bg = X.createLinearGradient(-w / 2, -h / 2, w / 2, h / 2); bg.addColorStop(0, accent[0]); bg.addColorStop(1, accent[1]); X.strokeStyle = bg; X.lineWidth = 3; X.shadowColor = accent[1]; X.shadowBlur = 18; X.stroke(); X.restore();
  }
  function gbar(x, y, w, h, p, col, a = 1) { // grows right -> left
    if (a <= 0) return; X.save(); X.globalAlpha *= a; X.beginPath(); X.roundRect(x - w, y - h / 2, w, h, h / 2); X.fillStyle = 'rgba(255,255,255,.1)'; X.fill();
    const ww = Math.max(h, w * p); X.beginPath(); X.roundRect(x - ww, y - h / 2, ww, h, h / 2); X.fillStyle = lg(col, x, x - w); X.shadowColor = col[1]; X.shadowBlur = 14; X.fill(); X.restore();
  }
  function ripples(x, y, t, col = '255,90,110') { for (let i = 0; i < 3; i++) { const u = ((t * .9 + i / 3) % 1); X.strokeStyle = `rgba(${col},${.8 * (1 - u)})`; X.lineWidth = 3; X.beginPath(); X.arc(x, y, 10 + 70 * u, 0, 7); X.stroke(); } }

  // ---------------- geography ----------------
  const featsOf = c => countries.features.filter(f => (f.id != null && +f.id === +c.id) || (c.also || []).includes(f.properties.name));
  C.forEach(c => { c.fc = { type: 'FeatureCollection', features: featsOf(c) }; c.afr = AFR.has(+c.id); });
  const ARAB = { type: 'FeatureCollection', features: C.flatMap(c => c.fc.features) };
  const WSAHARA = countries.features.find(f => f.properties.name === 'W. Sahara');
  const D2R = Math.PI / 180, my = lat => Math.log(Math.tan(Math.PI / 4 + lat * D2R / 2)), iy = y => (2 * Math.atan(Math.exp(y)) - Math.PI / 2) / D2R;
  function fitView(fc, box, pad = .78, sMin = 900, sMax = 14000) { const [[lo0, la0], [lo1, la1]] = d3.geoBounds(fc); const bw = box[1][0] - box[0][0], bh = box[1][1] - box[0][1]; const w = (lo1 - lo0) * D2R, h = my(la1) - my(la0); const s = clamp(Math.min(bw / w, bh / h) * pad, sMin, sMax); return { lon: (lo0 + lo1) / 2, lat: iy((my(la0) + my(la1)) / 2), s }; }
  const BOX_FULL = [[100, 200], [1820, 960]], BOX_TOUR = [[520, 120], [1180, 900]];
  const V_ALL = fitView(ARAB, BOX_FULL, .95, 300, 99999), V_ALL_L = { ...V_ALL, s: V_ALL.s * .8 };
  C.forEach(c => { c.view = fitView(c.fc, BOX_TOUR, .7, 1300, 11000); });
  const merc = (v, box) => d3.geoMercator().scale(v.s).center([v.lon, v.lat]).translate([(box[0][0] + box[1][0]) / 2, (box[0][1] + box[1][1]) / 2]).clipExtent([[-10, -10], [W + 10, H + 10]]);
  const mixView = (a, b, p, dip = 0) => ({ lon: lerp(a.lon, b.lon, p), lat: lerp(a.lat, b.lat, p), s: Math.exp(lerp(Math.log(a.s), Math.log(b.s), p)) * (1 - dip * Math.sin(Math.PI * p)) });
  // paper map: sea = dark paper, land = grey paper, Arab countries = white paper, highlight = gold paper
  function paperMap(Pj, fill, o = {}) {
    const path = d3.geoPath(Pj, X);
    X.fillStyle = pat('sea'); X.fillRect(0, 0, W, H);
    { const g = X.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(30,90,170,.28)'); g.addColorStop(1, 'rgba(2,10,30,.35)'); X.fillStyle = g; X.fillRect(0, 0, W, H); }
    X.beginPath(); path(grat); X.strokeStyle = 'rgba(255,255,255,.06)'; X.lineWidth = 1; X.stroke();
    X.save(); shade(.7, 4, 8); X.beginPath(); path(land); X.fillStyle = pat('land'); X.fill(); X.restore();
    X.beginPath(); path(land); X.strokeStyle = 'rgba(170,200,230,.35)'; X.lineWidth = 1.2; X.stroke();
    if (WSAHARA) { X.beginPath(); path(WSAHARA); X.fillStyle = pat('ws'); X.fill(); }
    C.forEach((c, i) => { const st = fill(c, i); if (!st || !(st.a > 0)) return; X.save(); X.globalAlpha *= st.a; if (st.glow) { X.shadowColor = 'rgba(255,200,60,.95)'; X.shadowBlur = st.glow; } else if (st.lift) shade(st.lift, 6, 12); X.beginPath(); path(c.fc); X.fillStyle = pat(st.n); X.fill(); if (st.glow) X.fill(); noShade(); if (st.edge) { X.strokeStyle = st.edge; X.lineWidth = st.lw || 2; X.stroke(); } X.restore(); });
    X.beginPath(); path(borders); X.strokeStyle = 'rgba(255,255,255,.3)'; X.lineWidth = 1; X.stroke();
    if (o.over) o.over(path, Pj);
  }
  const mil = v => v >= 10 ? `${Math.round(v)} مليون` : v >= 1 ? `${v.toFixed(1)} مليون` : `${Math.round(v * 1000)} ألف`;
  const areaTxt = a => a >= 1e6 ? `${(a / 1e6).toFixed(2)} مليون كم²` : `${fmt(a)} كم²`;

  // ---------------- timeline (story time; same beats as the voice script) ----------------
  const T_BIG = 12, T_TOUR = 34, ITEM = 6.2, T_RANK = T_TOUR + N * ITEM, T_CMP = T_RANK + 20, CMP_D = 3.6;
  const T_LANG = T_CMP + CFG.compare.length * CMP_D, T_HIST = T_LANG + 13, T_PEOPLE = T_HIST + 11, T_CTA = T_PEOPLE + 9, D = T_CTA + 9;
  const CHAPTERS = [0, T_BIG, T_TOUR, T_RANK, T_CMP, T_LANG, T_HIST, T_PEOPLE, T_CTA];
  const cues = []; const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'riser', { d: 2.2, g: .3 }); cue(2.3, 'boom', { g: .45 }); cue(3.0, 'pop', { f: 600, g: .3 });
  CHAPTERS.slice(1).forEach(t => cue(t - .3, 'whoosh', { d: .7, f0: 300, f1: 2600, g: .3 }));
  [5, 9, 13, 17].forEach(d => cue(T_BIG + d + .1, 'pop', { f: 520, g: .22 }));
  for (let i = 0; i < N; i++) { const t0 = T_TOUR + i * ITEM; cue(t0 + .05, 'whoosh', { d: .6, f0: 400, f1: 2800, g: .18 }); cue(t0 + .95, 'pop', { f: 480 + (i % 5) * 40, g: .2 }); }
  for (let i = 0; i < 5; i++) { cue(T_RANK + 1.2 + i * .45, 'pop', { f: 500 + i * 60, g: .18 }); cue(T_RANK + 11.2 + i * .45, 'pop', { f: 500 + i * 60, g: .18 }); }
  CFG.compare.forEach((_, i) => cue(T_CMP + i * CMP_D + .9, 'hit', { g: .35 }));
  cue(T_CTA + .2, 'boom', { g: .4 });

  // ---------------- chapters ----------------
  function intro(t) {
    const cz = 1 + .04 * t / 12; X.save(); X.translate(W / 2, H / 2); X.scale(cz, cz); X.translate(-W / 2, -H / 2);
    sky('ink', [W / 2, 470, 900, .22]);
    sun(W / 2, 470, 330 * back(pr(t, .1, .7)), t);
    // paper globe inside the sun
    const p = io(pr(t, 0, 7)), r = 300 * back(pr(t, .35, .7));
    if (r > 2) {
      const Pj = d3.geoOrthographic().scale(r).translate([W / 2, 470]).rotate([-lerp(-30, 30, p), -lerp(8, 22, p)]).clipAngle(90), path = d3.geoPath(Pj, X);
      { const hg = X.createRadialGradient(W / 2, 470, r * .95, W / 2, 470, r * 1.22); hg.addColorStop(0, 'rgba(110,190,255,.7)'); hg.addColorStop(1, 'rgba(40,100,255,0)'); X.fillStyle = hg; X.beginPath(); X.arc(W / 2, 470, r * 1.22, 0, 7); X.fill(); }
      X.save(); shade(.8, 0, 10); X.beginPath(); path({ type: 'Sphere' }); X.fillStyle = pat('sea'); X.fill(); X.restore();
      { const og = X.createRadialGradient(W / 2 - r * .3, 470 - r * .35, r * .05, W / 2, 470, r); og.addColorStop(0, 'rgba(47,143,224,.55)'); og.addColorStop(1, 'rgba(6,32,74,.2)'); X.fillStyle = og; X.beginPath(); X.arc(W / 2, 470, r, 0, 7); X.fill(); }
      X.beginPath(); path(land); X.fillStyle = pat('land'); X.fill();
      const ga = clamp((t - 2.2) * 2); X.save(); X.globalAlpha = ga; X.shadowColor = 'rgba(255,210,90,1)'; X.shadowBlur = 40; X.beginPath(); path(ARAB); X.fillStyle = pat('gold'); X.fill(); X.restore();
      X.beginPath(); path(borders); X.strokeStyle = 'rgba(255,255,255,.3)'; X.lineWidth = 1; X.stroke();
      const g = X.createRadialGradient(W / 2 - r * .3, 470 - r * .35, r * .05, W / 2, 470, r); g.addColorStop(0, 'rgba(255,255,255,.12)'); g.addColorStop(.5, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(0,0,0,.45)'); X.fillStyle = g; X.beginPath(); X.arc(W / 2, 470, r, 0, 7); X.fill();
    }
    // birds across the sky
    for (let i = 0; i < 3; i++) { const u = pr(t, .6 + i * .9, 8); if (u > 0 && u < 1) bird(lerp(-200, W + 200, u) , 160 + i * 90 + 30 * S(t * 2 + i), .32 - i * .05, t, i); }
    X.restore();
    // landmark skyline on a torn ground strip
    const rise = k => (1 - back(pr(t, .2 + k * .12, .6), 1.3)) * 420;
    spr('pyramids', { x: 300, y: 1010 + rise(0), s: .95 });
    spr('palm', { x: 610, y: 1015 + rise(1), s: .62 });
    spr('shibam', { x: 1330, y: 1015 + rise(2), s: .62 });
    spr('burj', { x: 1640, y: 1015 + rise(3), s: .78 });
    spr('palm', { x: 1790, y: 1015 + rise(4), s: .48, sx: -1 });
    spr('camel', { x: lerp(1150, 780, pr(t, 0, 12)), y: 1000 + rise(2), s: .48 });
    ground(985, 'ink', 24, -.01);
    // title on torn paper
    label(CFG.title1, W / 2, 140, pr(t, 2.3, .45), { size: 110, bg: 'white', seed: 5, r: -1.5 });
    label(CFG.title2, W / 2 + 40, 285, pr(t, 3.0, .4), { size: 66, bg: 'gold', seed: 9, r: 1.5 });
  }

  function bigPicture(t) {
    const tt = t - T_BIG, v = { ...V_ALL, s: V_ALL.s * lerp(1, 1.05, tt / 22) };
    const cont = seg(tt, 13, 13.4) * (1 - seg(tt, 16.6, 17));
    sky('ink');
    paperMap(merc(v, BOX_FULL), (c, i) => { const a = E.out(pr(tt, .6 + i * .1, .4)); const n = a < .5 ? 'tealD' : cont > .5 ? (c.afr ? 'gold' : 'teal') : 'gold'; return { a: 1, n, lift: .5 + .6 * a, glow: n === 'gold' ? 22 * a : 0 }; });
    const vg = X.createRadialGradient(W / 2, H / 2, H * .4, W / 2, H / 2, W * .7); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.5)'); X.fillStyle = vg; X.fillRect(0, 0, W, H);
    if (tt < 5) { label('الوطن العربي 🌍', W / 2, 120, pr(tt, .3, .4) * (1 - pr(tt, 4.4, .3)), { size: 80, seed: 3, r: -1 }); }
    const cards = [[5, 'المساحة', `حوالي ${iso('13')} مليون كم²`, '≈ 9% من يابسة العالم'], [9, 'السكان', `حوالي ${iso('470')} مليون`, 'أكتر من سكان أمريكا 🇺🇸'], [13, 'قارتين', `${iso('10')} في أفريقيا  •  ${iso('12')} في آسيا`, 'الذهبي = أفريقيا   الأخضر = آسيا'], [17, 'الشباب', 'تقريبًا نص الناس', 'أعمارهم أقل من 25 سنة']];
    cards.forEach(([d, h, big, sub], k) => {
      const u = pr(tt, d, .45), out = pr(tt, d + 3.6, .3); if (u <= 0 || out >= 1) return;
      const y = 150 - out * 300;
      sheet(W / 2, y, 980, 200, { n: 'white', seed: 20 + k, r: k % 2 ? 1 : -1, sx: back(u, 1.2), rim: 'grey' });
      const a = clamp((u - .3) * 2);
      tx(h, W / 2, y - 62, { size: 34, font: 'CAP', col: '#8a6200', a }); tx(big, W / 2, y + 2, { size: 68, a }); tx(sub, W / 2, y + 66, { size: 32, font: 'CAP', col: '#333', a });
      seal(['مساحة', 'سكان', 'قارتين', 'شباب'][k], W / 2 + 520, y + 50, 60, -12, pr(tt, d + .4, .35));
    });
  }

  // tour: map on the left, torn-paper card on the right, landmark cut-out with the sun in the corner
  const LANDMARK = { 'موريتانيا': ['camel', .62], 'المغرب': ['arches', .5], 'الجزائر': ['palm', .7], 'تونس': ['columns', .62], 'ليبيا': ['columns', .62], 'مصر': ['pyramids', .62], 'السودان': ['camel', .62], 'الصومال': ['dhow', .6], 'جيبوتي': ['dhow', .6], 'جزر القمر': ['palm', .7], 'اليمن': ['shibam', .68], 'عُمان': ['dhow', .6], 'الإمارات': ['burj', .66], 'قطر': ['dhow', .6], 'البحرين': ['palm', .7], 'الكويت': ['kuwaitA', .72], 'العراق': ['palm', .7], 'سوريا': ['arches', .5], 'لبنان': ['columns', .62], 'فلسطين': ['arches', .5], 'الأردن': ['petra', .72], 'السعودية': ['camel', .62] };
  function tourView(t) {
    const k = clamp(Math.floor((t - T_TOUR) / ITEM), 0, N - 1), tt = t - T_TOUR - k * ITEM;
    const prev = k > 0 ? C[k - 1].view : V_ALL_L, cur = C[k].view, p = io(pr(tt, 0, 1.2));
    const dist = Math.hypot(cur.lon - prev.lon, cur.lat - prev.lat), v = mixView(prev, cur, p, clamp(dist / 60, 0, .35));
    v.s *= 1 + .05 * pr(tt, 1.2, ITEM); return { v, k, tt };
  }
  function tour(t) {
    const { v, k, tt } = tourView(t), c = C[k], Pj = merc(v, BOX_TOUR);
    paperMap(Pj, (cc, i) => i === k ? { a: 1, n: 'gold', glow: 45, edge: '#fff', lw: 3 } : { a: i < k ? 1 : .85, n: i < k ? 'teal' : 'tealD', lift: .4 }, {
      over: () => {
        const [x, y] = Pj(c.ll);
        if (c.area < 30000) { const [cx, cy] = Pj(d3.geoCentroid(c.fc)); X.save(); X.strokeStyle = GOLD; X.lineWidth = 5; X.setLineDash([14, 10]); X.lineDashOffset = -tt * 40; X.beginPath(); X.arc(cx, cy, 44 + 5 * S(tt * 4), 0, 7); X.stroke(); X.restore(); }
        // capital: ink pin + label on paper
        const pu = pr(tt, .9, .4); if (pu > .9) ripples(x, y, tt); if (pu > 0) { X.save(); X.translate(x, y - (1 - E.outBounce(pu)) * 120); shade(.7); X.fillStyle = '#ff3b5c'; X.beginPath(); X.arc(0, -26, 16, 0, 7); X.fill(); X.beginPath(); X.moveTo(-9, -18); X.lineTo(0, 0); X.lineTo(9, -18); X.fill(); noShade(); X.fillStyle = '#fff'; X.beginPath(); X.arc(0, -26, 7, 0, 7); X.fill(); X.restore(); }
        label(c.cap, clamp(x, 620, 1080), y - 80, pr(tt, 1.3, .4), { size: 36, bg: 'white', seed: 31 + k, font: 'CAP', r: -2 });
      },
    });
    // landmark + sun in the lower-left corner
    const lm = LANDMARK[c.name] || ['palm', .7], lu = pr(tt, .5, .55), lo = pr(tt, ITEM - .45, .45);
    sun(250, 820, 190 * back(lu) * (1 - lo), tt);
    spr(lm[0], { x: 250, y: 1010 + (1 - back(lu, 1.3)) * 520 + lo * 520, s: lm[1] * 1.05 });
    ground(990, 'ink', 40 + k, .01);
    // progress seal
    X.save(); X.beginPath(); X.roundRect(40, 30, 22 * 46 + 30, 66, 33); X.fillStyle = 'rgba(8,14,32,.6)'; X.fill(); X.restore();
    C.forEach((cc, i) => { const on = i === k; tx(cc.flag, 70 + i * 46, 63 + (on ? -2 * S(tt * 6) : 0), { size: on ? 40 : 27, a: on ? 1 : i < k ? .85 : .3, font: 'CAP' }); });
    card(c, k, tt);
  }
  function card(c, k, tt) {
    const u = pr(tt, .8, .5), out = pr(tt, ITEM - .3, .3); if (u <= 0) return;
    const cx = 1540 + out * 700, cy = 545, w = 680, h = 880, R = cx + w / 2 - 60, a = clamp((u - .25) * 2.2);
    glass(cx, cy, w, h, { sx: back(u, 1.1) });
    const top = cy - h / 2;
    tx(`${iso(String(k + 1).padStart(2, '0'))} / 22`, cx - w / 2 + 150, top + 48, { size: 28, font: 'CAP', col: '#9fb4dd', a: a * .9 });
    stamp(c.flag, R - 50, top + 105, .52 * back(pr(tt, 1.0, .4)), 8 - (k % 3) * 4, 1);
    tx(c.name, R - 140, top + 100, { size: 78, align: 'right', a, max: 440, col: '#ffffff', sh: 1 });
    label(`العاصمة: ${c.cap}`, cx + 40, top + 205, pr(tt, 1.3, .4), { size: 38, bg: 'gold', seed: 60 + k, font: 'KEY', r: -1.5, max: 520 });
    const rows = [['📅 التأسيس', c.founded, 1.6], ['📍 أشهر معلم', c.mark, 1.85], ['🗣️ اللغة', c.lang, 2.1]];
    rows.forEach(([lab, val, d], j) => { const ra = clamp(pr(tt, d, .35) * 1.5), y = top + 300 + j * 102; tx(lab, R, y, { size: 28, font: 'CAP', col: '#ffd86b', align: 'right', a: ra }); tx(val, R, y + 42, { size: 36, font: 'KEY', col: '#f4f3ee', align: 'right', a: ra, max: w - 110 }); });
    // bars as paper strips
    const pb = cub(pr(tt, 2.3, 1.1)), pa = clamp(pr(tt, 2.2, .3) * 2), L0 = cx - w / 2 + 55, BW = w - 110;
    [[`👥 السكان`, iso(mil(c.pop * pb)), Math.max(.015, c.pop / 107)], [`📐 المساحة`, iso(areaTxt(c.area * pb)), Math.max(.015, c.area / 2381741)]].forEach(([lab, val, f], j) => {
      const y = top + 625 + j * 88; tx(lab, R, y, { size: 28, font: 'CAP', col: j ? '#ffc58a' : '#7fe3cf', align: 'right', a: pa }); tx(val, L0, y, { size: 30, font: 'KEY', col: '#f4f3ee', align: 'left', a: pa });
      gbar(L0 + BW, y + 34, BW, 18, f * pb, j ? GR.orange : GR.teal, pa);
    });
    // fact on an ink strip + seal
    const fu = pr(tt, 3.5, .45); if (fu > 0) { label('💡 ' + c.fact, cx, top + h - 70, fu, { size: 31, bg: 'gold', col: '#1a1405', seed: 70 + k, font: 'KEY', max: w - 80, pad: .45 }); seal('حقيقة', cx - w / 2 + 90, top + 215, 52, -14, pr(tt, 3.9, .3)); }
  }

  function ranking(t) {
    const tt = t - T_RANK, sec = tt < 10 ? 0 : 1, lt = tt - sec * 10, key = sec ? 'pop' : 'area';
    const top = [...C].sort((a, b) => b[key] - a[key]).slice(0, 5);
    paperMap(merc({ ...V_ALL, s: V_ALL.s * 1.02 }, BOX_FULL), c => top.includes(c) ? { a: 1, n: sec ? 'teal' : 'orange', glow: 18 } : { a: .5, n: 'tealD' });
    X.fillStyle = 'rgba(3,6,18,.66)'; X.fillRect(0, 0, W, H);
    sun(250, 560, 170 * back(pr(lt, .1, .5)), t);
    spr(sec ? 'shibam' : 'pyramids', { x: 250, y: 1000 + (1 - back(pr(lt, .2, .5), 1.3)) * 400, s: sec ? .7 : .62 });
    ground(1000, 'ink', 80 + sec, .01);
    label(sec ? '👥 أكتر 5 دول عربية سكانًا' : '📐 أكبر 5 دول عربية مساحة', 1150, 110, pr(lt, .1, .4), { size: 66, bg: 'white', seed: 90 + sec, r: -1 });
    const max = top[0][key];
    top.forEach((c, i) => {
      const d = 1.2 + i * .45, u = pr(lt, d, .4), p = cub(pr(lt, d, 1.3)), y = 260 + i * 140; if (u <= 0) return;
      tx(iso(String(i + 1)), 1880, y, { size: 54, col: '#ffd86b', a: clamp(u * 2), sh: 1 });
      stamp(c.flag, 1780, y, .38 * back(u), (i % 2 ? 6 : -6));
      tx(c.name, 1700, y, { size: 50, col: '#ffffff', align: 'right', a: clamp(u * 2), sh: 1 });
      const L = 1430, bw = 860 * (c[key] / max) * p;
      gbar(L, y, 860, 46, (c[key] / max) * p, i === 0 ? GR.gold : sec ? GR.teal : GR.orange, clamp(u * 2));
      tx(iso(sec ? mil(c.pop * p) : areaTxt(c.area * p)), L - Math.max(46, bw) - 22, y, { size: 34, font: 'KEY', col: '#ffffff', align: 'right', a: clamp(u * 2), sh: 1 });
    });
    const nu = pr(lt, 4.5, .4); if (nu > 0) label(sec ? '🇪🇬 مصر لوحدها = أكتر من خُمس سكان الوطن العربي' : '🇧🇭 وأصغر دولة: البحرين… 786 كم² بس', 1150, 935, nu, { size: 36, bg: 'gold', seed: 95 + sec, font: 'KEY' });
  }

  function compare(t) {
    const tt = t - T_CMP, i = Math.min(CFG.compare.length - 1, Math.floor(tt / CMP_D)), lt = tt - i * CMP_D, c = CFG.compare[i];
    sky(i % 2 ? 'char' : 'ink', [W / 2, 540, 800, .18]);
    glass(W / 2, 560, 1500, 560, { a: clamp(pr(tt, 0, .4) * 2), accent: GR.gold });
    sun(W / 2, 560, 260 * back(pr(lt, 0, .45)), t);
    label('⚖️ مقارنات هتصدمك', W / 2, 95, pr(tt, .1, .4), { size: 54, bg: 'white', seed: 110, r: -1 });
    const [ea, na] = [c.a.split(' ')[0], c.a.split(' ').slice(1).join(' ')], [eb, nb] = [c.b.split(' ')[0], c.b.split(' ').slice(1).join(' ')];
    stamp(ea, 1420, 470, 1.0 * back(pr(lt, .25, .4)), -6, 1, 'white'); tx(na, 1420, 700, { size: 52, col: '#f1f0ea', a: clamp(pr(lt, .4, .3) * 2) });
    stamp(eb, 500, 470, 1.0 * back(pr(lt, .45, .4)), 6, 1, 'white'); tx(nb, 500, 700, { size: 52, col: '#f1f0ea', a: clamp(pr(lt, .6, .3) * 2) });
    seal('مقابل', W / 2, 470, 80, -10, pr(lt, .7, .3));
    label(c.big, W / 2, 820, pr(lt, .95, .35), { size: 90, bg: 'gold', seed: 120 + i, r: -2 });
    label(c.line, W / 2, 940, pr(lt, 1.3, .35), { size: 38, bg: 'white', seed: 130 + i, font: 'CAP' });
    burst(W / 2, 820, lt, 1.0, 260);
  }

  const DIALECTS = [['مصري', [31, 27]], ['سوداني', [31, 15]], ['شامي', [37.5, 34.6]], ['عراقي', [44, 32]], ['خليجي', [51, 25.5]], ['يمني', [46, 15.6]], ['حساني', [-11, 20]], ['مغاربي (دارجة)', [-1, 31.5]], ['ليبي', [17, 27]]];
  const OTHERL = [['الأمازيغية', [3, 29]], ['الكردية', [44, 36.4]], ['الصومالية', [46, 6]], ['النوبية', [32, 21.5]]];
  function langs(t) {
    const tt = t - T_LANG, v = { ...V_ALL, s: V_ALL.s * lerp(1, 1.05, tt / 13) }, Pj = merc(v, BOX_FULL);
    sky('ink');
    paperMap(Pj, () => ({ a: 1, n: 'teal', lift: .5 }), {
      over: () => {
        DIALECTS.forEach(([s, ll], i) => { const [x, y] = Pj(ll); label(s, x, y, pr(tt, 2.6 + i * .35, .35), { size: 34, bg: 'gold', seed: 140 + i, r: (i % 3 - 1) * 3, font: 'KEY' }); });
        OTHERL.forEach(([s, ll], i) => { const [x, y] = Pj(ll); label(s, x, y + 50, pr(tt, 7.4 + i * .4, .35), { size: 30, bg: 'ink', col: '#f1f0ea', seed: 150 + i, r: (i % 2 ? 2 : -2), font: 'CAP' }); });
      },
    });
    label('🗣️ لغة واحدة… ولهجات كتير', W / 2, 95, pr(tt, .2, .4), { size: 64, bg: 'white', seed: 160, r: -1 });
    label('العربية رسمية في الـ22 دولة • حوالي 400 مليون بيتكلموها', W / 2, 950, pr(tt, .8, .4) * (1 - pr(tt, 7.1, .3)), { size: 34, bg: 'gold', seed: 161, font: 'KEY' });
    label('وكمان لغات تانية رسمية أو منتشرة', W / 2, 950, pr(tt, 7.3, .35), { size: 34, bg: 'ink', col: '#f1f0ea', seed: 162, font: 'KEY' });
  }

  const HIST = [['دمشق', 'آلاف السنين', '🇸🇾'], ['بيروت', '+5,000 سنة', '🇱🇧'], ['صنعاء', '+2,500 سنة', '🇾🇪'], ['بغداد', '762 م', '🇮🇶'], ['القاهرة', '969 م', '🇪🇬'], ['الكويت', '1613', '🇰🇼'], ['الرياض', '1824', '🇸🇦'], ['نواكشوط', '1958', '🇲🇷']];
  function history(t) {
    const tt = t - T_HIST;
    sky('char', [W / 2, 900, 900, .16]);
    sun(W / 2, 960, 300 * back(pr(tt, .2, .5)), t);
    spr('arches', { x: 420, y: 1010 + (1 - back(pr(tt, .3, .5), 1.3)) * 400, s: .62 });
    spr('columns', { x: 1500, y: 1010 + (1 - back(pr(tt, .45, .5), 1.3)) * 400, s: .72 });
    ground(1000, 'ink', 170, 0);
    label('📜 عواصم عمرها آلاف السنين… وعواصم جديدة', W / 2, 90, pr(tt, .2, .4), { size: 58, bg: 'white', seed: 171, r: -1 });
    // thread with hanging stamps
    const lp = io(pr(tt, .6, 1.2)); X.save(); X.strokeStyle = GOLD; X.lineWidth = 3; X.beginPath(); for (let x = 1840; x >= lerp(1840, 80, lp); x -= 20) X.lineTo(x, 230 + 18 * S(x / 300)); X.stroke(); X.restore();
    HIST.forEach(([n, d, f], i) => {
      const x = lerp(1730, 190, i / 7), u = pr(tt, 1.4 + i * .75, .4); if (u <= 0) return;
      const sw = S(tt * 2 + i) * 3, y0 = 230 + 18 * S(x / 300), hang = 60 + (i % 2) * 150;
      X.save(); X.strokeStyle = '#f1f0ea'; X.lineWidth = 2; X.beginPath(); X.moveTo(x, y0); X.lineTo(x, y0 + hang * back(u)); X.stroke(); X.restore();
      stamp(f, x, y0 + hang + 70, .45 * back(u), sw, 1, i < 3 ? 'gold' : 'white');
      label(n, x, y0 + hang + 185, u, { size: 36, bg: 'white', seed: 180 + i, font: 'KEY' });
      tx(iso(d), x, y0 + hang + 240, { size: 30, font: 'KEY', col: GOLD, a: clamp(u * 2) });
    });
  }

  function people(t) {
    const tt = t - T_PEOPLE;
    sky('ink', [W / 2, 540, 900, .2]);
    sun(W / 2, 600, 280 * back(pr(tt, .1, .5)), t);
    label('🤝 أهم حاجة… الناس', W / 2, 95, pr(tt, .2, .4), { size: 70, bg: 'white', seed: 190, r: -1 });
    const items = [['☕', 'القهوة العربية', 'تراث عالمي في اليونسكو'], ['🏠', 'الكرم والضيافة', '«البيت بيتك»'], ['🧑', 'مجتمع شاب', 'نص الناس تقريبًا تحت 25']];
    items.forEach(([ic, h, s], i) => {
      const u = pr(tt, .8 + i * .7, .45); if (u <= 0) return; const x = W / 2 + (1 - i) * 560, y = 560 + (i === 1 ? -20 : 20);
      sheet(x, y, 460, 520, { n: 'white', seed: 200 + i, r: (i - 1) * 3, sx: back(u, 1.1), rim: 'grey' });
      const a = clamp((u - .3) * 2); stamp(ic, x, y - 110, .6 * back(u), (i - 1) * -6, 1, 'gold');
      tx(h, x, y + 90, { size: 48, a }); tx(s, x, y + 160, { size: 30, font: 'CAP', col: '#444', a, max: 400 });
    });
    for (let i = 0; i < 2; i++) { const u = pr(tt, 1 + i * 2, 6); if (u > 0 && u < 1) bird(lerp(W + 200, -200, u), 260 + i * 120, .3, t, i, true); }
  }

  function cta(t) {
    const tt = t - T_CTA;
    sky('ink');
    // wall of flag stamps
    C.forEach((c, i) => { const col = i % 11, row = Math.floor(i / 11), u = pr(tt, .1 + i * .05, .35); stamp(c.flag, 120 + col * 168, row ? 880 : 120, .5 * back(u), (rnd(i) - .5) * 16, 1, i % 3 ? 'white' : 'gold'); });
    sun(W / 2, 540, 300 * back(pr(tt, .2, .5)), t);
    label('وانت من أنهي دولة؟ 👇', W / 2, 470, pr(tt, .5, .45), { size: 104, bg: 'white', seed: 220, r: -2 });
    label('اكتبها في الكومنتات', W / 2, 640, pr(tt, 1.0, .4), { size: 70, bg: 'gold', seed: 221, r: 1.5 });
    seal('اشترك 🔔', W / 2 + 560, 600, 95, -14, pr(tt, 2.2, .3));
    if (tt > 8.3) { X.fillStyle = `rgba(0,0,0,${clamp((tt - 8.3) / .6)})`; X.fillRect(0, 0, W, H); }
  }

  // ---------------- captions (burned, word by word) ----------------
  const CAPS = (CFG.caps || []).map(([a, b, s]) => ({ a, b, w: s.split(/\s+/).filter(Boolean) }));
  function captions(t) {
    const c = CAPS.find(c => t >= c.a - .05 && t <= c.b + .35); if (!c) return;
    const fade = clamp((t - c.a + .05) / .15) * (1 - clamp((t - c.b - .15) / .2));
    // weight each word by its length; reveal up to the current one
    const L = c.w.map(w => w.length + 2), tot = L.reduce((a, b) => a + b, 0); let acc = 0; const lit = c.w.map((_, i) => { const s0 = c.a + (c.b - c.a) * acc / tot; acc += L[i]; return t >= s0 - .02; });
    const size = 42, font = 'KEY'; X.save(); X.font = `${size}px ${font}, "Noto Color Emoji"`; X.direction = 'rtl';
    const sp = X.measureText(' ').width, ws = c.w.map(w => X.measureText(w).width), total = ws.reduce((a, b) => a + b, 0) + sp * (ws.length - 1);
    const k = Math.min(1, 1300 / total), bw = total * k + 60, x0 = W / 2 + total * k / 2, y = 1030;
    X.globalAlpha = fade; X.fillStyle = 'rgba(12,12,12,.78)'; X.beginPath(); X.roundRect(W / 2 - bw / 2, y - 34, bw, 66, 14); X.fill();
    X.textAlign = 'right'; X.textBaseline = 'middle'; let x = x0;
    c.w.forEach((w, i) => { X.save(); X.translate(x, y + 2); X.scale(k, k); X.fillStyle = lit[i] ? (lit[i + 1] === false || i === c.w.length - 1 ? GOLD : '#f4f3ee') : 'rgba(244,243,238,.38)'; X.fillText(w, 0, 0); X.restore(); x -= (ws[i] + sp) * k; });
    X.restore();
  }


  // ---------------- YouTube cover (render(-1)) ----------------
  function cover() {
    sky('ink', [700, 560, 900, .35]);
    // stamps scattered behind
    [[0, 90, 120, -12], [5, 250, 90, 8], [12, 1840, 120, 10], [21, 1700, 105, -8], [16, 1830, 330, -6], [10, 90, 330, 7]].forEach(([i, x, y, r]) => stamp(C[i].flag, x, y, .55, r, 1, i % 2 ? 'white' : 'gold'));
    sun(720, 560, 400, 0, 'white');
    // the Arab world cut from gold paper, lifted off the page
    const Pj = d3.geoMercator().fitExtent([[300, 230], [1140, 800]], ARAB), path = d3.geoPath(Pj, X);
    X.save(); shade(1.4, 10, 22); X.beginPath(); path(ARAB); X.lineWidth = 14; X.strokeStyle = '#f1f0ea'; X.lineJoin = 'round'; X.stroke(); X.fillStyle = pat('gold'); X.fill(); X.restore();
    X.beginPath(); path(ARAB); X.fillStyle = pat('gold'); X.fill(); X.beginPath(); path(borders); X.save(); X.clip && 0; X.restore();
    C.forEach(c => { X.beginPath(); path(c.fc); X.strokeStyle = 'rgba(60,40,0,.55)'; X.lineWidth = 1.6; X.stroke(); });
    // landmarks
    spr('pyramids', { x: 330, y: 1095, s: 1.1 });
    spr('camel', { x: 760, y: 1085, s: .62 });
    spr('palm', { x: 1010, y: 1090, s: .8 });
    spr('burj', { x: 1150, y: 1095, s: 1.25 });
    ground(1035, 'ink', 300, -.01);
    // headline
    label('22 دولة عربية', 1440, 300, 1, { size: 136, bg: 'white', seed: 301, r: -3, pad: .4 });
    label('في 4 دقايق ⏱️', 1480, 510, 1, { size: 104, bg: 'gold', seed: 302, r: 2.5, pad: .4 });
    label('مين الأكبر؟ 👀', 1450, 715, 1, { size: 84, bg: 'ink', col: '#f1f0ea', seed: 303, r: -2, pad: .4 });
    seal('Geo عربي', 1760, 940, 95, -12, 1);
  }

  // ---------------- composition + torn-paper chapter transitions ----------------
  const fns = [intro, bigPicture, tour, ranking, compare, langs, history, people, cta];
  const chapterAt = t => { let i = 0; while (i + 1 < CHAPTERS.length && t >= CHAPTERS[i + 1]) i++; return i; };
  const B1 = mk(W, H), B2 = mk(W, H);
  const into = (c, fn) => { const k = X; X = c.g; X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.clearRect(0, 0, W, H); X.save(); fn(); X.restore(); for (const n in PAT) delete PAT[n]; X = k; for (const n in PAT) delete PAT[n]; };
  const TD = .8;
  function tear(u, a, b, seed) {
    const y = lerp(H + 300, -420, io(u)); X.drawImage(a, 0, 0);
    X.save(); X.beginPath(); X.moveTo(-10, H + 10); for (let x = -10; x <= W + 10; x += 8) X.lineTo(x, y + 200 - .08 * (x - W / 2) + rough(x, seed)); X.lineTo(W + 10, H + 10); X.clip(); X.drawImage(b, 0, 0); X.restore();
    for (const [n, d0, d1, s] of [['ink', -60, 160, seed + 31], ['white', -6, 212, seed + 44], ['gold', 0, 200, seed + 45]]) {
      X.beginPath(); for (let x = -10; x <= W + 10; x += 8) X.lineTo(x, y + d0 - .08 * (x - W / 2) + rough(x, s)); for (let x = W + 10; x >= -10; x -= 8) X.lineTo(x, y + d1 - .08 * (x - W / 2) + rough(x, s + 3)); X.closePath();
      X.save(); if (n !== 'white') shade(.6, 0, 6); X.fillStyle = pat(n); X.fill(); X.restore(); noShade();
    }
    ribbon(W / 2, y + 100, -4.6, .9, u * 600);
  }
  let GRAIN = null, VIG = null;
  function render(t) {
    NOW = Math.max(0, t); X = OUTX; X.setTransform(1, 0, 0, 1, 0, 0); X.globalAlpha = 1; X.globalCompositeOperation = 'source-over'; X.imageSmoothingQuality = 'high';
    if (!GRAIN) { GRAIN = noiseCanvas(1100, 700, 77, 20, 235); VIG = mk(W, H); const g = VIG.g, r = g.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); r.addColorStop(0, 'rgba(0,0,0,0)'); r.addColorStop(1, 'rgba(0,0,0,.42)'); g.fillStyle = r; g.fillRect(0, 0, W, H); }
    if (t < 0) { cover(); X.drawImage(VIG, 0, 0); X.save(); X.globalCompositeOperation = 'overlay'; X.globalAlpha = .12; X.drawImage(GRAIN, 0, 0, W + 200, H + 200); X.restore(); return; }
    const i = chapterAt(t), nx = CHAPTERS[i + 1], pv = CHAPTERS[i];
    if (nx != null && t > nx - TD / 2) { into(B1, () => fns[i](t)); into(B2, () => fns[i + 1](Math.max(t, nx))); tear((t - nx + TD / 2) / TD, B1, B2, i * 17); }
    else if (i > 0 && t < pv + TD / 2) { into(B1, () => fns[i - 1](Math.min(t, pv - .001))); into(B2, () => fns[i](t)); tear((t - pv + TD / 2) / TD, B1, B2, (i - 1) * 17); }
    else fns[i](t);
    X.setTransform(1, 0, 0, 1, 0, 0); captions(t);
    X.drawImage(VIG, 0, 0); X.save(); X.globalCompositeOperation = 'overlay'; X.globalAlpha = .12; const g = Math.floor(t * 15); X.drawImage(GRAIN, -Math.floor(rnd(g) * 150), -Math.floor(rnd(g + .5) * 150), W + 200, H + 200); X.restore();
  }
  window.SCENE = { render, duration: D, cues };
})();
