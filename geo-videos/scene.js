/* Dig-through-the-Earth video scene. Pure function of time: render(t) draws frame at t seconds.
   Runs inside Chromium (Playwright). Needs d3, topojson, window.__CFG, window.__DATA. */
(() => {
  const W = 1080, H = 1920, TAU = Math.PI * 2;
  const CFG = window.__CFG, DATA = window.__DATA;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');

  // ---------- timeline (seconds) ----------
  const T = {
    hookEnd: 3.0, zoomEnd: 6.2, diveEnd: 7.0,
    descStart: 7.0, crustEnd: 8.6, mantleEnd: 10.4, outerEnd: 11.9, coreArrive: 13.2,
    coreLeave: 14.8, ascEnd: 16.8,
    nearStart: 19.6, factsStart: 22.8, factDur: 1.9, ctaStart: 30.4, end: 34.0,
  };
  T.pinDrop = 4.3;
  window.__TL = T;

  // ---------- geo data ----------
  const countries = topojson.feature(DATA.countries, DATA.countries.objects.countries);
  const borders = topojson.mesh(DATA.countries, DATA.countries.objects.countries, (a, b) => a !== b);
  const land = topojson.feature(DATA.land, DATA.land.objects.land);
  const grat = d3.geoGraticule10();
  const homeCountry = countries.features.find(f => +f.id === CFG.city.countryId);
  const HOME = [CFG.city.lon, CFG.city.lat];
  const ANTI = [CFG.anti.lon, CFG.anti.lat];
  const NEAR = [CFG.exit.nearestLon, CFG.exit.nearestLat];
  const START = [HOME[0] - 66, HOME[1] - 22];
  // Approximate Nile course (for the Egypt episode detail layer)
  const NILE = { type: 'MultiLineString', coordinates: [
    [[32.88, 22.0], [32.90, 23.2], [32.90, 24.09], [32.87, 24.98], [32.64, 25.69], [32.72, 26.16], [32.25, 26.05],
     [31.70, 26.55], [31.18, 27.18], [30.75, 28.10], [30.95, 28.70], [31.10, 29.07], [31.25, 29.60], [31.24, 30.04], [31.20, 30.20]],
    [[31.20, 30.20], [30.90, 30.60], [30.62, 31.05], [30.37, 31.46]],
    [[31.20, 30.20], [31.25, 30.70], [31.55, 31.10], [31.84, 31.52]],
  ] };

  // ---------- utils ----------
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
    outBounce: x => { const n = 7.5625, d = 2.75; if (x < 1 / d) return n * x * x; if (x < 2 / d) return n * (x -= 1.5 / d) * x + .75; if (x < 2.5 / d) return n * (x -= 2.25 / d) * x + .9375; return n * (x -= 2.625 / d) * x + .984375; },
  };
  const expLerp = (a, b, p) => a * Math.pow(b / a, p);
  function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const hash = (i, j = 0) => { let h = Math.imul(i * 374761393 + j * 668265263, 1274126177); h ^= h >>> 13; h = Math.imul(h, 1103515245); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
  const LRI = '\u2066', PDI = '\u2069';
  const coordStr = (lat, lon) => `${LRI}${Math.abs(lat).toFixed(2)}°${PDI} ${lat >= 0 ? 'شمالاً' : 'جنوباً'}  •  ${LRI}${Math.abs(lon).toFixed(2)}°${PDI} ${lon >= 0 ? 'شرقاً' : 'غرباً'}`;
  const fmt = n => Math.round(n).toLocaleString('en-US');
  const geoLerp = (a, b, p) => d3.geoInterpolate(a, b)(p);

  function rr(x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }

  function txt(s, x, y, o = {}) {
    const { size = 64, weight = 900, color = '#fff', stroke = 0, strokeColor = 'rgba(0,0,0,.85)', align = 'center', alpha = 1,
      scale = 1, glow = 0, glowColor = color, family = 'Cairo', maxW = 0, shadow = true, rot = 0 } = o;
    if (alpha <= 0.001) return 0;
    ctx.save();
    ctx.globalAlpha *= clamp(alpha);
    ctx.translate(x, y); if (rot) ctx.rotate(rot); ctx.scale(scale, scale);
    ctx.font = `${weight} ${size}px "${family}", "Noto Color Emoji"`;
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
  // entrance/exit envelope for UI elements
  function env(t, tIn, tOut, dIn = .45, dOut = .3) {
    const pi = seg(t, tIn, tIn + dIn), po = tOut == null ? 0 : seg(t, tOut - dOut, tOut);
    return { a: E.out(pi) * (1 - po), s: lerp(.55, 1, E.outBack(pi)) * lerp(1, .9, po), dy: (1 - E.out(pi)) * 50 - po * 30, on: pi > 0 && po < 1 };
  }
  function measure(s, size, weight = 900) { ctx.save(); ctx.font = `${weight} ${size}px "Cairo", "Noto Color Emoji"`; const w = ctx.measureText(s).width; ctx.restore(); return w; }

  // pill / chip
  function chip(s, x, y, o = {}) {
    const { size = 40, bg = 'rgba(10,18,40,.72)', border = 'rgba(255,255,255,.22)', color = '#fff', alpha = 1, scale = 1, pad = 30, weight = 800, accent = null } = o;
    if (alpha <= 0.001) return;
    const w = measure(s, size, weight) + pad * 2, h = size * 1.75;
    ctx.save(); ctx.globalAlpha *= alpha; ctx.translate(x, y); ctx.scale(scale, scale);
    ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10;
    rr(-w / 2, -h / 2, w, h, h / 2); ctx.fillStyle = bg; ctx.fill();
    ctx.shadowColor = 'transparent';
    ctx.lineWidth = 2.5; ctx.strokeStyle = border; ctx.stroke();
    if (accent) { const g = ctx.createLinearGradient(-w / 2, 0, w / 2, 0); g.addColorStop(0, accent[0]); g.addColorStop(1, accent[1]); ctx.strokeStyle = g; ctx.lineWidth = 3.5; ctx.stroke(); }
    ctx.restore();
    txt(s, x, y + size * 0.04, { size: size * scale, weight, color, alpha, shadow: false });
  }

  // ---------- pre-rendered layers ----------
  const off = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  // starfield + nebula
  const BG = off(W + 200, H + 200);
  (() => {
    const g = BG.getContext('2d'), R = rng(7);
    const lg = g.createLinearGradient(0, 0, 0, BG.height); lg.addColorStop(0, '#02040d'); lg.addColorStop(.5, '#050a1f'); lg.addColorStop(1, '#02030a');
    g.fillStyle = lg; g.fillRect(0, 0, BG.width, BG.height);
    const neb = [[200, 300, 700, 'rgba(110,60,200,0.20)'], [950, 650, 650, 'rgba(30,110,220,0.18)'], [300, 1500, 800, 'rgba(200,60,140,0.12)'], [900, 1800, 600, 'rgba(40,160,200,0.14)']];
    for (const [x, y, r, c] of neb) { const rg = g.createRadialGradient(x, y, 0, x, y, r); rg.addColorStop(0, c); rg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = rg; g.fillRect(0, 0, BG.width, BG.height); }
    for (let i = 0; i < 1400; i++) {
      const x = R() * BG.width, y = R() * BG.height, s = Math.pow(R(), 6) * 2.4 + .35;
      const hue = R() < .2 ? 'rgba(170,200,255,' : R() < .1 ? 'rgba(255,220,180,' : 'rgba(255,255,255,';
      g.fillStyle = hue + (.35 + R() * .6) + ')'; g.beginPath(); g.arc(x, y, s, 0, TAU); g.fill();
    }
  })();
  const TWINK = (() => { const R = rng(11), a = []; for (let i = 0; i < 90; i++) a.push({ x: R() * W, y: R() * H, s: 1 + R() * 2.2, ph: R() * TAU, sp: 1 + R() * 3 }); return a; })();
  // film grain
  const GRAIN = [0, 1, 2, 3].map(k => { const c = off(540, 960), g = c.getContext('2d'), id = g.createImageData(540, 960), R = rng(100 + k); for (let i = 0; i < id.data.length; i += 4) { const v = R() * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; } g.putImageData(id, 0, 0); return c; });
  // mantle convection texture
  const MANTLE = off(1000, 1000);
  (() => {
    const g = MANTLE.getContext('2d'), R = rng(23);
    g.fillStyle = '#8a1d07'; g.fillRect(0, 0, 1000, 1000);
    for (let i = 0; i < 420; i++) {
      const x = R() * 1000, y = R() * 1000, r = 20 + R() * 110, hot = R() < .5;
      const rg = g.createRadialGradient(x, y, 0, x, y, r);
      rg.addColorStop(0, hot ? `rgba(255,${120 + R() * 60 | 0},40,${.10 + R() * .18})` : `rgba(60,5,0,${.12 + R() * .2})`);
      rg.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = rg; g.fillRect(0, 0, 1000, 1000);
    }
    g.lineCap = 'round';
    for (let i = 0; i < 70; i++) { // convection streaks
      const cx = 500, cy = 500, r = 150 + R() * 330, a0 = R() * TAU, len = .3 + R() * .8;
      g.strokeStyle = `rgba(255,${150 + R() * 80 | 0},70,${.05 + R() * .12})`; g.lineWidth = 2 + R() * 7;
      g.beginPath(); g.arc(cx, cy, r, a0, a0 + len); g.stroke();
    }
  })();

  // ---------- drawing: background, grain, vignette ----------
  function background(t, dim = 0) {
    const dx = -100 + Math.sin(t * .11) * 40 - t * 2, dy = -100 + Math.cos(t * .09) * 30;
    ctx.drawImage(BG, dx, dy);
    for (const s of TWINK) { const a = .3 + .7 * (.5 + .5 * Math.sin(t * s.sp + s.ph)); ctx.fillStyle = `rgba(255,255,255,${a * .9})`; ctx.beginPath(); ctx.arc(s.x, s.y, s.s, 0, TAU); ctx.fill();
      if (s.s > 2.6) { ctx.strokeStyle = `rgba(200,220,255,${a * .5})`; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(s.x - 10 * a, s.y); ctx.lineTo(s.x + 10 * a, s.y); ctx.moveTo(s.x, s.y - 10 * a); ctx.lineTo(s.x, s.y + 10 * a); ctx.stroke(); } }
    if (dim) { ctx.fillStyle = `rgba(0,0,0,${dim})`; ctx.fillRect(0, 0, W, H); }
  }
  function post(t) {
    const vg = ctx.createRadialGradient(W / 2, H / 2, H * .25, W / 2, H / 2, H * .75);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.55)');
    ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    const k = Math.floor(t * 30) % 4;
    ctx.save(); ctx.globalAlpha = .055; ctx.globalCompositeOperation = 'overlay';
    ctx.drawImage(GRAIN[k], -(k * 37 % 60), -(k * 53 % 60), W + 120, H + 120); ctx.restore();
  }
  function flash(a, color = '255,255,255') { if (a > 0) { ctx.fillStyle = `rgba(${color},${clamp(a)})`; ctx.fillRect(0, 0, W, H); } }

  // ---------- globe ----------
  function projection(st) {
    return d3.geoOrthographic().scale(st.r).translate([st.cx, st.cy]).rotate([-st.center[0], -st.center[1], st.gamma || 0])
      .clipAngle(90).clipExtent([[-20, -20], [W + 20, H + 20]]).precision(st.r > 3000 ? .25 : .5);
  }
  const visible = (st, p) => d3.geoDistance(p, st.center) < Math.PI / 2 - 0.02;
  function globe(st, o = {}) {
    const { cx, cy, r } = st, P = projection(st), path = d3.geoPath(P, ctx);
    // atmosphere glow
    if (r < 4000) {
      const g = ctx.createRadialGradient(cx, cy, r * .96, cx, cy, r * 1.3);
      g.addColorStop(0, 'rgba(110,190,255,.55)'); g.addColorStop(.2, 'rgba(80,160,255,.2)'); g.addColorStop(1, 'rgba(40,100,255,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, r * 1.3, 0, TAU); ctx.fill();
    }
    // ocean
    let g = ctx.createRadialGradient(cx - r * .35, cy - r * .4, r * .05, cx, cy, r);
    g.addColorStop(0, '#2f8fe0'); g.addColorStop(.55, '#0f4f9e'); g.addColorStop(1, '#051d47');
    ctx.beginPath(); path({ type: 'Sphere' }); ctx.fillStyle = g; ctx.fill();
    // ocean sheen bands
    ctx.beginPath(); path(grat); ctx.strokeStyle = 'rgba(255,255,255,.075)'; ctx.lineWidth = 1; ctx.stroke();
    // land
    ctx.beginPath(); path(land);
    g = ctx.createLinearGradient(cx - r, cy - r, cx + r, cy + r); g.addColorStop(0, '#52c48a'); g.addColorStop(.5, '#2e9a68'); g.addColorStop(1, '#1f7550');
    ctx.fillStyle = g; ctx.fill();
    ctx.strokeStyle = 'rgba(190,255,220,.45)'; ctx.lineWidth = clamp(r / 500, .8, 2.4); ctx.stroke();
    if (o.hl && o.hlA > 0) {
      ctx.save(); ctx.globalAlpha = o.hlA; ctx.beginPath(); path(o.hl);
      const hg = ctx.createLinearGradient(cx - r, cy - r, cx + r, cy + r); hg.addColorStop(0, '#ffd86b'); hg.addColorStop(1, '#f0a020');
      ctx.fillStyle = hg; ctx.fill(); ctx.strokeStyle = '#fff3c4'; ctx.lineWidth = clamp(r / 400, 1.5, 4); ctx.stroke(); ctx.restore();
    }
    if (o.nileA > 0) {
      ctx.save(); ctx.globalAlpha = o.nileA; ctx.beginPath(); path(NILE); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.strokeStyle = 'rgba(40,140,255,.6)'; ctx.lineWidth = clamp(r / 300, 2, 14); ctx.stroke();
      ctx.strokeStyle = '#7fd3ff'; ctx.lineWidth = clamp(r / 700, 1, 5); ctx.stroke(); ctx.restore();
    }
    ctx.beginPath(); path(borders); ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = clamp(r / 700, .6, 2); ctx.stroke();
    // shading: light from upper-left, limb darkening, specular
    g = ctx.createRadialGradient(cx - r * .35, cy - r * .4, r * .02, cx, cy, r * 1.02);
    g.addColorStop(0, 'rgba(255,255,255,.16)'); g.addColorStop(.35, 'rgba(255,255,255,0)'); g.addColorStop(.8, 'rgba(0,8,35,.35)'); g.addColorStop(1, 'rgba(0,4,25,.75)');
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.fillStyle = g; ctx.fill();
    if (r < 4000) { ctx.beginPath(); ctx.arc(cx, cy, r, 0, TAU); ctx.strokeStyle = 'rgba(160,215,255,.55)'; ctx.lineWidth = 2.5; ctx.stroke(); }
    return P;
  }

  // pin + ripples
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
    ctx.translate(x, yy); ctx.scale(size, size);
    ctx.shadowColor = color; ctx.shadowBlur = 30;
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(-8, -18, -30, -34, -30, -60); ctx.arc(0, -60, 30, Math.PI, 0); ctx.bezierCurveTo(30, -34, 8, -18, 0, 0); ctx.closePath();
    const g = ctx.createLinearGradient(-30, -90, 30, 0); g.addColorStop(0, '#ff7a90'); g.addColorStop(1, color); ctx.fillStyle = g; ctx.fill();
    ctx.shadowBlur = 0; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(0, -60, 12, 0, TAU); ctx.fill();
    ctx.restore();
  }
  function glowDot(x, y, r, color, a = 1) { ctx.save(); ctx.globalAlpha = a; const g = ctx.createRadialGradient(x, y, 0, x, y, r * 4); g.addColorStop(0, color); g.addColorStop(.25, color.replace(/[\d.]+\)$/, '.5)')); g.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, r * 4, 0, TAU); ctx.fill(); ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, r * .6, 0, TAU); ctx.fill(); ctx.restore(); }

  // ---------- header badge ----------
  function badge(t) {
    const a = 1 - seg(t, T.end - .3, T.end) * 0;
    chip(`🌍 ${CFG.series} • الحلقة ${CFG.episode}`, W / 2, 215, { size: 34, alpha: a * .95, bg: 'rgba(8,14,34,.6)', accent: ['#4fd1ff', '#b36bff'] });
  }

  // ================= SCENES =================
  // S1+S2+S3: globe hook, zoom to city, dive
  function globeState(t) {
    if (t < T.hookEnd) {
      const p = E.inOutSine(seg(t, 0, T.hookEnd));
      return { cx: W / 2, cy: 1180, r: lerp(400, 430, p), center: geoLerp(START, [HOME[0] - 20, HOME[1] - 8], p) };
    }
    if (t < T.zoomEnd) {
      const p = seg(t, T.hookEnd, T.zoomEnd), pe = E.inOut(p);
      return { cx: W / 2, cy: lerp(1180, 1040, E.inOut(p)), r: expLerp(430, 2900, E.inOutExpo(p) * .85 + pe * .15), center: geoLerp([HOME[0] - 20, HOME[1] - 8], HOME, E.out(clamp(p * 1.25))) };
    }
    const p = seg(t, T.zoomEnd, T.diveEnd);
    return { cx: W / 2, cy: 1040, r: expLerp(2900, 140000, E.inExpo(p)), center: HOME };
  }
  function sceneIntro(t) {
    background(t);
    const st = globeState(t);
    const zoomP = seg(t, T.hookEnd, T.zoomEnd);
    const P = globe(st, { hl: homeCountry, hlA: E.out(seg(t, 3.6, 4.6)) * .85, nileA: seg(st.r, 1200, 2200) });
    const [x, y] = P(HOME);
    if (t > T.hookEnd + .4) {
      if (st.r > 900 && t < T.zoomEnd + .1) {
        const c = d3.geoCentroid(homeCountry), [ex, ey] = P([c[0] + 1.2, c[1] - 1]);
        txt(CFG.city.countryName, ex, ey, { size: 46 * clamp(st.r / 2000, .7, 1.1), weight: 900, color: '#5a3a00', alpha: E.out(seg(t, 4.2, 4.8)) * (1 - seg(t, 5.9, 6.2)), shadow: false });
      }
      glowDot(x, y, 10, 'rgba(255,90,120,1)', E.out(seg(t, T.pinDrop - .2, T.pinDrop)));
      ripples(x, y, t, T.pinDrop + .35, '255,80,110', 3, 170);
      pin(x, y, seg(t, T.pinDrop, T.pinDrop + .7), '#ff2d55', 1.25);
    }
    // ---- hook text ----
    const lines = [
      { s: 'لو حفرت حفرة من بيتك', t: .15, y: 400, size: 72, color: '#fff' },
      { s: `في ${CFG.city.name} ${CFG.city.flag}`, t: .55, y: 500, size: 88, color: '#fff' },
      { s: 'وكمّلت لحد الناحية التانية…', t: 1.0, y: 600, size: 62, color: '#d6e4ff' },
    ];
    const hide = seg(t, T.hookEnd - .05, T.hookEnd + .35);
    for (const L of lines) { const e = env(t, L.t, null); txt(L.s, W / 2, L.y + e.dy - hide * 60, { size: L.size, color: L.color, alpha: e.a * (1 - hide), scale: e.s, stroke: 10, maxW: 960 }); }
    { // punchline with marker highlight
      const e = env(t, 1.55, null, .5), a = e.a * (1 - hide), y0 = 745 + e.dy - hide * 60;
      if (a > 0) {
        const w = measure('هتطلع فين؟ 🤯', 124) + 70;
        ctx.save(); ctx.globalAlpha = a; ctx.translate(W / 2, y0); ctx.scale(e.s, e.s); ctx.rotate(-.025);
        const mw = w * E.out(seg(t, 1.75, 2.2));
        rr(w / 2 - mw, -78, mw, 156, 26); const g = ctx.createLinearGradient(-w / 2, 0, w / 2, 0); g.addColorStop(0, '#ffcc00'); g.addColorStop(1, '#ff8a00'); ctx.fillStyle = g; ctx.fill(); ctx.restore();
        txt('هتطلع فين؟ 🤯', W / 2, y0 + 4, { size: 124, color: '#111', alpha: a, scale: e.s, shadow: false, rot: -.025 });
      }
    }
    // ---- zoom captions ----
    {
      const e = env(t, 3.45, T.zoomEnd, .45, .3);
      chip(`📍 نقطة البداية: ${CFG.city.name}`, W / 2, 360 + e.dy, { size: 50, alpha: e.a, scale: e.s, accent: ['#ff2d55', '#ffcc00'] });
      // coordinates typewriter
      const coord = coordStr(CFG.city.lat, CFG.city.lon);
      const n = seg(t, 4.7, 5.5) > 0 ? coord.length : 0;
      const e2 = env(t, 4.65, T.zoomEnd, .3, .3);
      if (n > 0) chip(coord, W / 2, 470 + e2.dy, { size: 36, alpha: e2.a, scale: e2.s, weight: 700, bg: 'rgba(0,0,0,.55)' });
    }
    // dive: tunnel rings and "drilling" caption
    if (t > T.zoomEnd) {
      const p = seg(t, T.zoomEnd, T.diveEnd);
      ctx.save();
      for (let k = 0; k < 9; k++) {
        const ph = (p * 2.2 + k / 9) % 1, r = Math.pow(ph, 2.2) * 1400;
        ctx.strokeStyle = `rgba(255,200,120,${(1 - ph) * .35 * p})`; ctx.lineWidth = 10 * ph + 2;
        ctx.beginPath(); ctx.arc(W / 2, 1040, r, 0, TAU); ctx.stroke();
      }
      ctx.restore();
      const e = env(t, T.zoomEnd + .05, T.diveEnd, .3, .2);
      txt('⛏️ يلا نحفر!', W / 2, 520 + e.dy, { size: 96, alpha: e.a, scale: e.s, stroke: 12, color: '#ffd23f' });
      flash(E.in(seg(t, T.diveEnd - .3, T.diveEnd)) * .9, '255,236,200');
    }
  }

  // ---------- S4: cross-section journey ----------
  const XC = { x: W / 2, y: 1030, R: 470 };
  const RE = 6371, RAD = { crust: 6336, mantle: 3480, outer: 1221 };
  const rpx = km => XC.R * km / RE;
  // traveled distance (km, 0..12742) vs time
  function traveled(t) {
    const K = [[T.descStart, 0], [T.crustEnd, 35], [T.mantleEnd, 2890], [T.outerEnd, 5150], [T.coreArrive, 6371], [T.coreLeave, 6371], [T.ascEnd, 12742]];
    if (t <= K[0][0]) return 0; if (t >= K[K.length - 1][0]) return 12742;
    for (let i = 0; i < K.length - 1; i++) { const [t0, d0] = K[i], [t1, d1] = K[i + 1]; if (t <= t1) { const p = (t - t0) / (t1 - t0); const pe = i === 5 ? E.inOutSine(p) * .7 + p * .3 : i === 4 ? 1 : (E.inOutSine(p) * .45 + p * .55); return lerp(d0, d1, pe); } }
    return 12742;
  }
  function tempAt(depth) { // depth from nearest surface, km -> °C (approx.)
    const K = [[0, 20], [35, 600], [410, 1500], [660, 1900], [2890, 3700], [5150, 5000], [6371, 5200]];
    for (let i = 0; i < K.length - 1; i++) if (depth <= K[i + 1][0]) return lerp(K[i][1], K[i + 1][1], (depth - K[i][0]) / (K[i + 1][0] - K[i][0]));
    return 5200;
  }
  function layerAt(rkm) { return rkm > RAD.crust ? 0 : rkm > RAD.mantle ? 1 : rkm > RAD.outer ? 2 : 3; }
  const LAYERS = [
    { name: 'القشرة الأرضية', sub: 'اللي إحنا عايشين عليها • سُمكها ~35 كم بس', color: '#c8a27a', emoji: '🪨' },
    { name: 'الوشاح', sub: '2,900 كم صخر سخن بيتحرك ببطء شديد', color: '#ff7a3d', emoji: '🌋' },
    { name: 'اللب الخارجي', sub: 'بحر حديد سايل • هو اللي بيعمل مغناطيسية الأرض 🧲', color: '#ffb02e', emoji: '🔥' },
    { name: 'اللب الداخلي', sub: 'كورة حديد صلبة • ضغطها 3.6 مليون ضغط جوي', color: '#fff1a8', emoji: '☀️' },
  ];
  function heatColor(T0) { const p = clamp(T0 / 5200); const r = 255, g = Math.round(lerp(210, 60, Math.min(1, p * 1.3)) + p * p * 160), b = Math.round(lerp(120, 20, p) + p * p * p * 180); return `rgb(${r},${Math.min(255, g)},${Math.min(255, b)})`; }

  function crossSection(t) {
    const d = traveled(t);
    const yCap = XC.y - XC.R + d / 12742 * XC.R * 2;
    const rkm = Math.abs(RE - d), depth = RE - rkm;
    const goingUp = d > 6371 + 1;
    // camera
    let z = 1, fx = XC.x, fy = XC.y;
    const pz = seg(t, T.descStart, T.descStart + 1.7);
    z = lerp(5.5, 1, E.inOut(pz)); fy = lerp(XC.y - XC.R + 40, XC.y, E.inOut(pz));
    const cz = seg(t, T.coreArrive - .4, T.coreArrive + .3) * (1 - seg(t, T.coreLeave - .1, T.coreLeave + .5));
    z *= lerp(1, 1.55, E.inOut(cz)); fy = lerp(fy, XC.y + 90, E.inOut(cz));
    const asc = seg(t, T.coreLeave, T.ascEnd) * (1 - seg(t, T.ascEnd - .5, T.ascEnd));
    z *= lerp(1, 1.35, E.inOutSine(asc)); fy = lerp(fy, yCap, E.inOutSine(asc) * .8);
    // shake near core
    const shakeAmt = seg(t, T.coreArrive - .6, T.coreArrive) * (1 - seg(t, T.coreArrive + .6, T.coreLeave)) * 14 + seg(t, T.ascEnd - .4, T.ascEnd) * 18;
    const sx = (hash(Math.floor(t * 60), 1) - .5) * shakeAmt, sy = (hash(Math.floor(t * 60), 2) - .5) * shakeAmt;

    background(t, .25);
    ctx.save();
    ctx.translate(W / 2 + sx, XC.y + sy); ctx.scale(z, z); ctx.translate(-fx, -fy);
    // outer glow
    let g = ctx.createRadialGradient(XC.x, XC.y, XC.R * .9, XC.x, XC.y, XC.R * 1.25);
    g.addColorStop(0, 'rgba(255,120,40,.35)'); g.addColorStop(1, 'rgba(255,80,20,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.arc(XC.x, XC.y, XC.R * 1.25, 0, TAU); ctx.fill();
    // crust (exaggerated thickness for visibility)
    const Rc = XC.R, Rm = XC.R - 9;
    ctx.beginPath(); ctx.arc(XC.x, XC.y, Rc, 0, TAU); ctx.fillStyle = '#6e4a32'; ctx.fill();
    // surface ring: oceans + land
    ctx.lineWidth = 4.5;
    for (let i = 0; i < 64; i++) { const a0 = i / 64 * TAU; ctx.strokeStyle = hash(i, 9) < .35 ? '#3fae6e' : '#2a7fd0'; ctx.beginPath(); ctx.arc(XC.x, XC.y, Rc - 2, a0, a0 + TAU / 64 + .01); ctx.stroke(); }
    // mantle
    ctx.save(); ctx.beginPath(); ctx.arc(XC.x, XC.y, Rm, 0, TAU); ctx.clip();
    ctx.translate(XC.x, XC.y); ctx.rotate(t * .04); ctx.drawImage(MANTLE, -500, -500, 1000, 1000); ctx.restore();
    g = ctx.createRadialGradient(XC.x, XC.y, rpx(3480), XC.x, XC.y, Rm); g.addColorStop(0, 'rgba(255,110,30,.55)'); g.addColorStop(.6, 'rgba(160,30,5,.15)'); g.addColorStop(1, 'rgba(40,5,0,.55)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(XC.x, XC.y, Rm, 0, TAU); ctx.fill();
    // outer core
    const Ro = rpx(3480), Ri = rpx(1221);
    g = ctx.createRadialGradient(XC.x, XC.y, Ri, XC.x, XC.y, Ro); g.addColorStop(0, '#ffcf3a'); g.addColorStop(.7, '#ff8a10'); g.addColorStop(1, '#e85a05');
    ctx.save(); ctx.shadowColor = 'rgba(255,140,0,.9)'; ctx.shadowBlur = 40; ctx.beginPath(); ctx.arc(XC.x, XC.y, Ro, 0, TAU); ctx.fillStyle = g; ctx.fill(); ctx.restore();
    ctx.save(); ctx.lineCap = 'round';
    for (let i = 0; i < 46; i++) { const rr0 = lerp(Ri + 10, Ro - 8, hash(i, 3)), a0 = hash(i, 4) * TAU + t * (hash(i, 5) * .5 + .2) * (i % 2 ? 1 : -1); ctx.strokeStyle = `rgba(255,240,170,${.12 + hash(i, 6) * .25})`; ctx.lineWidth = 2 + hash(i, 7) * 4; ctx.beginPath(); ctx.arc(XC.x, XC.y, rr0, a0, a0 + .25 + hash(i, 8) * .6); ctx.stroke(); }
    ctx.restore();
    // inner core
    const pulse = .5 + .5 * Math.sin(t * 6);
    g = ctx.createRadialGradient(XC.x - Ri * .25, XC.y - Ri * .25, 4, XC.x, XC.y, Ri); g.addColorStop(0, '#ffffff'); g.addColorStop(.45, '#fff3a0'); g.addColorStop(1, '#ffb703');
    ctx.save(); ctx.shadowColor = `rgba(255,230,120,${.8 + pulse * .2})`; ctx.shadowBlur = 50 + pulse * 30; ctx.beginPath(); ctx.arc(XC.x, XC.y, Ri, 0, TAU); ctx.fillStyle = g; ctx.fill(); ctx.restore();
    // layer boundary lines
    ctx.setLineDash([6, 8]); ctx.lineWidth = 1.5; ctx.strokeStyle = 'rgba(255,255,255,.25)';
    for (const rr0 of [Ro, Ri]) { ctx.beginPath(); ctx.arc(XC.x, XC.y, rr0, 0, TAU); ctx.stroke(); }
    ctx.setLineDash([]);
    // depth ticks along the shaft
    ctx.font = '700 15px Cairo'; ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.textAlign = 'left';
    for (let km = 1000; km < 12742; km += 1000) { const yy = XC.y - XC.R + km / 12742 * XC.R * 2; ctx.fillRect(XC.x + 8, yy - 1, 12, 2); }
    // shaft
    const yTop = XC.y - XC.R, yBot = XC.y + XC.R;
    ctx.setLineDash([10, 12]); ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(XC.x, yCap); ctx.lineTo(XC.x, yBot); ctx.stroke(); ctx.setLineDash([]);
    ctx.save(); ctx.shadowColor = '#5ff3ff'; ctx.shadowBlur = 25; ctx.strokeStyle = '#9ff8ff'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(XC.x, yTop); ctx.lineTo(XC.x, yCap); ctx.stroke();
    ctx.strokeStyle = 'rgba(95,243,255,.25)'; ctx.lineWidth = 16; ctx.stroke(); ctx.restore();
    // surface labels
    txt(`${CFG.city.flag} ${CFG.city.name}`, XC.x, yTop - 40, { size: 34, weight: 800, stroke: 6, alpha: clamp((1.5 - z) / .4) * (1 - seg(t, T.coreLeave, T.coreLeave + .4)) });
    { const q = 1 + .08 * Math.sin(t * 8); txt('❓', XC.x, yBot + 46, { size: 44 * q, alpha: .9 * clamp((1.5 - z) / .4) * (1 - seg(t, T.coreArrive - .9, T.coreArrive - .5)) }); }
    // sparks trail
    const temp = tempAt(depth), hc = heatColor(temp);
    for (let i = 0; i < 46; i++) {
      const Pp = .7, ph = ((t + i / 46 * Pp) % Pp), cyc = Math.floor((t + i / 46 * Pp) / Pp), age = ph;
      const vx = (hash(i, cyc) - .5) * 260, vy = (goingUp ? 1 : -1) * (60 + hash(i, cyc + 77) * 200);
      const px = XC.x + vx * age, py = yCap + vy * age + 300 * age * age * (goingUp ? -1 : 1) * 0;
      const a = (1 - age / Pp) * (t > T.descStart + .1 && t < T.ascEnd ? 1 : 0);
      if (a <= 0) continue;
      ctx.fillStyle = i % 3 ? hc : '#fff'; ctx.globalAlpha = a; ctx.beginPath(); ctx.arc(px, py, 1.5 + hash(i, 5) * 2.2, 0, TAU); ctx.fill();
    }
    ctx.globalAlpha = 1;
    // capsule
    drawCapsule(XC.x, yCap, t, goingUp, hc, temp);
    ctx.restore();

    // ---- UI overlays (screen space) ----
    hud(t, d, temp, layerAt(rkm));
    // Kola callout
    {
      const e = env(t, T.descStart + .35, T.crustEnd + .2, .4, .3);
      if (e.on) {
        const y0 = 1560 + e.dy;
        ctx.save(); ctx.globalAlpha = e.a; ctx.translate(W / 2, y0); ctx.scale(e.s, e.s);
        rr(-450, -95, 900, 190, 32); ctx.fillStyle = 'rgba(10,14,30,.82)'; ctx.fill(); ctx.strokeStyle = 'rgba(255,210,63,.6)'; ctx.lineWidth = 3; ctx.stroke();
        ctx.restore();
        txt('😳 أعمق حفرة عملها البشر: 12 كم بس!', W / 2, y0 - 32, { size: 42, alpha: e.a, scale: e.s, maxW: 840, shadow: false });
        txt('(بئر كولا الروسي) • يعني 0.2% من المسافة لمركز الأرض', W / 2, y0 + 30, { size: 30, weight: 700, color: '#ffd23f', alpha: e.a, scale: e.s, maxW: 840, shadow: false });
      }
    }
    // layer callouts during descent
    const bounds = [[T.descStart + .25, T.crustEnd], [T.crustEnd, T.mantleEnd], [T.mantleEnd, T.outerEnd], [T.outerEnd, T.coreArrive - .1]];
    for (let i = 1; i < 4; i++) {
      const [a0, a1] = bounds[i]; const e = env(t, a0, a1 + .05, .35, .25);
      if (!e.on) continue;
      const L = LAYERS[i], y0 = 1560 + e.dy;
      ctx.save(); ctx.globalAlpha = e.a; ctx.translate(W / 2, y0); ctx.scale(e.s, e.s);
      rr(-450, -100, 900, 200, 32); ctx.fillStyle = 'rgba(10,10,22,.84)'; ctx.fill(); ctx.strokeStyle = L.color; ctx.lineWidth = 3.5; ctx.stroke();
      ctx.restore();
      txt(`${L.emoji} ${L.name}`, W / 2, y0 - 34, { size: 54, color: L.color, alpha: e.a, scale: e.s, shadow: false });
      txt(L.sub, W / 2, y0 + 34, { size: 31, weight: 700, alpha: e.a, scale: e.s, maxW: 850, shadow: false });
    }
    // core moment
    {
      const e = env(t, T.coreArrive - .15, T.coreLeave + .1, .4, .3);
      if (e.on) {
        txt('🔥 وصلت مركز الأرض', W / 2, 590 + e.dy, { size: 70, alpha: e.a, scale: e.s, stroke: 12 });
        const big = fmt(lerp(4200, 5200, E.out(seg(t, T.coreArrive - .1, T.coreArrive + .6)))) + '°C';
        txt(big, W / 2, 1560 + e.dy, { size: 150, color: '#ffe066', alpha: e.a, scale: e.s, stroke: 14, glow: 50, glowColor: 'rgba(255,140,0,.9)' });
        txt('تقريبًا قد حرارة سطح الشمس ☀️', W / 2, 1680 + e.dy, { size: 44, alpha: e.a * E.out(seg(t, T.coreArrive + .35, T.coreArrive + .7)), stroke: 8 });
      }
    }
    // ascent caption
    {
      const e = env(t, T.coreLeave + .05, T.ascEnd - .1, .35, .25);
      txt('🚀 ونكمّل للناحية التانية…', W / 2, 1580 + e.dy, { size: 62, alpha: e.a, scale: e.s, stroke: 10, color: '#9ff8ff' });
    }
    flash(E.out(seg(t, T.descStart, T.descStart + .45)) < 1 ? (1 - E.out(seg(t, T.descStart, T.descStart + .45))) * .9 : 0, '255,236,200');
    flash(Math.pow(seg(t, T.coreArrive - .05, T.coreArrive + .05), 1) * (1 - seg(t, T.coreArrive + .05, T.coreArrive + .5)) * .7, '255,170,60');
    flash(E.in(seg(t, T.ascEnd - .35, T.ascEnd)), '220,250,255');
  }
  function drawCapsule(x, y, t, up, hc, temp) {
    ctx.save(); ctx.translate(x, y); if (up) ctx.rotate(Math.PI);
    // heat aura
    const ha = clamp(temp / 5200);
    let g = ctx.createRadialGradient(0, 0, 4, 0, 0, 90 + ha * 60); g.addColorStop(0, hc.replace('rgb', 'rgba').replace(')', ',.8)')); g.addColorStop(1, 'rgba(255,100,0,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, 0, 150, 0, TAU); ctx.fill();
    ctx.scale(.62, .62);
    // body
    rr(-22, -78, 44, 70, 14);
    g = ctx.createLinearGradient(-22, 0, 22, 0); g.addColorStop(0, '#6b7a90'); g.addColorStop(.35, '#f2f6ff'); g.addColorStop(.7, '#a8b6cc'); g.addColorStop(1, '#4a5568');
    ctx.fillStyle = g; ctx.fill(); ctx.strokeStyle = '#1e293b'; ctx.lineWidth = 2; ctx.stroke();
    // window
    ctx.fillStyle = '#5ff3ff'; ctx.shadowColor = '#5ff3ff'; ctx.shadowBlur = 14; ctx.beginPath(); ctx.arc(0, -50, 8, 0, TAU); ctx.fill(); ctx.shadowBlur = 0;
    // fins
    ctx.fillStyle = '#ff2d55'; ctx.beginPath(); ctx.moveTo(-22, -70); ctx.lineTo(-36, -84); ctx.lineTo(-22, -50); ctx.closePath(); ctx.fill(); ctx.beginPath(); ctx.moveTo(22, -70); ctx.lineTo(36, -84); ctx.lineTo(22, -50); ctx.closePath(); ctx.fill();
    // drill cone with rotating thread
    ctx.beginPath(); ctx.moveTo(-22, -8); ctx.lineTo(0, 34); ctx.lineTo(22, -8); ctx.closePath();
    g = ctx.createLinearGradient(-22, 0, 22, 0); g.addColorStop(0, '#8a6d1e'); g.addColorStop(.45, '#ffe28a'); g.addColorStop(1, '#7a5a10'); ctx.fillStyle = g; ctx.fill();
    ctx.save(); ctx.clip(); ctx.strokeStyle = 'rgba(60,40,0,.7)'; ctx.lineWidth = 3;
    const off = (t * 90) % 12; for (let k = -2; k < 6; k++) { const yy = -8 + k * 12 + off; ctx.beginPath(); ctx.moveTo(-24, yy); ctx.lineTo(24, yy + 8); ctx.stroke(); }
    ctx.restore();
    ctx.restore();
  }
  function hud(t, d, temp, layer) {
    const e = env(t, T.descStart + .2, T.ascEnd - .05, .45, .25);
    if (!e.on) return;
    const items = [
      { label: '📏 المسافة', value: `${fmt(d)} كم`, color: '#9ff8ff' },
      { label: '🌡️ الحرارة', value: `${fmt(temp)}°C`, color: heatColor(temp) },
      { label: '🧭 أنت في', value: LAYERS[layer].name, color: LAYERS[layer].color },
    ];
    const w = 318, h = 150, gap = 18, x0 = W / 2 + (w * 3 + gap * 2) / 2;
    items.forEach((it, i) => {
      const xR = x0 - i * (w + gap), cx = xR - w / 2, y = 345 + e.dy;
      const ei = env(t, T.descStart + .2 + i * .08, T.ascEnd - .05, .45, .25);
      ctx.save(); ctx.globalAlpha = ei.a; ctx.translate(cx, y); ctx.scale(ei.s, ei.s);
      rr(-w / 2, -h / 2, w, h, 26); ctx.fillStyle = 'rgba(8,12,28,.78)'; ctx.fill(); ctx.strokeStyle = 'rgba(255,255,255,.18)'; ctx.lineWidth = 2; ctx.stroke();
      ctx.restore();
      txt(it.label, cx, y - 36, { size: 28, weight: 700, color: 'rgba(255,255,255,.75)', alpha: ei.a, shadow: false });
      txt(it.value, cx, y + 22, { size: 50, weight: 900, color: it.color, alpha: ei.a, maxW: w - 30, shadow: false });
    });
  }

  // ---------- S5/S6/S7/S8: exit globe, nearest land, facts, CTA ----------
  function exitState(t) {
    if (t < T.nearStart) { const p = seg(t, T.ascEnd, T.nearStart); return { cx: W / 2, cy: 1050, r: expLerp(14000, 2600, E.outExpo(p)), center: ANTI }; }
    if (t < T.factsStart) { const p = E.inOut(seg(t, T.nearStart, T.nearStart + 1.2)); return { cx: W / 2, cy: 1050, r: lerp(2600, 2300, p), center: geoLerp(ANTI, geoLerp(ANTI, NEAR, .5), p) }; }
    if (t < T.ctaStart) {
      const p = seg(t, T.factsStart, T.factsStart + 1.4), pe = E.inOut(p);
      const c = geoLerp(geoLerp(ANTI, NEAR, .5), ANTI, pe);
      return { cx: W / 2, cy: lerp(1050, 640, pe), r: expLerp(2300, 380, pe), center: [c[0] - (t - T.factsStart) * 3, c[1]] };
    }
    const p = E.inOutSine(seg(t, T.ctaStart, T.end));
    const c0 = [ANTI[0] - (T.ctaStart - T.factsStart) * 3, ANTI[1]];
    return { cx: W / 2, cy: lerp(640, 1180, p), r: lerp(380, 400, p), center: geoLerp(c0, START, p) };
  }
  function sceneExit(t) {
    background(t);
    const st = exitState(t);
    const P = globe(st, {});
    const [ax, ay] = P(ANTI);
    const avis = visible(st, ANTI);
    // splash at exit point
    if (avis && t < T.factsStart + 1.5) {
      const t0 = T.ascEnd;
      ripples(ax, ay, t, t0, '160,230,255', 4, 260, .55);
      const R = rng(5);
      for (let i = 0; i < 80; i++) {
        const age = t - t0 - R() * .08, ang = R() * TAU, sp = 120 + R() * 420, life = .7 + R() * .6;
        if (age < 0 || age > life) { R(); continue; }
        const hgt = Math.sin(Math.PI * age / life) * (40 + R() * 120);
        const px = ax + Math.cos(ang) * sp * age, py = ay + Math.sin(ang) * sp * age * .8 - hgt;
        ctx.fillStyle = `rgba(210,245,255,${1 - age / life})`; ctx.beginPath(); ctx.arc(px, py, 2 + 4 * (1 - age / life), 0, TAU); ctx.fill();
      }
      glowDot(ax, ay, 10, 'rgba(120,230,255,1)', E.out(seg(t, t0 + .2, t0 + .6)));
      pin(ax, ay, seg(t, t0 + .5, t0 + 1.2), '#00c2ff', 1.2);
    }
    if (avis && t >= T.factsStart + 1.5) {
      ripples(ax, ay, t, T.factsStart + 1.5, '120,220,255', 3, 90);
      pin(ax, ay, 1, '#00c2ff', clamp(st.r / 1400, .7, 1.2));
    }
    // nearest land arc + label
    if (t > T.nearStart && t < T.ctaStart) {
      const fade = 1 - seg(t, T.factsStart + .2, T.factsStart + .8);
      const p = E.inOut(seg(t, T.nearStart + .4, T.nearStart + 1.5));
      const it = d3.geoInterpolate(ANTI, NEAR); const pts = [];
      for (let i = 0; i <= 40 * p; i++) pts.push(P(it(i / 40)));
      ctx.save(); ctx.globalAlpha = fade; ctx.setLineDash([16, 12]); ctx.lineDashOffset = -t * 40; ctx.lineWidth = 6; ctx.strokeStyle = '#ffd23f'; ctx.lineCap = 'round';
      ctx.shadowColor = 'rgba(255,210,63,.8)'; ctx.shadowBlur = 16;
      ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke(); ctx.restore();
      const [nx, ny] = P(NEAR);
      if (p > .95) {
        ripples(nx, ny, t, T.nearStart + 1.5, '120,255,170', 3, 110);
        ctx.save(); ctx.globalAlpha = fade; ctx.fillStyle = '#3fd27f'; ctx.strokeStyle = '#eafff2'; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(nx, ny, 22, 14, -.4, 0, TAU); ctx.fill(); ctx.stroke(); ctx.restore();
      }
      const e = env(t, T.nearStart + 1.4, T.factsStart + .5, .4, .3);
      if (e.on) {
        txt(`🏝️ ${CFG.exit.placeLabel}`, nx, ny - 80 + e.dy, { size: 48, alpha: e.a * fade, scale: e.s, stroke: 9 });
        const mid = P(it(.5));
        const km = fmt(CFG.anti.nearestKm * E.out(seg(t, T.nearStart + .4, T.nearStart + 1.5)));
        chip(`${km} كم`, mid[0] + 120, mid[1] + 60, { size: 40, alpha: e.a * fade, scale: e.s, bg: 'rgba(0,0,0,.7)', color: '#ffd23f' });
      }
      if (avis) txt('📍 هنا طلعت', ax, ay + 70, { size: 36, weight: 800, alpha: e.a * fade, stroke: 7 });
    }
    // captions
    {
      const e = env(t, T.ascEnd + .35, T.nearStart, .45, .3);
      txt(`${CFG.exit.emoji} ${CFG.exit.headline}`, W / 2, 400 + e.dy, { size: 74, alpha: e.a, scale: e.s, stroke: 12, maxW: 980 });
      const coord = coordStr(CFG.anti.lat, CFG.anti.lon);
      const e2 = env(t, T.ascEnd + .8, T.nearStart, .4, .3);
      chip(coord, W / 2, 515 + e2.dy, { size: 36, weight: 700, alpha: e2.a, scale: e2.s, bg: 'rgba(0,0,0,.55)' });
      const e3 = env(t, T.ascEnd + 1.3, T.nearStart, .4, .3);
      txt('ولا أي أرض حواليك… مية بس 💧', W / 2, 1600 + e3.dy, { size: 50, alpha: e3.a, scale: e3.s, stroke: 9 });
    }
    {
      const e = env(t, T.nearStart + .1, T.factsStart + .3, .45, .3);
      txt('أقرب أرض ليك؟', W / 2, 390 + e.dy, { size: 64, alpha: e.a, scale: e.s, stroke: 11 });
      txt(`${CFG.exit.nearestName} 🏝️`, W / 2, 490 + e.dy, { size: 72, color: '#7dffb0', alpha: e.a, scale: e.s, stroke: 11, maxW: 980 });
      const e2 = env(t, T.nearStart + 1.7, T.factsStart + .3, .4, .3);
      chip(CFG.exit.nearestSub, W / 2, 1600 + e2.dy, { size: 38, weight: 800, alpha: e2.a, scale: e2.s, accent: ['#3fd27f', '#4fd1ff'] });
    }
    if (t >= T.factsStart && t < T.ctaStart + .4) facts(t);
    if (t >= T.ctaStart - .1) cta(t);
    flash((1 - E.out(seg(t, T.ascEnd, T.ascEnd + .6))) * .95, '220,250,255');
  }

  function card(t, i, draw) {
    const t0 = T.factsStart + .9 + i * T.factDur, t1 = t0 + T.factDur;
    const last = i === 3;
    const pi = seg(t, t0, t0 + .4), po = seg(t, t1 - .25, t1) * (last ? 0 : 1) + (last ? seg(t, T.ctaStart, T.ctaStart + .35) : 0);
    if (pi <= 0 || po >= 1) return;
    const x = W / 2 + (1 - E.outQuint(pi)) * 700 - E.in(po) * 700, y = 1290;
    const a = clamp(pi * 2) * (1 - po);
    ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y);
    ctx.shadowColor = 'rgba(0,0,0,.55)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 18;
    rr(-470, -200, 940, 400, 44); const g = ctx.createLinearGradient(0, -200, 0, 200); g.addColorStop(0, 'rgba(22,30,62,.94)'); g.addColorStop(1, 'rgba(10,14,32,.94)'); ctx.fillStyle = g; ctx.fill();
    ctx.shadowColor = 'transparent';
    const bg = ctx.createLinearGradient(-470, 0, 470, 0); bg.addColorStop(0, '#4fd1ff'); bg.addColorStop(1, '#b36bff'); ctx.strokeStyle = bg; ctx.lineWidth = 4; ctx.stroke();
    ctx.restore();
    ctx.save(); ctx.globalAlpha = a; draw(x, y, seg(t, t0 + .2, t1)); ctx.restore();
    // index dots
    for (let k = 0; k < 4; k++) { ctx.fillStyle = k === i ? '#fff' : 'rgba(255,255,255,.3)'; ctx.globalAlpha = a; ctx.beginPath(); ctx.arc(W / 2 + (1.5 - k) * 34, 1530, k === i ? 9 : 6, 0, TAU); ctx.fill(); }
    ctx.globalAlpha = 1;
  }
  function clock(x, y, r, hour, p, night, label, sub) {
    ctx.save(); ctx.translate(x, y);
    const g = ctx.createRadialGradient(0, -r * .3, 4, 0, 0, r); g.addColorStop(0, night ? '#3a4a8a' : '#fff6d6'); g.addColorStop(1, night ? '#141c40' : '#ffcf6b');
    ctx.beginPath(); ctx.arc(0, 0, r, 0, TAU); ctx.fillStyle = g; ctx.fill(); ctx.lineWidth = 5; ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.stroke();
    ctx.strokeStyle = night ? 'rgba(255,255,255,.7)' : 'rgba(60,40,0,.7)';
    for (let k = 0; k < 12; k++) { const a = k / 12 * TAU; ctx.lineWidth = k % 3 ? 2 : 4; ctx.beginPath(); ctx.moveTo(Math.sin(a) * r * .78, -Math.cos(a) * r * .78); ctx.lineTo(Math.sin(a) * r * .9, -Math.cos(a) * r * .9); ctx.stroke(); }
    const spin = E.outBack(clamp(p * 1.6));
    const hA = (hour % 12) / 12 * TAU * spin + (1 - spin) * -2, mA = TAU * 3 * (1 - spin);
    ctx.lineCap = 'round'; ctx.strokeStyle = night ? '#fff' : '#3a2600';
    ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(hA) * r * .45, -Math.cos(hA) * r * .45); ctx.stroke();
    ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(Math.sin(mA) * r * .7, -Math.cos(mA) * r * .7); ctx.stroke();
    ctx.fillStyle = '#ff2d55'; ctx.beginPath(); ctx.arc(0, 0, 7, 0, TAU); ctx.fill();
    ctx.restore();
    txt(label, x, y + r + 40, { size: 32, weight: 800, shadow: false });
    txt(sub, x, y + r + 80, { size: 30, weight: 700, color: night ? '#a9b8ff' : '#ffd23f', shadow: false });
  }
  function facts(t) {
    const e = env(t, T.factsStart + .5, T.ctaStart + .2, .45, .3);
    txt('حقايق مجنونة عن النقطة دي 🤯', W / 2, 1035 + e.dy, { size: 50, alpha: e.a, scale: e.s, stroke: 9 });
    const cityH = 9, diff = CFG.exit.utcOffset - CFG.city.utcOffset, exitH = ((cityH + diff) % 24 + 24) % 24;
    const fmtH = h => `${h % 12 === 0 ? 12 : h % 12}:00 ${h < 12 ? 'ص' : 'م'}`;
    card(t, 0, (x, y, p) => {
      txt(`🕘 فرق التوقيت: ${Math.abs(diff)} ساعة`, x, y - 150, { size: 44, shadow: false });
      clock(x + 210, y - 15, 85, cityH, p, cityH >= 18 || cityH < 6, `${CFG.city.flag} ${CFG.city.name}`, `${fmtH(cityH)} ☀️`);
      clock(x - 210, y - 15, 85, exitH, Math.max(0, p - .15), exitH >= 18 || exitH < 6, `🏝️ ${CFG.exit.placeLabel}`, `${fmtH(exitH)} 🌙`);
      txt('⇠', x, y - 15, { size: 70, color: '#4fd1ff', shadow: false });
    });
    card(t, 1, (x, y, p) => {
      txt('الفصول معكوسة!', x, y - 135, { size: 54, shadow: false, color: '#ffd23f' });
      const b = 1 + .06 * Math.sin(t * 7);
      txt(CFG.city.seasonEmoji, x + 230, y + 10, { size: 120 * b, shadow: false });
      txt(CFG.exit.seasonEmoji, x - 230, y + 10, { size: 120 * (2 - b), shadow: false });
      txt('VS', x, y + 10, { size: 56, color: '#ff2d55', shadow: false, family: 'Cairo' });
      txt(`إنت في ${CFG.city.season}`, x + 230, y + 130, { size: 36, weight: 800, shadow: false });
      txt(`وهما في ${CFG.exit.season}`, x - 230, y + 130, { size: 36, weight: 800, shadow: false });
    });
    card(t, 2, (x, y, p) => {
      txt('⏱️ لو نطّيت في النفق ده…', x, y - 125, { size: 46, shadow: false });
      const m = Math.round(38 * E.out(clamp(p * 1.4)));
      txt(`${m} دقيقة`, x, y + 5, { size: 120, color: '#7dffb0', shadow: false, glow: 30, glowColor: 'rgba(80,255,160,.6)' });
      txt('وتوصل الناحية التانية! الجاذبية بتشدّك للمركز وبتزقّك تكمّل', x, y + 125, { size: 29, weight: 700, color: 'rgba(255,255,255,.8)', maxW: 860, shadow: false });
    });
    card(t, 3, (x, y, p) => {
      txt('🚗 بالعربية على 100 كم/س', x, y - 125, { size: 46, shadow: false });
      const days = (5.3 * E.out(clamp(p * 1.4))).toFixed(1);
      txt(`${days} يوم`, x, y + 5, { size: 120, color: '#ffd23f', shadow: false, glow: 30, glowColor: 'rgba(255,200,0,.5)' });
      txt('سواقة من غير ولا وقفة • 12,742 كم = قُطر الأرض كله', x, y + 125, { size: 30, weight: 700, color: 'rgba(255,255,255,.8)', maxW: 860, shadow: false });
      // little car travelling along a bar
      const bx = x + 380 - 760 * E.inOut(clamp(p * 1.2));
      ctx.fillStyle = 'rgba(255,255,255,.15)'; rr(x - 380, y + 175, 760, 8, 4); ctx.fill();
      ctx.fillStyle = '#ffd23f'; rr(bx, y + 175, x + 380 - bx, 8, 4); ctx.fill();
    });
  }
  function cta(t) {
    const t0 = T.ctaStart, hide = seg(t, T.end - .35, T.end);
    const e1 = env(t, t0 + .1, null, .45), e2 = env(t, t0 + .45, null, .5), e3 = env(t, t0 + .9, null, .45);
    txt('وإنت بقى… 👀', W / 2, 360 + e1.dy - hide * 40, { size: 66, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 11 });
    { const a = e2.a * (1 - hide), y0 = 480 + e2.dy - hide * 40; const w = measure('بلدك هتطلع فين؟', 104) + 70;
      if (a > 0) { ctx.save(); ctx.globalAlpha = a; ctx.translate(W / 2, y0); ctx.scale(e2.s, e2.s); ctx.rotate(.02); const mw = w * E.out(seg(t, t0 + .6, t0 + 1.0)); rr(w / 2 - mw, -70, mw, 140, 24); const g = ctx.createLinearGradient(-w / 2, 0, w / 2, 0); g.addColorStop(0, '#ffcc00'); g.addColorStop(1, '#ff8a00'); ctx.fillStyle = g; ctx.fill(); ctx.restore(); }
      txt('بلدك هتطلع فين؟', W / 2, y0 + 4, { size: 104, color: '#111', alpha: a, scale: e2.s, shadow: false, rot: .02 }); }
    const bob = Math.sin(t * 7) * 10;
    txt('اكتبها في الكومنتات 👇 وأعملها الحلقة الجاية', W / 2, 610 + e3.dy + bob * 0 - hide * 40, { size: 44, alpha: e3.a * (1 - hide), scale: e3.s, stroke: 9, maxW: 980 });
    // floating comment bubbles
    const list = CFG.cta;
    list.forEach((s, i) => {
      const st = t0 + .9 + i * .32, age = t - st; if (age < 0) return;
      const life = 2.6, p = age / life; if (p > 1) return;
      const side = i % 2 ? 1 : -1, x = W / 2 + side * (150 + hash(i, 3) * 160), y = 1720 - p * 520;
      const a = E.out(clamp(p * 5)) * (1 - E.in(seg(p, .7, 1))) * (1 - hide);
      const w = measure(s, 38, 800) + 90;
      ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); const sc = lerp(.6, 1, E.outBack(clamp(p * 5))); ctx.scale(sc, sc);
      ctx.shadowColor = 'rgba(0,0,0,.4)'; ctx.shadowBlur = 20; rr(-w / 2, -36, w, 72, 36); ctx.fillStyle = 'rgba(255,255,255,.95)'; ctx.fill(); ctx.shadowBlur = 0;
      ctx.beginPath(); ctx.moveTo(side * w / 2 * .5, 30); ctx.lineTo(side * w / 2 * .5 + side * 10, 56); ctx.lineTo(side * w / 2 * .5 - side * 18, 34); ctx.fill();
      ctx.fillStyle = `hsl(${hash(i, 9) * 360},70%,55%)`; ctx.beginPath(); ctx.arc(w / 2 - 34, 0, 18, 0, TAU); ctx.fill();
      ctx.restore();
      txt(s, x - 16 * sc, y + 2, { size: 38 * sc, weight: 800, color: '#111', alpha: a, shadow: false });
    });
  }

  // ---------- main ----------
  window.render = (t) => {
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    ctx.clearRect(0, 0, W, H);
    if (t < T.diveEnd) sceneIntro(t);
    else if (t < T.ascEnd) crossSection(t);
    else sceneExit(t);
    badge(t);
    post(t);
  };
  window.__ready = true;
})();
