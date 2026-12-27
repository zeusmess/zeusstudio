/* Series: ماحدش يعرفها — rare geography facts. The globe flies to each place, zooms in, and the fact is drawn on the map.
   Each fact (episode JSON): c [lon,lat], r (zoom), title, head, lines[], stat?, hl[{id,c,a}], pins[], dots[], geoLines[{pts,color,dash}],
   labels[{at,text,dx,dy,small}], water[{pts,w}], orbiter{text,label}. */
(() => {
  const { W, H, TAU, CFG, ctx, byId, clamp, lerp, seg, E, expLerp, txt, env, chip, marker, panel, background, post, flash, globe, ripples, pin, badge, bubbles, frameReset, hash } = G;
  const F = CFG.facts;
  const START = CFG.start ?? 3.2, FDS = CFG.fds ?? F.map(() => CFG.fd ?? 5.8);
  const TS = FDS.map((_, i) => START + FDS.slice(0, i).reduce((a, b) => a + b, 0));
  const TC = START + FDS.reduce((a, b) => a + b, 0), D = TC + (CFG.tail ?? 3.6);
  const idx = t => { let i = 0; while (i < F.length - 1 && t >= TS[i + 1]) i++; return i; };
  const CY = 1000, HOOK_R = 470;
  const hookC = t => [15 + t * 9, 22];
  const feats = F.map(f => (f.hl || []).map(h => ({ ...h, f: byId(h.id) })));

  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'boom', { g: .5 }); cue(.2, 'whoosh', { d: .35, f0: 1200, f1: 5000, g: .25 }); cue(.7, 'hit', { g: .7 }); cue(1.5, 'pop', { f: 700 });
  F.forEach((f, i) => {
    const T0 = TS[i];
    cue(T0, 'whoosh', { d: 1.25, f0: 300, f1: 3200, g: .4 }); cue(T0 + .15, 'pop', { f: 520 + i * 40 });
    cue(T0 + 1.3, 'hit', { g: .5 }); cue(T0 + 1.4, 'ding', { f: 1046.5 + i * 60 });
    cue(T0 + 2.0, 'pop', { f: 640 }); (f.lines || []).forEach((_, k) => cue(T0 + 2.4 + k * .45, 'pop', { f: 760 + k * 80, g: .25 }));
    if (f.orbiter) cue(T0 + 2.2, 'whoosh', { d: 2.4, f0: 2500, f1: 600, g: .22 });
  });
  cue(TC, 'hit', { g: .6 }); [.1, .45].forEach((d, k) => cue(TC + d, 'pop', { f: 600 + k * 150 }));
  CFG.cta.forEach((_, i) => cue(TC + 1.0 + i * .32, 'pop', { f: 900 + i * 60, d: .1, g: .25 }));

  // camera: fly between facts, zooming out mid-flight
  function cam(t) {
    if (t < START) return { center: hookC(t), r: HOOK_R * lerp(.9, 1, E.out(seg(t, 0, 1.2))) };
    if (t >= TC) {
      const last = F[F.length - 1], p = E.inOut(seg(t, TC, TC + 1.6));
      return { center: d3.geoInterpolate(last.c, [30, 22])(p), r: expLerp(last.r * 1.04, HOOK_R, p) };
    }
    const i = idx(t), u = t - TS[i], FD = FDS[i];
    const prevC = i === 0 ? hookC(START) : F[i - 1].c, prevR = i === 0 ? HOOK_R : F[i - 1].r * 1.04;
    const p = seg(u, 0, 1.35), q = E.inOut(p);
    const dist = d3.geoDistance(prevC, F[i].c);
    const rMid = Math.min(prevR, F[i].r, dist > .35 ? 520 : 1400);
    const r = p < .5 ? expLerp(prevR, rMid, E.inOut(p * 2)) : expLerp(rMid, F[i].r, E.inOut((p - .5) * 2));
    return { center: d3.geoInterpolate(prevC, F[i].c)(q), r: r * (1 + .04 * seg(u, 1.35, FD)) };
  }

  function dashLine(path, pts, color, a, w = 4) {
    ctx.save(); ctx.globalAlpha *= a; ctx.setLineDash([16, 12]); ctx.lineCap = 'round';
    ctx.beginPath(); path({ type: 'LineString', coordinates: pts }); ctx.strokeStyle = 'rgba(0,0,0,.45)'; ctx.lineWidth = w + 4; ctx.stroke();
    ctx.strokeStyle = color; ctx.lineWidth = w; ctx.stroke(); ctx.restore();
  }
  function drawWater(P, pts, wDeg, r, a) {
    const px = Math.max(6, wDeg * Math.PI / 180 * r);
    const xy = pts.map(p => P(p)).filter(Boolean);
    ctx.save(); ctx.globalAlpha *= a; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); xy.forEach(([x, y], k) => k ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
    ctx.shadowColor = '#4fd1ff'; ctx.shadowBlur = 40; ctx.strokeStyle = '#1d8fe0'; ctx.lineWidth = px + 10; ctx.stroke();
    ctx.shadowBlur = 0; ctx.strokeStyle = '#5fd0ff'; ctx.lineWidth = px; ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,.5)'; ctx.lineWidth = px * .25; ctx.stroke(); ctx.restore();
  }

  function render(t) {
    frameReset(); background(t);
    const cm = cam(t), st = { cx: W / 2, cy: CY, r: cm.r, center: cm.center };
    const i = t < START || t >= TC ? -1 : idx(t);
    const T0 = i >= 0 ? TS[i] : 0, FD = i >= 0 ? FDS[i] : 1, f = i >= 0 ? F[i] : null;
    const show = i >= 0 ? E.out(seg(t, T0 + 1.0, T0 + 1.5)) * (1 - seg(t, T0 + FD - .35, T0 + FD)) : 0;
    const hl = i >= 0 ? feats[i].map(h => ({ f: h.f, a: (h.a ?? .82) * show, c: h.c, glow: 20 })) : [];

    globe(st, {
      hl,
      over: (path, P) => {
        if (!f || show <= 0) return;
        for (const g of f.geoLines || []) dashLine(path, g.pts, g.color, show * E.out(seg(t, T0 + 1.3, T0 + 1.9)), 4);
        for (const w of f.water || []) drawWater(P, w.pts, w.w, cm.r, show);
        for (const d of f.dots || []) { const p = P(d); if (!p) continue; ctx.save(); ctx.globalAlpha = show; ctx.shadowColor = '#fff'; ctx.shadowBlur = 20; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(p[0], p[1], 9, 0, TAU); ctx.fill(); ctx.restore(); ripples(p[0], p[1], t, T0 + 1.3, '255,230,120', 2, 70, .7); }
        for (const pn of f.pins || []) { const p = P(pn); if (!p) continue; ripples(p[0], p[1], t, T0 + 1.5, '255,70,100', 3, 140, .7); pin(p[0], p[1], seg(t, T0 + 1.2, T0 + 1.9) * (1 - seg(t, T0 + FD - .35, T0 + FD)), '#ff3b5c', .9); }
        (f.labels || []).forEach((l, k) => {
          const p = P(l.at); if (!p) return;
          const e = env(t, T0 + 1.7 + k * .25, T0 + FD, .4, .3); if (!e.on) return;
          const x = p[0] + l.dx, y = p[1] + l.dy;
          if (l.dx || l.dy) { ctx.save(); ctx.globalAlpha = e.a; ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(x, y); ctx.stroke(); ctx.restore(); }
          chip(l.text, x, y, { size: l.small ? 30 : 38, alpha: e.a, scale: e.s, bg: 'rgba(8,14,34,.82)', accent: l.small ? null : ['#ffd86b', '#f59e0b'] });
        });
        if (f.orbiter) {
          const pn = P((f.pins || [f.c])[0]); if (!pn) return;
          const p = seg(t, T0 + 2.2, T0 + 5.2), a = Math.sin(Math.PI * p) * show;
          const x = lerp(W + 60, -60, p), y = pn[1] - 330 - Math.sin(Math.PI * p) * 60;
          ctx.save(); ctx.globalAlpha = a * .8; ctx.setLineDash([6, 10]); ctx.strokeStyle = 'rgba(160,220,255,.8)'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(pn[0], pn[1] - 70); ctx.lineTo(x, y + 30); ctx.stroke(); ctx.restore();
          txt(f.orbiter.text, x, y, { size: 84, alpha: a, shadow: false, glow: 30, glowColor: 'rgba(120,200,255,.9)' });
          txt(f.orbiter.label, x, y - 74, { size: 30, weight: 800, alpha: a, stroke: 7 });
        }
      }
    });

    // ---- hook ----
    if (t < START + .4) {
      const hide = seg(t, START - .3, START);
      const e = env(t, .1, null, .45);
      txt(CFG.hook1, W / 2, 380 + e.dy - hide * 40, { size: 72, alpha: e.a * (1 - hide), scale: e.s, stroke: 12 });
      marker(CFG.hook2, W / 2, 510, t, .55, { size: 112, hide });
      const e2 = env(t, 1.4, null, .4);
      chip(CFG.hook3, W / 2, 1560 + e2.dy, { size: 40, alpha: e2.a * (1 - hide), scale: e2.s, accent: ['#4fd1ff', '#b36bff'] });
    }
    // ---- fact ----
    if (f) {
      const out = T0 + FD;
      const e0 = env(t, T0 + .1, out, .35, .3);
      chip(`🤫 معلومة ${i + 1} من ${F.length}`, W / 2, 310 + e0.dy, { size: 38, alpha: e0.a, scale: e0.s, accent: ['#ffd86b', '#f59e0b'] });
      marker(f.title, W / 2, 440, t, T0 + 1.35, { size: 88, hide: seg(t, out - .3, out) });
      const ep = env(t, T0 + 2.0, out, .45, .3);
      if (ep.on) {
        const nL = (f.lines || []).length + (f.stat ? 1 : 0), h = 150 + nL * 62;
        const cy = 1470 + h / 2 - 130;
        panel(W / 2, cy + ep.dy, 1000, h, { alpha: ep.a, scale: ep.s, accent: ['#ffd86b', '#b36bff'] });
        let y = cy - h / 2 + 62 + ep.dy;
        txt(f.head, W / 2, y, { size: 42, color: '#ffd23f', alpha: ep.a, scale: ep.s, shadow: false, maxW: 920 });
        (f.lines || []).forEach((s, k) => { const el = env(t, T0 + 2.4 + k * .45, out, .35, .3); y += 62; txt(s, W / 2, y + el.dy * .4, { size: 37, weight: 800, alpha: el.a, shadow: false, maxW: 920 }); });
        if (f.stat) { const el = env(t, T0 + 2.4 + (f.lines || []).length * .45, out, .35, .3); y += 66; chip(f.stat, W / 2, y + el.dy * .4, { size: 31, alpha: el.a, bg: 'rgba(79,209,255,.16)', border: 'rgba(79,209,255,.6)', color: '#bfefff' }); }
      }
      // progress dots
      for (let k = 0; k < F.length; k++) { ctx.fillStyle = k < i ? 'rgba(255,210,63,.9)' : k === i ? '#ffd23f' : 'rgba(255,255,255,.25)'; ctx.beginPath(); ctx.arc(W / 2 + (k - (F.length - 1) / 2) * 34, 1705, k === i ? 9 : 6, 0, TAU); ctx.fill(); }
    }
    // ---- CTA ----
    if (t > TC - .05) {
      const hide = seg(t, D - .35, D);
      ctx.fillStyle = `rgba(2,6,20,${.5 * E.out(seg(t, TC, TC + .5)) * (1 - hide)})`; ctx.fillRect(0, 0, W, H);
      const e1 = env(t, TC + .1, null, .45);
      txt(CFG.cta1, W / 2, 520 + e1.dy - hide * 40, { size: 66, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 12 });
      marker(CFG.cta2, W / 2, 650, t, TC + .45, { size: 90, hide, rot: .02 });
      bubbles(t, TC + 1.0, CFG.cta, hide);
    }
    flash((1 - E.out(seg(t, 0, .35))) * .8);
    if (i >= 0) flash((1 - E.out(seg(t, T0 + 1.3, T0 + 1.6))) * .25 * (t > T0 + 1.3));
    badge(t); post(t);
  }
  window.SCENE = { duration: D, cues, render, drops: [] };
})();
