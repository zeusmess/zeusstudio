/* Series: الحجم الحقيقي — the Mercator map lies; drag countries to show their true size. */
(() => {
  const { W, H, TAU, CFG, ctx, byId, clamp, lerp, seg, E, expLerp, txt, env, chip, marker, panel, background, post, flash, flatMap, moveFeature, badge, bubbles, frameReset, iso } = G;
  const M = CFG.moves; // [{id, to:[lon,lat], ...texts}]
  const D = 31.0;
  // timeline
  const T = { hook: 0, m: [[3.2, 8.8], [8.8, 15.6], [15.6, 22.4]], why: 22.4, cta: 27.4, end: D };
  const feats = M.map(m => byId(m.id));
  const cents = feats.map(f => d3.geoCentroid(f));
  const extraOutline = (CFG.compareIds || []).map(byId);
  // camera keyframes [t, lon, lat, scale]
  const CAM = [[0, -22, 52, 520], [3.2, -20, 46, 480], [6.4, -4, 26, 470], [8.8, -2, 26, 470], [10.2, 16, 41, 1050], [15.2, 16, 41, 1050], [16.9, 62, 34, 330], [22.4, 62, 34, 330], [27.4, 30, 30, 330], [D, -22, 52, 520]];
  function cam(t) {
    let i = 0; while (i < CAM.length - 2 && t > CAM[i + 1][0]) i++;
    const [t0, a0, b0, s0] = CAM[i], [t1, a1, b1, s1] = CAM[i + 1], p = E.inOut(seg(t, t0, t1));
    return d3.geoMercator().center([lerp(a0, a1, p), lerp(b0, b1, p)]).scale(expLerp(s0, s1, p)).translate([W / 2, 1080]).clipExtent([[-10, -10], [W + 10, H + 10]]);
  }
  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'boom', { g: .5 }); cue(.15, 'whoosh', { d: .35, f0: 1200, f1: 5000, g: .2 }); cue(.7, 'hit', { g: .7 }); cue(2.0, 'pop', { f: 650 });
  M.forEach((m, i) => { const [a, b] = T.m[i]; cue(a + .1, 'pop', { f: 520 + i * 80 }); cue(a + .4, 'whoosh', { d: 2.8, f0: 300, f1: 2400, g: .45 }); cue(a + 3.3, 'hit', { g: .55 }); cue(a + 3.4, 'ding', { f: 1318 }); cue(a + 4.2, 'pop', { f: 700 }); });
  cue(T.why, 'whoosh', { d: .5, f0: 600, f1: 5000 }); cue(T.why + .3, 'pop', { f: 600 });
  for (let k = 0; k < 7; k++) cue(T.why + 1.0 + k * .22, 'tick', { f: 1800 + k * 200, g: .25 });
  cue(T.cta, 'hit', { g: .6 }); [.1, .45, .9].forEach((d, k) => cue(T.cta + d, 'pop', { f: 600 + k * 150 }));
  CFG.cta.forEach((_, i) => cue(T.cta + 1.0 + i * .32, 'pop', { f: 900 + i * 60, d: .1, g: .25 }));

  function render(t) {
    frameReset();
    const P = cam(t);
    // moved shapes
    const hl = [], ghosts = [];
    M.forEach((m, i) => {
      const [a, b] = T.m[i];
      const showGhost = i === 0 ? t < T.m[0][1] : t >= a && t < b;
      if (t < a - (i === 0 ? 3.2 : 0)) return;
      const p = E.inOut(seg(t, a + .4, a + 3.3));
      const c = d3.geoInterpolate(cents[i], m.to)(p);
      const f = p > 0 ? moveFeature(feats[i], cents[i], c) : feats[i];
      const active = t < b + (i === M.length - 1 ? 5 : 0);
      if (showGhost && p > 0) ghosts.push(feats[i]);
      if (active || i === M.length - 1) hl.push({ f, a: (t < b ? 1 : 1 - seg(t, b, b + .4)) * (i === M.length - 1 && t >= b ? .8 : 1), c: m.colors, glow: 30, lw: 3 });
    });
    const compare = (t > 9.0 && t < 15.6) ? extraOutline.map(f => ({ f, a: E.out(seg(t, 9.2, 9.8)) * (1 - seg(t, 15.2, 15.6)) * .85, c: ['#3b82f6', '#1e40af'], lw: 3 })) : [];
    const path = flatMap(P, { hl: [...compare, ...hl] });
    // ghost outlines of the original positions
    ctx.save(); ctx.setLineDash([12, 10]); ctx.lineDashOffset = -t * 30; ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(255,255,255,.85)';
    for (const f of ghosts) { ctx.beginPath(); path(f); ctx.stroke(); }
    ctx.restore();
    // greenland pulse in hook
    if (t < 3.4) { const f = feats[0]; const pulse = .5 + .5 * Math.sin(t * 6); ctx.save(); ctx.globalAlpha = .35 + .35 * pulse; ctx.shadowColor = '#fff'; ctx.shadowBlur = 40; ctx.lineWidth = 5; ctx.strokeStyle = '#fff'; ctx.beginPath(); path(f); ctx.stroke(); ctx.restore(); }
    // labels on the moving shapes
    M.forEach((m, i) => {
      const [a, b] = T.m[i];
      if (t < a || t > b + (i === M.length - 1 ? 5 : 0)) return;
      const p = E.inOut(seg(t, a + .4, a + 3.3));
      const c = d3.geoInterpolate(cents[i], m.to)(p), [x, y] = P(c);
      const e = env(t, a + .2, i === M.length - 1 ? T.cta : b, .4, .3);
      txt(`${m.flag} ${m.name}`, x, y, { size: 46, alpha: e.a, scale: e.s, stroke: 9 });
    });
    // ---------- texts ----------
    const hide0 = seg(t, 3.0, 3.3);
    { const e = env(t, .1, null, .45); txt('الخريطة اللي اتعلمتها في المدرسة…', W / 2, 390 + e.dy - hide0 * 40, { size: 60, alpha: e.a * (1 - hide0), scale: e.s, stroke: 10, maxW: 1000 }); }
    marker('بتكدب عليك 🤥', W / 2, 510, t, .6, { size: 116, hide: hide0 });
    { const e = env(t, 1.9, 3.2, .4, .3); chip(`${M[0].flag} ${M[0].name} شكلها قد أفريقيا كلها!`, W / 2, 1650 + e.dy, { size: 42, alpha: e.a, scale: e.s, accent: ['#fff', '#4fd1ff'] }); }
    M.forEach((m, i) => {
      const [a, b] = T.m[i];
      const end = i === M.length - 1 ? T.why : b;
      { const e = env(t, a + .05, end, .45, .3); txt(m.q, W / 2, 390 + e.dy, { size: 62, alpha: e.a, scale: e.s, stroke: 10, maxW: 1000 }); }
      if (t > a + 3.3) marker(m.answer, W / 2, 510, t, a + 3.35, { size: 76, hide: seg(t, end - .3, end), colors: m.markerColors || ['#ffcc00', '#ff8a00'] });
      { const e = env(t, a + 4.1, end, .4, .3); chip(m.stat, W / 2, 1650 + e.dy, { size: 36, weight: 800, alpha: e.a, scale: e.s, bg: 'rgba(0,0,0,.7)', accent: ['#ffcc00', '#4fd1ff'] }); }
    });
    // ---------- why it lies ----------
    {
      const e = env(t, T.why + .1, T.cta, .45, .3);
      if (e.on) {
        // equal 6° circles at many latitudes: Mercator inflates them towards the poles
        ctx.save(); ctx.globalAlpha = e.a;
        const lats = [-60, -40, -20, 0, 20, 40, 60, 72];
        lats.forEach((la, k) => { const pk = E.outBack(seg(t, T.why + 1.0 + k * .22, T.why + 1.5 + k * .22)); if (pk <= 0) return;
          const circ = d3.geoCircle().center([lerp(5, 85, k / 7), la]).radius(5 * pk)();
          ctx.beginPath(); path(circ); ctx.fillStyle = 'rgba(255,90,120,.45)'; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.stroke(); });
        ctx.restore();
        panel(W / 2, 470 + e.dy, 960, 300, { alpha: e.a, scale: e.s });
        txt('طب ليه الخريطة بتكدب؟ 🤔', W / 2, 375 + e.dy, { size: 54, color: '#ffd23f', alpha: e.a, scale: e.s, shadow: false });
        txt('عشان بنفرد كورة على ورقة مستطيلة…', W / 2, 460 + e.dy, { size: 40, weight: 800, alpha: e.a, scale: e.s, shadow: false, maxW: 900 });
        txt('فكل ما تقرّب من القطب، الحاجات بتتمط وتكبر', W / 2, 535 + e.dy, { size: 38, weight: 800, alpha: e.a, scale: e.s, shadow: false, maxW: 900 });
        const e2 = env(t, T.why + 2.6, T.cta, .4, .3);
        chip('🔴 الدواير دي كلها نفس الحجم في الحقيقة!', W / 2, 1650 + e2.dy, { size: 38, alpha: e2.a, scale: e2.s, accent: ['#ff5a78', '#ffcc00'] });
      }
    }
    // ---------- CTA ----------
    if (t > T.cta - .1) {
      const hide = seg(t, D - .35, D), t0 = T.cta;
      ctx.fillStyle = `rgba(2,6,20,${.55 * E.out(seg(t, t0, t0 + .5)) * (1 - hide)})`; ctx.fillRect(0, 0, W, H);
      const e1 = env(t, t0 + .1, null, .45);
      txt('وإنت بقى… 👀', W / 2, 520 + e1.dy - hide * 40, { size: 66, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 11 });
      marker('بلدك حجمها الحقيقي قد إيه؟', W / 2, 650, t, t0 + .45, { size: 76, hide, rot: .02 });
      const e3 = env(t, t0 + .9, null, .45);
      txt('اكتبها في الكومنتات 👇 وأعملها الحلقة الجاية', W / 2, 790 + e3.dy - hide * 40, { size: 44, alpha: e3.a * (1 - hide), scale: e3.s, stroke: 9, maxW: 980 });
      bubbles(t, t0 + 1.0, CFG.cta, hide);
    }
    flash((1 - E.out(seg(t, 0, .35))) * .8);
    badge(t);
    post(t);
  }
  window.SCENE = { duration: D, cues, render, drops: [[2.6, 3.2]] };
})();
