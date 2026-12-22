/* Long-form landscape (1920x1080): a map tour of the 22 Arab countries + comparison chapters. Music + text, no voice. */
(() => {
  const { W, H, TAU, CFG, ctx, countries, borders, land, grat, clamp, lerp, seg, E, txt, measure, env, chip, marker, panel, post, flash, fmt, iso, rr, hash, rng, pin, ripples, frameReset } = G;
  const C = CFG.countries, N = C.length;
  const AFR = new Set(CFG.africa.map(Number));
  // ---- geometry ----
  const featsOf = c => countries.features.filter(f => (f.id != null && +f.id === +c.id) || (c.also || []).includes(f.properties.name));
  C.forEach(c => { c.fc = { type: 'FeatureCollection', features: featsOf(c) }; c.afr = AFR.has(+c.id); });
  const ARAB = { type: 'FeatureCollection', features: C.flatMap(c => c.fc.features) };
  const OTHER = { type: 'FeatureCollection', features: countries.features.filter(f => !ARAB.features.includes(f)) };
  const D2R = Math.PI / 180, my = lat => Math.log(Math.tan(Math.PI / 4 + lat * D2R / 2)), iy = y => (2 * Math.atan(Math.exp(y)) - Math.PI / 2) / D2R;
  // view = {lon, lat, s} for a Mercator centred in a box
  function fitView(fc, box, pad = .78, sMin = 900, sMax = 14000) {
    const [[lo0, la0], [lo1, la1]] = d3.geoBounds(fc);
    const bw = box[1][0] - box[0][0], bh = box[1][1] - box[0][1];
    const w = (lo1 - lo0) * D2R, h = my(la1) - my(la0);
    const s = clamp(Math.min(bw / w, bh / h) * pad, sMin, sMax);
    return { lon: (lo0 + lo1) / 2, lat: iy((my(la0) + my(la1)) / 2), s };
  }
  const BOX_FULL = [[80, 170], [1840, 1000]], BOX_TOUR = [[40, 110], [1160, 1040]];
  const V_ALL = fitView(ARAB, BOX_FULL, .95, 300, 99999);
  const V_ALL_L = fitView(ARAB, BOX_TOUR, .95, 300, 99999); // overview, map on the left
  C.forEach(c => { c.view = fitView(c.fc, BOX_TOUR, .72, 1500, 13000); });
  const merc = (v, box) => d3.geoMercator().scale(v.s).center([v.lon, v.lat]).translate([(box[0][0] + box[1][0]) / 2, (box[0][1] + box[1][1]) / 2]).clipExtent([[-10, -10], [W + 10, H + 10]]);
  const mixView = (a, b, p, dip = 0) => {
    const s = Math.exp(lerp(Math.log(a.s), Math.log(b.s), p)) * (1 - dip * Math.sin(Math.PI * p));
    return { lon: lerp(a.lon, b.lon, p), lat: lerp(a.lat, b.lat, p), s };
  };

  // ---- timeline ----
  const T_INTRO = 0, T_BIG = 12, T_TOUR = 34, ITEM = 6.2;
  const T_RANK = T_TOUR + N * ITEM;          // 170.4
  const T_CMP = T_RANK + 20, CMP_D = 3.6;    // 190.4
  const T_LANG = T_CMP + CFG.compare.length * CMP_D; // 204.8
  const T_HIST = T_LANG + 13, T_PEOPLE = T_HIST + 11, T_CTA = T_PEOPLE + 9, D = T_CTA + 9;

  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'riser', { d: 2.2, g: .35 }); cue(2.3, 'boom', { g: .55 }); cue(2.4, 'whoosh', { d: .5, f0: 900, f1: 5000, g: .3 }); cue(4.2, 'pop', { f: 700 });
  cue(T_BIG - .3, 'whoosh', { d: .6, f0: 400, f1: 3000 }); cue(T_BIG + .4, 'hit', { g: .5 });
  for (let i = 0; i < N; i++) cue(T_BIG + 1 + i * .12, 'tick', { f: 1500 + i * 60, g: .1 });
  [5, 9, 13, 17].forEach((d, k) => { cue(T_BIG + d, 'pop', { f: 600 + k * 90 }); cue(T_BIG + d + .2, 'ding', { f: 1046 + k * 130, g: .18 }); });
  for (let i = 0; i < N; i++) {
    const t0 = T_TOUR + i * ITEM;
    cue(t0, 'whoosh', { d: .9, f0: 350, f1: 3800, g: .32 }); cue(t0 + 1.05, 'pop', { f: 520 + (i % 6) * 60, g: .38 });
    for (let j = 0; j < 6; j++) cue(t0 + 1.9 + j * .09, 'tick', { f: 2000 + j * 140, g: .08 });
    cue(t0 + 4.1, 'ding', { f: 1318, g: .14 });
  }
  cue(T_RANK, 'hit', { g: .6 }); cue(T_RANK + 10, 'hit', { g: .55 });
  for (let i = 0; i < 5; i++) { cue(T_RANK + 1.2 + i * .45, 'pop', { f: 500 + i * 80 }); cue(T_RANK + 11.2 + i * .45, 'pop', { f: 500 + i * 80 }); }
  CFG.compare.forEach((_, i) => { cue(T_CMP + i * CMP_D, 'whoosh', { d: .5, f0: 600, f1: 4500 }); cue(T_CMP + i * CMP_D + .9, 'hit', { g: .5 }); });
  cue(T_LANG, 'boom', { g: .45 }); for (let i = 0; i < 9; i++) cue(T_LANG + 3 + i * .35, 'pop', { f: 700 + i * 40, g: .25 });
  cue(T_HIST, 'whoosh', { d: .7, f0: 300, f1: 3000 }); for (let i = 0; i < 8; i++) cue(T_HIST + 1.5 + i * .8, 'tick', { f: 2400, g: .18 });
  cue(T_PEOPLE, 'hit', { g: .5 }); cue(T_PEOPLE + 4.5, 'ding', { f: 1174, g: .25 });
  cue(T_CTA, 'boom', { g: .55 }); CFG.cta.forEach((_, i) => cue(T_CTA + 1.2 + i * .3, 'pop', { f: 800 + i * 40, d: .1, g: .22 }));

  // ---- drawing helpers ----
  const GOLD = ['#ffe08a', '#f0a020'], TEAL = ['#3fd0b0', '#1b8f86'], BLUE = ['#5cc8ff', '#2f6fe0'];
  function grad(c, x0, y0, x1, y1) { const g = ctx.createLinearGradient(x0, y0, x1, y1); g.addColorStop(0, c[0]); g.addColorStop(1, c[1]); return g; }
  function bgSpace(t) {
    const g = ctx.createRadialGradient(W * .5, H * .45, 0, W * .5, H * .45, W * .75);
    g.addColorStop(0, '#0c1838'); g.addColorStop(1, '#02040c'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    const R = rng(5);
    for (let i = 0; i < 380; i++) { const x = R() * W, y = R() * H, s = Math.pow(R(), 5) * 2.2 + .4, a = .3 + .6 * (.5 + .5 * Math.sin(t * (1 + R() * 2) + i)); ctx.fillStyle = `rgba(255,255,255,${a * .8})`; ctx.fillRect(x, y, s, s); }
  }
  // map: o.fill(c, i) -> {a, c, glow} per Arab country
  function drawMap(P, o = {}) {
    const path = d3.geoPath(P, ctx);
    let g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#0b3166'); g.addColorStop(1, '#061a3a');
    ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
    ctx.beginPath(); path(grat); ctx.strokeStyle = 'rgba(255,255,255,.06)'; ctx.lineWidth = 1; ctx.stroke();
    ctx.beginPath(); path(land); ctx.fillStyle = '#2c3d52'; ctx.fill(); ctx.strokeStyle = 'rgba(170,200,230,.35)'; ctx.lineWidth = 1.2; ctx.stroke();
    C.forEach((c, i) => {
      const st = o.fill ? o.fill(c, i) : { a: 1, c: TEAL };
      if (!st || !(st.a > 0)) return;
      ctx.save(); ctx.globalAlpha = st.a; ctx.beginPath(); path(c.fc);
      if (st.glow) { ctx.shadowColor = st.c[0]; ctx.shadowBlur = st.glow; }
      ctx.fillStyle = grad(st.c, 0, 0, W, H); ctx.fill(); ctx.shadowBlur = 0;
      if (st.stroke) { ctx.strokeStyle = st.stroke; ctx.lineWidth = st.lw || 2.5; ctx.stroke(); }
      ctx.restore();
    });
    ctx.beginPath(); path(borders); ctx.strokeStyle = 'rgba(255,255,255,.32)'; ctx.lineWidth = 1; ctx.stroke();
    if (o.over) o.over(path, P);
    return path;
  }
  function vignette(a = .55) {
    const vg = ctx.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, W * .7);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, `rgba(0,0,0,${a})`); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  }
  function dim(a) { if (a > 0) { ctx.fillStyle = `rgba(3,6,18,${a})`; ctx.fillRect(0, 0, W, H); } }
  const R_ = (s, x, y, o = {}) => txt(s, x, y, { align: 'right', ...o });
  function bar(x, y, w, h, p, col, alpha = 1) { // grows right -> left (RTL)
    ctx.save(); ctx.globalAlpha = alpha; rr(x - w, y - h / 2, w, h, h / 2); ctx.fillStyle = 'rgba(255,255,255,.1)'; ctx.fill();
    const ww = Math.max(h, w * p); rr(x - ww, y - h / 2, ww, h, h / 2); ctx.fillStyle = grad(col, x, 0, x - w, 0); ctx.fill(); ctx.restore();
  }
  const mil = v => v >= 10 ? `${Math.round(v)} مليون` : v >= 1 ? `${v.toFixed(1)} مليون` : `${Math.round(v * 1000)} ألف`;
  const areaTxt = a => a >= 1e6 ? `${(a / 1e6).toFixed(2)} مليون كم²` : `${fmt(a)} كم²`;
  function title(s, sub, t, t0, t1, y = 110) {
    const e = env(t, t0, t1, .5, .4); if (!e.on) return;
    txt(s, W / 2, y + e.dy, { size: 66, alpha: e.a, scale: e.s, stroke: 0 });
    if (sub) txt(sub, W / 2, y + 66 + e.dy, { size: 34, weight: 700, color: '#bcd3ff', alpha: e.a * .95 });
  }

  // ---- chapters ----
  function intro(t) {
    bgSpace(t);
    const p = E.inOut(seg(t, 0, 9));
    const r = lerp(330, 1500, E.in(seg(t, 3.5, 11.5)));
    const st = { cx: W / 2, cy: H / 2 + lerp(40, 260, E.in(seg(t, 3.5, 11.5))), r, center: [lerp(-40, 32, p), lerp(10, 23, p)] };
    const P = d3.geoOrthographic().scale(st.r).translate([st.cx, st.cy]).rotate([-st.center[0], -st.center[1]]).clipAngle(90);
    const path = d3.geoPath(P, ctx);
    const hg = ctx.createRadialGradient(st.cx, st.cy, r * .95, st.cx, st.cy, r * 1.25); hg.addColorStop(0, 'rgba(110,190,255,.5)'); hg.addColorStop(1, 'rgba(40,100,255,0)');
    ctx.fillStyle = hg; ctx.beginPath(); ctx.arc(st.cx, st.cy, r * 1.25, 0, TAU); ctx.fill();
    let g = ctx.createRadialGradient(st.cx - r * .3, st.cy - r * .35, r * .05, st.cx, st.cy, r); g.addColorStop(0, '#2f8fe0'); g.addColorStop(1, '#06204a');
    ctx.beginPath(); path({ type: 'Sphere' }); ctx.fillStyle = g; ctx.fill();
    ctx.beginPath(); path(grat); ctx.strokeStyle = 'rgba(255,255,255,.07)'; ctx.stroke();
    ctx.beginPath(); path(land); ctx.fillStyle = '#2c3d52'; ctx.fill(); ctx.strokeStyle = 'rgba(170,200,230,.4)'; ctx.lineWidth = 1.2; ctx.stroke();
    const ga = E.out(seg(t, 2.3, 3.6));
    ctx.save(); ctx.globalAlpha = ga; ctx.beginPath(); path(ARAB); ctx.shadowColor = GOLD[0]; ctx.shadowBlur = 40; ctx.fillStyle = grad(GOLD, 0, 0, W, H); ctx.fill(); ctx.restore();
    ctx.beginPath(); path(borders); ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = 1; ctx.stroke();
    g = ctx.createRadialGradient(st.cx - r * .3, st.cy - r * .35, r * .02, st.cx, st.cy, r); g.addColorStop(0, 'rgba(255,255,255,.14)'); g.addColorStop(.4, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(0,4,25,.7)');
    ctx.beginPath(); ctx.arc(st.cx, st.cy, r, 0, TAU); ctx.fillStyle = g; ctx.fill();
    // titles
    const e1 = env(t, 2.3, 10.6, .6, .5);
    if (e1.on) {
      ctx.save(); ctx.globalAlpha = e1.a * .55; ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, 360); ctx.restore();
      txt(CFG.title1, W / 2, 130 + e1.dy, { size: 120, alpha: e1.a, scale: e1.s, glow: 30, glowColor: '#ffcc55', color: '#fff' });
      marker(CFG.title2, W / 2, 265, t, 3.0, { size: 74, hide: seg(t, 10.1, 10.6) });
    }
    const e2 = env(t, 4.2, 10.6, .5, .5);
    if (e2.on) chip(`22 دولة  •  قارتين  •  حوالي ${iso('470')} مليون إنسان`, W / 2, H - 120 + e2.dy, { size: 40, alpha: e2.a, scale: e2.s, accent: GOLD });
    flash(1 - seg(t, 0, .6), '0,0,0');
  }

  function bigPicture(t) {
    const tt = t - T_BIG;
    const v = mixView(V_ALL, V_ALL, 0); v.s *= lerp(1, 1.04, tt / 22);
    const showCont = seg(tt, 13, 13.6) * (1 - seg(tt, 16.6, 17.2));
    drawMap(merc(v, BOX_FULL), {
      fill: (c, i) => {
        const a = E.out(seg(tt, 1 + i * .12, 1.6 + i * .12));
        const col = showCont > 0 ? (c.afr ? ['#ffb36b', '#e06a2a'] : BLUE) : GOLD;
        return { a, c: col, glow: 18 * a, stroke: 'rgba(255,255,255,.7)', lw: 1.2 };
      },
    });
    vignette(.6);
    title('الوطن العربي 🌍', '22 دولة في آسيا وأفريقيا', t, T_BIG + .3, T_BIG + 4.6, 95);
    const cards = [
      [5, 'المساحة', `حوالي ${iso('13')} مليون كم²`, '≈ 10% من يابسة العالم', GOLD],
      [9, 'السكان', `حوالي ${iso('470')} مليون`, 'أكتر من سكان أمريكا 🇺🇸', TEAL],
      [13, 'قارتين', `${iso('10')} في أفريقيا • ${iso('12')} في آسيا`, '🟠 أفريقيا   🔵 آسيا', ['#ffb36b', '#5cc8ff']],
      [17, 'الشباب', 'تقريبًا نص السكان', 'أعمارهم أقل من 25 سنة 🧑', ['#c58bff', '#6a5cff']],
    ];
    for (const [d, h, big, sub, col] of cards) {
      const e = env(t, T_BIG + d, T_BIG + d + 3.7, .5, .35); if (!e.on) continue;
      const x = W / 2, y = 120 + e.dy;
      panel(x, y, 980, 190, { alpha: e.a, scale: e.s, accent: col });
      txt(h, x, y - 55, { size: 34, weight: 800, color: col[0], alpha: e.a, scale: e.s, shadow: false });
      txt(big, x, y + 5, { size: 66, alpha: e.a, scale: e.s, shadow: false });
      txt(sub, x, y + 62, { size: 32, weight: 700, color: '#cfe0ff', alpha: e.a, scale: e.s, shadow: false });
    }
  }

  // camera during the tour
  function tourView(t) {
    const k = Math.floor((t - T_TOUR) / ITEM), tt = t - T_TOUR - k * ITEM;
    const cur = C[clamp(k, 0, N - 1)], prev = k > 0 ? C[k - 1].view : V_ALL_L;
    const p = E.inOut(seg(tt, 0, 1.25));
    const dist = Math.hypot(cur.view.lon - prev.lon, cur.view.lat - prev.lat);
    const v = mixView(prev, cur.view, p, clamp(dist / 40, 0, .55));
    v.s *= 1 + .05 * seg(tt, 1.25, ITEM);
    return { v, k, tt };
  }
  function tour(t) {
    const { v, k, tt } = tourView(t);
    const c = C[k], P = merc(v, BOX_TOUR);
    drawMap(P, {
      fill: (cc, i) => i === k ? { a: 1, c: GOLD, glow: 45, stroke: '#fff', lw: 3 } : { a: i < k ? .9 : .55, c: i < k ? TEAL : ['#2f8f7c', '#1c5f5a'] },
      over: (path) => {
        // tiny countries get a ring
        const [x, y] = P(c.ll);
        if (c.area < 30000) { const [cx, cy] = P(d3.geoCentroid(c.fc)); ctx.beginPath(); ctx.arc(cx, cy, 34 + 6 * Math.sin(tt * 4), 0, TAU); ctx.strokeStyle = 'rgba(255,224,138,.9)'; ctx.lineWidth = 4; ctx.stroke(); }
        ripples(x, y, tt, 1.1, '255,90,110', 3, 70, .9);
        pin(x, y, seg(tt, .9, 1.7), '#ff3b5c', .8);
        const e = env(tt, 1.4, ITEM - .2, .4, .3);
        if (e.on) chip(`📍 ${c.cap}`, clamp(x, 160, 1080), y - 110 + e.dy, { size: 34, alpha: e.a, scale: e.s, bg: 'rgba(10,16,36,.85)', accent: ['#ff7a90', '#ff3b5c'] });
      },
    });
    vignette(.45);
    // progress strip (flags) at the top-left
    const lx = 70, ly = 62;
    C.forEach((cc, i) => {
      const x = lx + i * 46, on = i === k, done = i < k;
      txt(cc.flag, x, ly, { size: on ? 40 : 28, alpha: on ? 1 : done ? .85 : .35, shadow: false, weight: 700 });
    });
    card(c, k, tt);
  }
  function card(c, k, tt) {
    const e = env(tt, .85, ITEM - .25, .5, .3); if (!e.on) return;
    const cx = 1530, cy = 560, w = 700, h = 880, a = e.a, R = cx + w / 2 - 50, dx = (1 - e.p) * 80;
    ctx.save(); ctx.translate(dx, 0);
    panel(cx, cy, w, h, { alpha: a, accent: GOLD, r: 36 });
    const top = cy - h / 2;
    txt(`${iso(String(k + 1).padStart(2, '0'))} / 22`, cx - w / 2 + 80, top + 52, { size: 28, weight: 800, color: '#9fb4dd', alpha: a, shadow: false });
    txt(c.flag, R - 50, top + 110, { size: 92, alpha: a, shadow: false, weight: 700, scale: lerp(.6, 1, E.outBack(seg(tt, .9, 1.4))) });
    R_(c.name, R - 120, top + 112, { size: 70, alpha: a, shadow: false, maxW: 500 });
    ctx.fillStyle = `rgba(255,255,255,${.12 * a})`; ctx.fillRect(cx - w / 2 + 40, top + 180, w - 80, 2);
    const rows = [
      ['🏛️ العاصمة', c.cap, 1.4], ['📅 التأسيس', c.founded, 1.6], ['📍 أشهر معلم', c.mark, 1.8], ['🗣️ اللغة', c.lang, 2.0],
    ];
    rows.forEach(([lab, val, d], j) => {
      const ra = a * E.out(seg(tt, d, d + .4)), y = top + 232 + j * 98;
      R_(lab, R, y - 4, { size: 30, weight: 800, color: '#ffd86b', alpha: ra, shadow: false });
      R_(val, R, y + 42, { size: 38, weight: 700, alpha: ra, shadow: false, maxW: w - 90 });
    });
    // bars
    const pb = E.out(seg(tt, 2.2, 3.4)), y1 = top + 640, y2 = top + 730;
    const pa = a * E.out(seg(tt, 2.1, 2.5));
    R_('👥 السكان', R, y1 - 26, { size: 28, weight: 800, color: '#7fe3cf', alpha: pa, shadow: false });
    txt(iso(mil(c.pop * pb)), cx - w / 2 + 50, y1 - 26, { size: 30, weight: 800, alpha: pa, shadow: false, align: 'left' });
    bar(R, y1 + 14, w - 90, 18, Math.max(.012, c.pop / 107) * pb, TEAL, pa);
    R_('📐 المساحة', R, y2 - 26, { size: 28, weight: 800, color: '#ffc58a', alpha: pa, shadow: false });
    txt(iso(areaTxt(c.area * pb)), cx - w / 2 + 50, y2 - 26, { size: 30, weight: 800, alpha: pa, shadow: false, align: 'left' });
    bar(R, y2 + 14, w - 90, 18, Math.max(.012, c.area / 2381741) * pb, ['#ffb36b', '#e06a2a'], pa);
    // fact
    const fa = a * E.out(seg(tt, 3.6, 4.1));
    if (fa > 0) {
      rr(cx - w / 2 + 30, top + h - 115, w - 60, 86, 22); ctx.fillStyle = `rgba(255,204,0,${.95 * fa})`; ctx.fill();
      txt('💡 ' + c.fact, cx, top + h - 72, { size: 32, weight: 900, color: '#1a1405', alpha: fa, shadow: false, maxW: w - 100 });
    }
    ctx.restore();
  }

  function ranking(t) {
    const tt = t - T_RANK, sec = tt < 10 ? 0 : 1, lt = tt - sec * 10;
    const v = { ...V_ALL }; v.s *= 1.02;
    const key = sec ? 'pop' : 'area';
    const top = [...C].sort((a, b) => b[key] - a[key]).slice(0, 5);
    drawMap(merc(v, BOX_FULL), { fill: c => top.includes(c) ? { a: 1, c: sec ? TEAL : ['#ffb36b', '#e06a2a'], glow: 20 } : { a: .35, c: ['#2f8f7c', '#1c5f5a'] } });
    dim(.62);
    const e = env(lt, .1, 9.8, .5, .35);
    title(sec ? '👥 أكتر 5 دول عربية في عدد السكان' : '📐 أكبر 5 دول عربية في المساحة', sec ? 'بالمليون نسمة (تقريبًا)' : 'بالكيلومتر المربع', lt, .1, 9.8, 120);
    const max = top[0][key];
    top.forEach((c, i) => {
      const d = 1.2 + i * .45, a = e.a * E.out(seg(lt, d, d + .4)), y = 330 + i * 135, p = E.out(seg(lt, d, d + 1.4));
      if (a <= 0) return;
      txt(`${iso(String(i + 1))}`, 1760, y, { size: 56, color: '#ffd86b', alpha: a });
      txt(c.flag, 1660, y, { size: 64, alpha: a, weight: 700, shadow: false });
      R_(c.name, 1590, y, { size: 50, alpha: a });
      bar(1300, y, 1000, 46, c[key] / max * p, sec ? TEAL : ['#ffb36b', '#e06a2a'], a);
      const val = sec ? mil(c.pop * p) : areaTxt(c.area * p);
      txt(iso(val), 1300 - 1000 * (c[key] / max) * p - 20, y, { size: 36, weight: 800, alpha: a, align: 'right' });
    });
    const na = e.a * E.out(seg(lt, 4.5, 5));
    if (na > 0) chip(sec ? '🇪🇬 مصر لوحدها فيها أكتر من خُمس سكان الوطن العربي' : '🇧🇭 وأصغر دولة: البحرين… 786 كم² بس', W / 2, 1010, { size: 36, alpha: na, accent: GOLD });
  }

  function compare(t) {
    const tt = t - T_CMP, i = Math.min(CFG.compare.length - 1, Math.floor(tt / CMP_D)), lt = tt - i * CMP_D, c = CFG.compare[i];
    bgSpace(t); vignette(.4);
    title('⚖️ مقارنات هتصدمك', null, tt, .1, CFG.compare.length * CMP_D - .1, 110);
    const e = env(lt, .05, CMP_D - .05, .45, .3); if (!e.on) return;
    panel(W / 2, 560, 1500, 620, { alpha: e.a, scale: e.s, accent: [['#ffe08a', '#f0a020'], ['#3fd0b0', '#5cc8ff'], ['#c58bff', '#6a5cff'], ['#ff7a90', '#ffb36b']][i] });
    const pa = E.outBack(seg(lt, .3, .8)), pb = E.outBack(seg(lt, .5, 1.0));
    txt(c.a, W / 2 + 380, 440, { size: 70, alpha: e.a, scale: e.s * pa });
    txt(c.b, W / 2 - 380, 440, { size: 70, alpha: e.a, scale: e.s * pb });
    txt('VS', W / 2, 440, { size: 64, color: '#ffd86b', alpha: e.a * seg(lt, .6, .9), glow: 25, glowColor: '#ff8a00' });
    txt(iso(c.big), W / 2, 600, { size: 120, alpha: e.a * E.out(seg(lt, .9, 1.3)), scale: e.s * lerp(1.4, 1, E.out(seg(lt, .9, 1.3))), glow: 30, glowColor: '#ffcc55' });
    txt(c.line, W / 2, 740, { size: 44, weight: 800, color: '#dbe7ff', alpha: e.a * E.out(seg(lt, 1.3, 1.7)) });
  }

  const DIALECTS = [['مصري', [31, 27]], ['سوداني', [31, 15]], ['شامي', [37.5, 34.6]], ['عراقي', [44, 32]], ['خليجي', [51, 25.5]], ['يمني', [46, 15.6]], ['حساني', [-11, 20]], ['مغاربي (دارجة)', [-1, 31.5]], ['ليبي', [17, 27]]];
  const OTHERL = [['الأمازيغية', [3, 29], '#ff9de0'], ['الكردية', [44, 36.4], '#ff9de0'], ['الصومالية', [46, 6], '#ff9de0'], ['النوبية', [32, 21.5], '#ff9de0']];
  function langs(t) {
    const tt = t - T_LANG;
    const v = { ...V_ALL }; v.s *= lerp(1, 1.05, tt / 13);
    const P = merc(v, BOX_FULL);
    drawMap(P, {
      fill: () => ({ a: .8, c: ['#2f8f7c', '#1c5f5a'] }),
      over: () => {
        DIALECTS.forEach(([s, ll], i) => { const [x, y] = P(ll), d = 3 + i * .35, a = E.out(seg(tt, d, d + .4)) * (1 - seg(tt, 12.4, 12.9));
          chip(s, x, y, { size: 32, alpha: a, scale: lerp(.6, 1, E.outBack(seg(tt, d, d + .4))), bg: 'rgba(255,255,255,.92)', color: '#10203a', border: 'rgba(0,0,0,.1)' }); });
        OTHERL.forEach(([s, ll, col], i) => { const [x, y] = P(ll), d = 7.4 + i * .4, a = E.out(seg(tt, d, d + .4)) * (1 - seg(tt, 12.4, 12.9));
          chip(s, x, y, { size: 28, alpha: a, bg: 'rgba(120,30,110,.88)', accent: [col, '#c58bff'] }); });
      },
    });
    vignette(.55);
    title('🗣️ لغة واحدة… ولهجات كتير', 'العربية لغة رسمية في الـ22 دولة، ويتكلمها حوالي 400 مليون إنسان', tt, .2, 12.8, 100);
    const a = E.out(seg(tt, 7.2, 7.6)) * (1 - seg(tt, 12.4, 12.9));
    if (a > 0) chip('🟣 ولغات تانية رسمية أو منتشرة كمان', W / 2, 1010, { size: 34, alpha: a, accent: ['#ff9de0', '#c58bff'] });
  }

  const HIST = [['دمشق 🇸🇾', 'آلاف السنين', 0], ['بيروت 🇱🇧', '+5,000 سنة', .06], ['صنعاء 🇾🇪', '+2,500 سنة', .2], ['بغداد 🇮🇶', '762 م', .5], ['القاهرة 🇪🇬', '969 م', .58], ['الكويت 🇰🇼', '1613', .76], ['الرياض 🇸🇦', '1824', .87], ['نواكشوط 🇲🇷', '1958', 1]];
  function history(t) {
    const tt = t - T_HIST;
    bgSpace(t); vignette(.4);
    title('📜 عواصم عمرها آلاف السنين… وعواصم جديدة خالص', 'من الأقدم للأحدث', tt, .2, 10.8, 110);
    const x0 = 1760, x1 = 160, y = 600, lp = E.inOut(seg(tt, .8, 2.2)) * (1 - seg(tt, 10.4, 10.9));
    ctx.save(); ctx.globalAlpha = lp; ctx.strokeStyle = grad(GOLD, x0, 0, x1, 0); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(lerp(x0, x1, lp), y); ctx.stroke(); ctx.restore();
    HIST.forEach(([n, d, p], i) => {
      const x = lerp(x0, x1, p), dd = 1.5 + i * .8, a = E.out(seg(tt, dd, dd + .4)) * (1 - seg(tt, 10.4, 10.9)), up = i % 2 === 0 ? -1 : 1;
      if (a <= 0) return;
      ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = '#ffd86b'; ctx.beginPath(); ctx.arc(x, y, 14, 0, TAU); ctx.fill();
      ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x, y + up * 18); ctx.lineTo(x, y + up * 120); ctx.stroke(); ctx.restore();
      txt(n, x, y + up * 160, { size: 40, alpha: a, scale: lerp(.6, 1, E.outBack(seg(tt, dd, dd + .4))) });
      txt(iso(d), x, y + up * 210, { size: 32, weight: 800, color: '#ffd86b', alpha: a });
    });
    const a2 = E.out(seg(tt, 8.2, 8.6)) * (1 - seg(tt, 10.4, 10.9));
    if (a2 > 0) chip('نواكشوط اتبنت سنة 1958 بس… أحدث عاصمة عربية 🏗️', W / 2, 1000, { size: 36, alpha: a2, accent: GOLD });
  }

  function people(t) {
    const tt = t - T_PEOPLE;
    bgSpace(t); vignette(.4);
    title('🤝 الناس… أهم حاجة في الوطن العربي', null, tt, .2, 8.8, 110);
    const items = [['☕', 'القهوة العربية', 'على قايمة التراث العالمي لليونسكو', .8], ['🏠', 'الكرم والضيافة', '«البيت بيتك» مش مجرد كلمة', 1.6], ['🧑', 'مجتمع شاب', 'تقريبًا نص الناس تحت 25 سنة', 2.4]];
    items.forEach(([ic, h, s, d], i) => {
      const e = env(tt, d, 8.8, .5, .35); if (!e.on) return;
      const x = W / 2 + (1 - i) * 580, y = 560 + e.dy;
      panel(x, y, 520, 520, { alpha: e.a, scale: e.s, accent: [GOLD, TEAL, ['#c58bff', '#6a5cff']][i] });
      txt(ic, x, y - 120, { size: 130, alpha: e.a, scale: e.s, weight: 700, shadow: false });
      txt(h, x, y + 50, { size: 50, alpha: e.a, scale: e.s, shadow: false });
      txt(s, x, y + 130, { size: 30, weight: 700, color: '#cfe0ff', alpha: e.a, scale: e.s, shadow: false, maxW: 460 });
    });
  }

  function cta(t) {
    const tt = t - T_CTA;
    const v = { ...V_ALL }; v.s *= lerp(1.0, 1.08, tt / 9);
    drawMap(merc(v, BOX_FULL), { fill: (c, i) => ({ a: 1, c: GOLD, glow: 20 * (.5 + .5 * Math.sin(tt * 3 + i)) }) });
    dim(.5);
    const e = env(tt, .3, null, .6);
    txt('وانت من أنهي دولة؟ 👇', W / 2, 330 + e.dy, { size: 100, alpha: e.a, scale: e.s, glow: 30, glowColor: '#ffcc55' });
    marker('اكتبها في الكومنتات', W / 2, 480, tt, .9, { size: 70 });
    CFG.cta.forEach((s, i) => {
      const d = 1.2 + i * .3, a = E.out(seg(tt, d, d + .35));
      const col = i % 6, row = Math.floor(i / 6), x = W / 2 + (2.5 - col) * 260, y = 700 + row * 110 + Math.sin(tt * 2 + i) * 6;
      chip(s, x, y, { size: 38, alpha: a, scale: lerp(.5, 1, E.outBack(seg(tt, d, d + .35))), bg: 'rgba(255,255,255,.93)', color: '#10203a', border: 'rgba(0,0,0,.1)' });
    });
    const sa = E.out(seg(tt, 5, 5.5));
    if (sa > 0) chip('🔔 اشترك عشان تشوف رحلات جغرافية تانية', W / 2, 1000, { size: 36, alpha: sa, accent: ['#ff5a5a', '#ff2a6a'] });
    flash(seg(tt, 8.4, 9), '0,0,0');
  }

  function render(t) {
    frameReset();
    if (t < T_BIG) intro(t);
    else if (t < T_TOUR) {
      bigPicture(t);
      const x = seg(t, T_TOUR - .8, T_TOUR); if (x > 0) flash(x * .0);
    } else if (t < T_RANK) tour(t);
    else if (t < T_CMP) ranking(t);
    else if (t < T_LANG) compare(t);
    else if (t < T_HIST) langs(t);
    else if (t < T_PEOPLE) history(t);
    else if (t < T_CTA) people(t);
    else cta(t);
    // chapter crossfades
    for (const tc of [T_BIG, T_TOUR, T_RANK, T_CMP, T_LANG, T_HIST, T_PEOPLE, T_CTA]) {
      const d = Math.abs(t - tc); if (d < .35) flash((1 - d / .35) * .55, '0,0,0');
    }
    post(t);
  }
  window.SCENE = { render, duration: D, cues };
})();
