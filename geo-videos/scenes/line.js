/* Series: لو مشيت على خط مستقيم — walk around the world along one line and count the countries. */
(() => {
  const { W, H, TAU, CFG, ctx, byId, clamp, lerp, seg, E, txt, env, chip, marker, panel, background, post, flash, globe, ripples, badge, bubbles, frameReset, iso, fmt, measure } = G;
  const LAT = CFG.lat, L0 = CFG.lon0;
  const S = CFG.stops; // [{lon (0..360 from L0), id|null, name, flag, water?}]
  // time -> travelled degrees, keyframes from config [[t, deg]]
  const K = CFG.pace;
  const TJ0 = K[0][0], TJ1 = K[K.length - 1][0];
  const TSUM = TJ1 + .3, TCTA = TSUM + 4.4, D = TCTA + 3.6;
  function deg(t) {
    if (t <= K[0][0]) return 0; if (t >= TJ1) return 360;
    let i = 0; while (t > K[i + 1][0]) i++;
    const [t0, d0] = K[i], [t1, d1] = K[i + 1], p = (t - t0) / (t1 - t0);
    return lerp(d0, d1, i === 0 ? E.in(p) * .4 + p * .6 : i === K.length - 2 ? E.out(p) * .4 + p * .6 : p);
  }
  const tAt = d => { let lo = TJ0, hi = TJ1; for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; if (deg(m) < d) lo = m; else hi = m; } return lo; };
  const stopT = S.map(s => tAt(s.lon));
  const feats = S.map(s => s.id ? byId(s.id) : null);
  const landStops = S.filter(s => !s.water);
  const lonAt = d => { let l = L0 + d; while (l > 180) l -= 360; return l; };
  const lineTo = d => ({ type: 'LineString', coordinates: d3.range(0, d + .001, .5).concat([d]).map(x => [lonAt(x), LAT]) });
  const circumference = CFG.lengthKm || Math.round(TAU * 6371 * Math.cos(LAT * Math.PI / 180));

  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'boom', { g: .5 }); cue(.2, 'whoosh', { d: .35, f0: 1200, f1: 5000, g: .25 }); cue(.75, 'hit', { g: .7 }); cue(1.7, 'pop', { f: 700 });
  cue(TJ0 - .2, 'whoosh', { d: 1.0, f0: 300, f1: 3000, g: .4 });
  S.forEach((s, i) => { cue(stopT[i], s.water ? 'pop' : 'ding', s.water ? { f: 500, g: .3 } : { f: 880 * Math.pow(2, (i % 7) / 12 * 2), g: .4 }); if (!s.water) cue(stopT[i], 'pop', { f: 700 + i * 30, g: .3 }); });
  cue(TJ1, 'hit', { g: .7 }); cue(TSUM + .4, 'pop', { f: 600 });
  landStops.forEach((_, i) => cue(TSUM + .8 + i * .12, 'tick', { f: 1600 + i * 120, g: .3 }));
  cue(TCTA, 'hit', { g: .6 }); [.1, .45, .9].forEach((d, k) => cue(TCTA + d, 'pop', { f: 600 + k * 150 }));
  CFG.cta.forEach((_, i) => cue(TCTA + 1.0 + i * .32, 'pop', { f: 900 + i * 60, d: .1, g: .25 }));

  function state(t) {
    const d = deg(t);
    const intro = E.inOut(seg(t, 0, TJ0));
    const out = E.inOut(seg(t, TJ1, TSUM + .6));
    return { cx: W / 2, cy: lerp(lerp(1150, 1020, intro), 1300, out), r: lerp(lerp(400, 560, intro), 330, out), center: [lonAt(d) + lerp(-25, 8, intro) + t * 3 * out, LAT + lerp(25, 20, intro)] };
  }
  function render(t) {
    frameReset(); background(t);
    const d = deg(t), st = state(t);
    const hl = [];
    S.forEach((s, i) => { if (feats[i] && t >= stopT[i]) hl.push({ f: feats[i], a: E.out(seg(t, stopT[i], stopT[i] + .35)), glow: 20 * (1 - seg(t, stopT[i] + .3, stopT[i] + 1.2)) }); });
    const P = globe(st, {
      hl,
      over: (path) => {
        // full line (faint) and travelled part (glowing)
        ctx.save(); ctx.setLineDash([10, 12]); ctx.strokeStyle = 'rgba(255,255,255,.35)'; ctx.lineWidth = 3; ctx.beginPath(); path(lineTo(360)); ctx.stroke(); ctx.restore();
        if (d > 0) { ctx.save(); ctx.lineCap = 'round'; ctx.shadowColor = '#ffd23f'; ctx.shadowBlur = 25; ctx.strokeStyle = '#ffd23f'; ctx.lineWidth = 7; ctx.beginPath(); path(lineTo(d)); ctx.stroke(); ctx.restore(); }
      },
    });
    // walker
    if (t > TJ0 - .3 && t < TSUM + .5) {
      const p = [lonAt(d), LAT], [x, y] = P(p);
      if (d3.geoDistance(p, st.center) < Math.PI / 2) {
        ripples(x, y, t, TJ0, '255,210,63', 2, 50, 1.4);
        ctx.save(); ctx.shadowColor = '#fff'; ctx.shadowBlur = 25; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, 12, 0, TAU); ctx.fill(); ctx.restore();
        ctx.save(); ctx.translate(x, y - 46); ctx.scale(-1, 1); txt('🚶‍♂️', 0, 0, { size: 54, shadow: false, alpha: 1 - seg(t, TJ1, TJ1 + .3) }); ctx.restore(); // emoji faces left; we walk east
      }
    }
    // ---- hook ----
    if (t < TJ0 + .2) {
      const hide = seg(t, TJ0 - .2, TJ0 + .15);
      const e = env(t, .1, null, .45);
      txt(CFG.hook1, W / 2, 390 + e.dy - hide * 40, { size: 70, alpha: e.a * (1 - hide), scale: e.s, stroke: 11, maxW: 1000 });
      marker(CFG.hook2, W / 2, 520, t, .6, { size: 100, hide });
      const e2 = env(t, 1.6, null, .4);
      chip(CFG.hook3, W / 2, 1650 + e2.dy, { size: 38, alpha: e2.a * (1 - hide), scale: e2.s, accent: ['#ffd23f', '#ff8a00'] });
    }
    // ---- journey HUD ----
    {
      const e = env(t, TJ0, TSUM, .45, .3);
      if (e.on) {
        const n = landStops.filter(s => t >= stopT[S.indexOf(s)]).length;
        panel(W / 2 + 230, 360 + e.dy, 400, 150, { alpha: e.a, scale: e.s, accent: ['#ffd23f', '#ff8a00'], r: 30 });
        txt('🌍 عدد الدول', W / 2 + 230, 325 + e.dy, { size: 30, weight: 700, color: 'rgba(255,255,255,.75)', alpha: e.a, shadow: false });
        const pop = 1 + .25 * (1 - E.out(seg(t, stopT[S.findIndex((s, i) => !s.water && t >= stopT[i] && t < stopT[i] + .35)] || -9, (stopT[S.findIndex((s, i) => !s.water && t >= stopT[i] && t < stopT[i] + .35)] || -9) + .35)));
        txt(String(n), W / 2 + 230, 385 + e.dy, { size: 72 * pop, color: '#ffd23f', alpha: e.a, shadow: false });
        panel(W / 2 - 230, 360 + e.dy, 400, 150, { alpha: e.a, scale: e.s, r: 30 });
        txt('📏 المسافة', W / 2 - 230, 325 + e.dy, { size: 30, weight: 700, color: 'rgba(255,255,255,.75)', alpha: e.a, shadow: false });
        txt(`${fmt(circumference * d / 360)} كم`, W / 2 - 230, 385 + e.dy, { size: 54, color: '#9ff8ff', alpha: e.a, shadow: false });
      }
    }
    // current stop name
    S.forEach((s, i) => {
      const t0 = stopT[i], t1 = i < S.length - 1 ? Math.min(stopT[i + 1], t0 + 2.2) : t0 + 2.2;
      const e = env(t, t0, Math.max(t1, t0 + .7), .3, .2);
      if (!e.on) return;
      if (s.water) chip(`🌊 ${s.name}`, W / 2, 1640 + e.dy, { size: 44, alpha: e.a, scale: e.s, bg: 'rgba(0,40,90,.8)', accent: ['#4fd1ff', '#9ff8ff'] });
      else { chip(`${s.flag} ${s.name}`, W / 2, 1640 + e.dy, { size: 56, alpha: e.a, scale: e.s, accent: ['#ffd23f', '#ff8a00'] }); if (s.note) txt(s.note, W / 2, 1745 + e.dy, { size: 32, weight: 800, alpha: e.a, stroke: 7 }); }
    });
    // ocean labels
    for (const o of CFG.oceans) { const e = env(t, tAt(o.from), tAt(o.to), .4, .4); if (e.on) txt(o.name, W / 2, 560 + e.dy, { size: 48, color: '#9ff8ff', alpha: e.a * .9, stroke: 8 }); }
    // ---- summary ----
    {
      const e = env(t, TSUM, TCTA + .1, .45, .3);
      if (e.on) {
        marker(CFG.sum1, W / 2, 400, t, TSUM, { size: 84, hide: seg(t, TCTA - .2, TCTA + .1) });
        txt(CFG.sum2, W / 2, 530 + e.dy, { size: 44, alpha: e.a, scale: e.s, stroke: 9, maxW: 1000 });
        // flags grid
        const cols = 6;
        landStops.forEach((s, i) => {
          const r = Math.floor(i / cols), c = i % cols, nInRow = Math.min(cols, landStops.length - r * cols);
          const x = W / 2 + ((nInRow - 1) / 2 - c) * 150, y = 680 + r * 130 + e.dy;
          const ef = env(t, TSUM + .8 + i * .12, TCTA + .1, .35, .3);
          txt(s.flag, x, y, { size: 96, alpha: ef.a, scale: ef.s, shadow: false });
        });
        const e2 = env(t, TSUM + 2.2, TCTA + .1, .4, .3);
        chip(`📏 طول الخط: ${fmt(circumference)} كم`, W / 2, 1650 + e2.dy, { size: 40, alpha: e2.a, scale: e2.s, accent: ['#4fd1ff', '#b36bff'] });
      }
    }
    // ---- CTA ----
    if (t > TCTA - .05) {
      const hide = seg(t, D - .35, D);
      ctx.fillStyle = `rgba(2,6,20,${.4 * E.out(seg(t, TCTA, TCTA + .5)) * (1 - hide)})`; ctx.fillRect(0, 0, W, H);
      const e1 = env(t, TCTA + .1, null, .45);
      txt(CFG.cta1, W / 2, 420 + e1.dy - hide * 40, { size: 62, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 11, maxW: 1000 });
      marker(CFG.cta2, W / 2, 550, t, TCTA + .45, { size: 84, hide, rot: .02 });
      const e3 = env(t, TCTA + .9, null, .45);
      txt('اكتبه في الكومنتات 👇 وأمشيه الحلقة الجاية', W / 2, 690 + e3.dy - hide * 40, { size: 44, alpha: e3.a * (1 - hide), scale: e3.s, stroke: 9, maxW: 980 });
      bubbles(t, TCTA + 1.0, CFG.cta, hide);
    }
    flash((1 - E.out(seg(t, 0, .35))) * .8);
    badge(t); post(t);
  }
  window.SCENE = { duration: D, cues, render, drops: [] };
})();
