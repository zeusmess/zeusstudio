/* Shared drawing engine for the geography series. Exposes window.G.
   Needs d3, topojson, window.__CFG and window.__DATA ({countries, land}). */
(() => {
  const cv = document.getElementById('c');
  const W = cv.width, H = cv.height, TAU = Math.PI * 2;
  const CFG = window.__CFG, DATA = window.__DATA;
  const ctx = cv.getContext('2d');

  const countries = topojson.feature(DATA.countries, DATA.countries.objects.countries);
  const borders = topojson.mesh(DATA.countries, DATA.countries.objects.countries, (a, b) => a !== b);
  const land = topojson.feature(DATA.land, DATA.land.objects.land);
  const grat = d3.geoGraticule10();
  const byId = id => countries.features.find(f => +f.id === +id);

  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const seg = (t, a, b) => clamp((t - a) / (b - a));
  const E = {
    inOut: t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2,
    out: t => 1 - Math.pow(1 - t, 3),
    in: t => t * t * t,
    outQuint: t => 1 - Math.pow(1 - t, 5),
    inOutSine: t => -(Math.cos(Math.PI * t) - 1) / 2,
    outExpo: t => t >= 1 ? 1 : 1 - Math.pow(2, -10 * t),
    inExpo: t => t <= 0 ? 0 : Math.pow(2, 10 * t - 10),
    inOutExpo: t => t <= 0 ? 0 : t >= 1 ? 1 : t < .5 ? Math.pow(2, 20 * t - 10) / 2 : (2 - Math.pow(2, -20 * t + 10)) / 2,
    outBack: t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); },
    outElastic: x => x === 0 ? 0 : x === 1 ? 1 : Math.pow(2, -10 * x) * Math.sin((x * 10 - .75) * (TAU / 3)) + 1,
    outBounce: x => { const n = 7.5625, d = 2.75; if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + .75; if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + .9375; return n * (x -= 2.625 / d) * x + .984375; },
  };
  const expLerp = (a, b, p) => a * Math.pow(b / a, p);
  function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const hash = (i, j = 0) => { let h = Math.imul(i * 374761393 + j * 668265263, 1274126177); h ^= h >>> 13; h = Math.imul(h, 1103515245); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
  const fmt = n => Math.round(n).toLocaleString('en-US');
  const LRI = '⁦', PDI = '⁩';
  const iso = s => LRI + s + PDI; // keep numbers/latin runs intact inside Arabic text

  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function txt(s, x, y, o = {}) {
    const { size = 64, weight = 900, color = '#fff', stroke = 0, strokeColor = 'rgba(0,0,0,.85)', align = 'center', alpha = 1,
      scale = 1, glow = 0, glowColor = color, maxW = 0, shadow = true, rot = 0 } = o;
    if (alpha <= 0.001) return 0;
    ctx.save(); ctx.globalAlpha *= clamp(alpha);
    ctx.translate(x, y); if (rot) ctx.rotate(rot); ctx.scale(scale, scale);
    ctx.font = `${weight} ${size}px "Cairo", "Noto Color Emoji"`;
    ctx.textAlign = align; ctx.textBaseline = 'middle'; ctx.direction = 'rtl';
    let w = ctx.measureText(s).width;
    if (maxW && w > maxW) { const k = maxW / w; ctx.scale(k, k); w = maxW; }
    if (shadow) { ctx.shadowColor = 'rgba(0,0,0,.65)'; ctx.shadowBlur = 18; ctx.shadowOffsetY = 6; }
    if (stroke) { ctx.lineJoin = 'round'; ctx.lineWidth = stroke; ctx.strokeStyle = strokeColor; ctx.strokeText(s, 0, 0); }
    ctx.shadowColor = 'transparent';
    if (glow) { ctx.shadowColor = glowColor; ctx.shadowBlur = glow; ctx.shadowOffsetY = 0; }
    ctx.fillStyle = color; ctx.fillText(s, 0, 0);
    ctx.restore();
    return w;
  }
  function measure(s, size, weight = 900) { ctx.save(); ctx.font = `${weight} ${size}px "Cairo", "Noto Color Emoji"`; ctx.direction = 'rtl'; const w = ctx.measureText(s).width; ctx.restore(); return w; }
  function env(t, tIn, tOut, dIn = .45, dOut = .3) {
    const pi = seg(t, tIn, tIn + dIn), po = tOut == null ? 0 : seg(t, tOut - dOut, tOut);
    return { a: E.out(pi) * (1 - po), s: lerp(.55, 1, E.outBack(pi)) * lerp(1, .9, po), dy: (1 - E.out(pi)) * 50 - po * 30, on: pi > 0 && po < 1, p: pi };
  }
  function chip(s, x, y, o = {}) {
    const { size = 40, bg = 'rgba(10,18,40,.72)', border = 'rgba(255,255,255,.22)', color = '#fff', alpha = 1, scale = 1, pad = 30, weight = 800, accent = null } = o;
    if (alpha <= 0.001) return;
    const raw = measure(s, size, weight) + pad * 2, k = Math.min(1, 1000 / raw), w = raw * k, h = size * 1.75 * k;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(scale, scale);
    ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10;
    rr(-w / 2, -h / 2, w, h, h / 2); ctx.fillStyle = bg; ctx.fill();
    ctx.shadowColor = 'transparent'; ctx.lineWidth = 2.5; ctx.strokeStyle = border; ctx.stroke();
    if (accent) { const g = ctx.createLinearGradient(-w / 2, 0, w / 2, 0); g.addColorStop(0, accent[0]); g.addColorStop(1, accent[1]); ctx.strokeStyle = g; ctx.lineWidth = 3.5; ctx.stroke(); }
    ctx.restore();
    txt(s, x, y + size * 0.04 * k, { size: size * scale * k, weight, color, alpha, shadow: false });
  }
  // big headline with a coloured marker behind it
  function marker(s, x, y, t, t0, o = {}) {
    const { size = 110, colors = ['#ffcc00', '#ff8a00'], textColor = '#111', rot = -.02, alpha = 1, hide = 0 } = o;
    const e = env(t, t0, null, .5), a = e.a * alpha * (1 - hide), y0 = y + e.dy - hide * 40;
    if (a <= 0) return;
    const raw = measure(s, size) + 70, k = Math.min(1, 1000 / raw), w = raw * k;
    ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y0); ctx.scale(e.s, e.s); ctx.rotate(rot);
    const mw = w * E.out(seg(t, t0 + .2, t0 + .65)); rr(w / 2 - mw, -size * .63 * k, mw, size * 1.26 * k, 24);
    const g = ctx.createLinearGradient(-w / 2, 0, w / 2, 0); g.addColorStop(0, colors[0]); g.addColorStop(1, colors[1]); ctx.fillStyle = g; ctx.fill(); ctx.restore();
    txt(s, x, y0 + 4 * k, { size: size * k, color: textColor, alpha: a, scale: e.s, shadow: false, rot });
  }
  // glass card
  function panel(x, y, w, h, o = {}) {
    const { alpha = 1, scale = 1, accent = ['#4fd1ff', '#b36bff'], r = 40, fill = ['rgba(22,30,62,.94)', 'rgba(10,14,32,.94)'] } = o;
    if (alpha <= 0) return;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(scale, scale);
    ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 18;
    rr(-w / 2, -h / 2, w, h, r); const g = ctx.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, fill[0]); g.addColorStop(1, fill[1]); ctx.fillStyle = g; ctx.fill();
    ctx.shadowColor = 'transparent';
    if (accent) { const bg = ctx.createLinearGradient(-w / 2, 0, w / 2, 0); bg.addColorStop(0, accent[0]); bg.addColorStop(1, accent[1]); ctx.strokeStyle = bg; ctx.lineWidth = 4; ctx.stroke(); }
    ctx.restore();
  }

  // ---------- pre-rendered layers ----------
  const off = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const BG = off(W + 200, H + 200);
  (() => {
    const g = BG.getContext('2d'), R = rng(7);
    const lg = g.createLinearGradient(0, 0, 0, BG.height); lg.addColorStop(0, '#02040d'); lg.addColorStop(.5, '#050a1f'); lg.addColorStop(1, '#02030a');
    g.fillStyle = lg; g.fillRect(0, 0, BG.width, BG.height);
    for (const [x, y, r, c] of [[200, 300, 700, 'rgba(110,60,200,0.20)'], [950, 650, 650, 'rgba(30,110,220,0.18)'], [300, 1500, 800, 'rgba(200,60,140,0.12)'], [900, 1800, 600, 'rgba(40,160,200,0.14)']]) {
      const rg = g.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, c); rg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = rg; g.fillRect(0, 0, BG.width, BG.height);
    }
    for (let i = 0; i < 1400; i++) {
      const x = R() * BG.width, y = R() * BG.height, s = Math.pow(R(), 6) * 2.4 + .35;
      const hue = R() < .2 ? 'rgba(170,200,255,' : R() < .1 ? 'rgba(255,220,180,' : 'rgba(255,255,255,';
      g.fillStyle = hue + (.35 + R() * .6) + ')'; g.beginPath(); g.arc(x, y, s, 0, TAU); g.fill();
    }
  })();
  const TWINK = (() => { const R = rng(11), a = []; for (let i = 0; i < 90; i++) a.push({ x: R() * W, y: R() * H, s: 1 + R() * 2.2, ph: R() * TAU, sp: 1 + R() * 3 }); return a; })();
  const GRAIN = [0, 1, 2, 3].map(k => { const c = off(540, 960), g = c.getContext('2d'), id = g.createImageData(540, 960), R = rng(100 + k); for (let i = 0; i < id.data.length; i += 4) { const v = R() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); return c; });

  function background(t, dim = 0) {
    ctx.drawImage(BG, -100 + Math.sin(t * .11) * 40 - t * 2, -100 + Math.cos(t * .09) * 30);
    for (const s of TWINK) {
      const a = .3 + .7 * (.5 + .5 * Math.sin(t * s.sp + s.ph)); ctx.fillStyle = `rgba(255,255,255,${a * .9})`; ctx.beginPath(); ctx.arc(s.x, s.y, s.s, 0, TAU); ctx.fill();
      if (s.s > 2.6) { ctx.strokeStyle = `rgba(200,220,255,${a * .5})`; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(s.x - 10 * a, s.y); ctx.lineTo(s.x + 10 * a, s.y); ctx.moveTo(s.x, s.y - 10 * a); ctx.lineTo(s.x, s.y + 10 * a); ctx.stroke(); }
    }
    if (dim) { ctx.fillStyle = `rgba(0,0,0,${dim})`; ctx.fillRect(0, 0, W, H); }
  }
  function post(t) {
    const vg = ctx.createRadialGradient(W / 2, H / 2, H * .25, W / 2, H / 2, H * .75);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.5)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    const k = Math.floor(t * 30) % 4;
    ctx.save(); ctx.globalAlpha = .055; ctx.globalCompositeOperation = 'overlay';
    ctx.drawImage(GRAIN[k], -(k * 37 % 60), -(k * 53 % 60), W + 120, H + 120); ctx.restore();
  }
  function flash(a, color = '255,255,255') { if (a > 0) { ctx.fillStyle = `rgba(${color},${clamp(a)})`; ctx.fillRect(0, 0, W, H); } }
  function shake(t, amt) { return [(hash(Math.floor(t * 60), 1) - .5) * amt, (hash(Math.floor(t * 60), 2) - .5) * amt]; }

  // ---------- maps ----------
  const landGrad = (x0, y0, x1, y1) => { const g = ctx.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, '#52c48a'); g.addColorStop(.5, '#2e9a68'); g.addColorStop(1, '#1f7550'); return g; };
  function ortho(st) {
    return d3.geoOrthographic().scale(st.r).translate([st.cx, st.cy]).rotate([-st.center[0], -st.center[1], st.gamma || 0])
      .clipAngle(90).clipExtent([[-20, -20], [W + 20, H + 20]]).precision(st.r > 3000 ? .25 : .5);
  }
  // globe; o.hl = [{f, a, c:[c0,c1], stroke}]
  function globe(st, o = {}) {
    const { cx, cy, r } = st, P = ortho(st), path = d3.geoPath(P, ctx);
    if (r < 4000) {
      const g = ctx.createRadialGradient(cx, cy, r * .96, cx, cy, r * 1.3);
      g.addColorStop(0, 'rgba(110,190,255,.55)'); g.addColorStop(.2, 'rgba(80,160,255,.2)'); g.addColorStop(1, 'rgba(40,100,255,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, r * 1.3, 0, TAU); ctx.fill();
    }
    let g = ctx.createRadialGradient(cx - r * .35, cy - r * .4, r * .05, cx, cy, r);
    g.addColorStop(0, '#2f8fe0'); g.addColorStop(.55, '#0f4f9e'); g.addColorStop(1, '#051d47');
    ctx.beginPath(); path({ type: 'Sphere' }); ctx.fillStyle = g; ctx.fill();
    ctx.beginPath(); path(grat); ctx.strokeStyle = 'rgba(255,255,255,.075)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.beginPath(); path(land); ctx.fillStyle = landGrad(cx - r, cy - r, cx + r, cy + r); ctx.fill();
    ctx.strokeStyle = 'rgba(190,255,220,.45)'; ctx.lineWidth = clamp(r / 500, .8, 2.4); ctx.stroke();
    for (const h of o.hl || []) hlShape(path, h, cx, cy, r);
    if (o.extra) o.extra(path, P);
    ctx.beginPath(); path(borders); ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = clamp(r / 700, .6, 2); ctx.stroke();
    g = ctx.createRadialGradient(cx - r * .35, cy - r * .4, r * .02, cx, cy, r * 1.02);
    g.addColorStop(0, 'rgba(255,255,255,.16)'); g.addColorStop(.35, 'rgba(255,255,255,0)'); g.addColorStop(.8, 'rgba(0,8,35,.35)'); g.addColorStop(1, 'rgba(0,4,25,.75)');
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.fillStyle = g; ctx.fill();
    if (r < 4000) { ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.strokeStyle = 'rgba(160,215,255,.55)'; ctx.lineWidth = 2.5; ctx.stroke(); }
    if (o.over) o.over(path, P);
    return P;
  }
  function hlShape(path, h, cx = W / 2, cy = H / 2, r = 600) {
    if (!(h.a > 0)) return;
    const c = h.c || ['#ffd86b', '#f0a020'];
    ctx.save(); ctx.globalAlpha = h.a; ctx.beginPath(); path(h.f);
    const hg = ctx.createLinearGradient(cx - r, cy - r, cx + r, cy + r); hg.addColorStop(0, c[0]); hg.addColorStop(1, c[1]);
    if (h.glow) { ctx.shadowColor = c[0]; ctx.shadowBlur = h.glow; }
    ctx.fillStyle = hg; ctx.fill(); ctx.shadowBlur = 0;
    ctx.strokeStyle = h.stroke || 'rgba(255,255,255,.9)'; ctx.lineWidth = h.lw || clamp(r / 400, 1.5, 4); ctx.stroke(); ctx.restore();
  }
  // flat map background (ocean + land + borders) for any projection
  function flatMap(P, o = {}) {
    const path = d3.geoPath(P, ctx);
    const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0d3f80'); g.addColorStop(.5, '#0f4f9e'); g.addColorStop(1, '#0a3570');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.beginPath(); path(grat); ctx.strokeStyle = 'rgba(255,255,255,.08)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.beginPath(); path(land); ctx.fillStyle = landGrad(0, 0, W, H); ctx.globalAlpha = o.landA ?? 1; ctx.fill();
    ctx.strokeStyle = 'rgba(190,255,220,.45)'; ctx.lineWidth = 1.5; ctx.stroke(); ctx.globalAlpha = 1;
    for (const h of o.hl || []) hlShape(path, h, W / 2, H / 2, 700);
    ctx.beginPath(); path(borders); ctx.strokeStyle = 'rgba(255,255,255,.28)'; ctx.lineWidth = 1; ctx.stroke();
    return path;
  }
  // move a feature on the sphere so its centroid goes from c0 to c1 (true-size move)
  function moveFeature(f, c0, c1) {
    const R0 = d3.geoRotation([-c0[0], -c0[1]]), R1 = d3.geoRotation([-c1[0], -c1[1]]);
    const m = p => R1.invert(R0(p));
    const mapC = (c, depth) => depth === 0 ? m(c) : c.map(x => mapC(x, depth - 1));
    const g = f.geometry, depth = g.type === 'Polygon' ? 2 : 3;
    return { type: 'Feature', properties: f.properties, geometry: { type: g.type, coordinates: mapC(g.coordinates, depth) } };
  }

  function ripples(x, y, t, t0, color = '255,70,100', n = 3, maxR = 150, speed = .8) {
    if (t < t0) return;
    for (let k = 0; k < n; k++) {
      const ph = ((t - t0) * speed + k / n) % 1; if ((t - t0) * speed < k / n) continue;
      ctx.beginPath(); ctx.arc(x, y, 14 + ph * maxR, 0, TAU); ctx.strokeStyle = `rgba(${color},${(1 - ph) * .7})`; ctx.lineWidth = 4 * (1 - ph) + 1; ctx.stroke();
    }
  }
  function pin(x, y, p, color = '#ff3b5c', size = 1) {
    if (p <= 0) return;
    const d = E.outBounce(clamp(p)), yy = y - (1 - d) * 260, a = clamp(p * 5);
    ctx.save(); ctx.globalAlpha = a;
    ctx.fillStyle = 'rgba(0,0,0,.45)'; ctx.beginPath(); ctx.ellipse(x, y + 3, 20 * size * d, 7 * size * d, 0, 0, TAU); ctx.fill();
    ctx.translate(x, yy); ctx.scale(size, size); ctx.shadowColor = color; ctx.shadowBlur = 30;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(-8, -18, -30, -34, -30, -60); ctx.arc(0, -60, 30, Math.PI, 0); ctx.bezierCurveTo(30, -34, 8, -18, 0, 0); ctx.closePath();
    const g = ctx.createLinearGradient(-30, -90, 30, 0); g.addColorStop(0, '#ff7a90'); g.addColorStop(1, color); ctx.fillStyle = g; ctx.fill();
    ctx.shadowBlur = 0; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(0, -60, 12, 0, TAU); ctx.fill();
    ctx.restore();
  }
  function badge(t) {
    chip(`${CFG.seriesEmoji || '🌍'} ${CFG.series} • الحلقة ${CFG.episode}`, W / 2, 215, { size: 34, alpha: .95, bg: 'rgba(8,14,34,.6)', accent: ['#4fd1ff', '#b36bff'] });
    if (CFG.handle) txt(CFG.handle, W / 2, H - 150, { size: 30, weight: 800, alpha: .55, shadow: false });
  }
  // floating comment bubbles for the call to action
  function bubbles(t, t0, list, hide = 0, yBase = 1720) {
    list.forEach((s, i) => {
      const st = t0 + i * .32, age = t - st; if (age < 0) return;
      const life = 2.6, p = age / life; if (p > 1) return;
      const side = i % 2 ? 1 : -1, x = W / 2 + side * (150 + hash(i, 3) * 160), y = yBase - p * 520;
      const a = E.out(clamp(p * 5)) * (1 - E.in(seg(p, .7, 1))) * (1 - hide);
      const w = measure(s, 38, 800) + 90;
      ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); const sc = lerp(.6, 1, E.outBack(clamp(p * 5))); ctx.scale(sc, sc);
      ctx.shadowColor = 'rgba(0,0,0,.4)'; ctx.shadowBlur = 20; rr(-w / 2, -36, w, 72, 36); ctx.fillStyle = 'rgba(255,255,255,.95)'; ctx.fill(); ctx.shadowBlur = 0;
      ctx.beginPath(); ctx.moveTo(side * w / 4, 30); ctx.lineTo(side * w / 4 + side * 10, 56); ctx.lineTo(side * w / 4 - side * 18, 34); ctx.fill();
      ctx.fillStyle = `hsl(${hash(i, 9) * 360},70%,55%)`; ctx.beginPath(); ctx.arc(w / 2 - 34, 0, 18, 0, TAU); ctx.fill();
      ctx.restore();
      txt(s, x - 16 * sc, y + 2, { size: 38 * sc, weight: 800, color: '#111', alpha: a, shadow: false });
    });
  }
  function frameReset() {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.clearRect(0, 0, W, H);
  }

  window.G = { W, H, TAU, CFG, ctx, countries, borders, land, grat, byId, clamp, lerp, seg, E, expLerp, rng, hash, fmt, iso, rr, txt, measure, env, chip, marker, panel,
    background, post, flash, shake, ortho, globe, hlShape, flatMap, moveFeature, ripples, pin, badge, bubbles, frameReset, landGrad };
})();
