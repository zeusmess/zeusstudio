/* Series: توب 10 — countdown ranking with country shapes drawn at the SAME scale (true relative size). */
(() => {
  const { W, H, TAU, CFG, ctx, byId, clamp, lerp, seg, E, txt, env, chip, marker, panel, background, post, flash, globe, badge, bubbles, frameReset, fmt, iso, measure } = G;
  const L = CFG.items; // rank 1..10, shown from last to first
  const ITEM = 2.35, START = 3.2, N = L.length;
  const TFIN = START + N * ITEM, TCTA = TFIN + 4.6, D = TCTA + 3.6;
  const feats = L.map(i => byId(i.id));
  const cents = feats.map(f => d3.geoCentroid(f));
  const BOX = [[70, 640], [1010, 1420]];
  // common scale: fit the biggest (rank 1) into the box, use that scale for all
  const proj = (i, k = 1) => d3.geoAzimuthalEqualArea().rotate([-cents[i][0], -cents[i][1]]);
  const base = proj(0).fitExtent(BOX, feats[0]);
  const S = base.scale();
  const shapeP = (i, cx, cy, k = 1) => proj(i).scale(S * k).translate([0, 0]).center([0, 0]).translate([cx, cy]);
  const order = d3.range(N).reverse(); // 10 -> 1
  const cmp = CFG.compare && byId(CFG.compare.id), cmpC = cmp && d3.geoCentroid(cmp);

  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'boom', { g: .5 }); cue(.2, 'whoosh', { d: .35, f0: 1200, f1: 5000, g: .25 }); cue(.75, 'hit', { g: .7 }); cue(1.7, 'pop', { f: 700 });
  order.forEach((i, k) => { const t0 = START + k * ITEM; cue(t0, 'whoosh', { d: .45, f0: 500, f1: 5000, g: .4 }); cue(t0 + .15, k === N - 1 ? 'hit' : 'pop', { f: 500 + k * 50, g: k === N - 1 ? .8 : .4 });
    for (let j = 0; j < 8; j++) cue(t0 + .3 + j * .1, 'tick', { f: 1800 + j * 150, g: .12 }); });
  cue(TFIN, 'whoosh', { d: .6, f0: 400, f1: 4000 }); cue(TFIN + .5, 'pop', { f: 620 }); cue(TFIN + 1.6, 'hit', { g: .55 }); cue(TFIN + 1.7, 'ding', { f: 1318 });
  cue(TCTA, 'hit', { g: .6 }); [.1, .45, .9].forEach((d, k) => cue(TCTA + d, 'pop', { f: 600 + k * 150 }));
  CFG.cta.forEach((_, i) => cue(TCTA + 1.0 + i * .32, 'pop', { f: 900 + i * 60, d: .1, g: .25 }));

  function shape(i, cx, cy, alpha, k, colors = ['#ffd86b', '#f0a020'], glow = 40) {
    if (alpha <= 0) return;
    const P = shapeP(i, cx, cy, k), path = d3.geoPath(P, ctx);
    ctx.save(); ctx.globalAlpha = alpha; ctx.beginPath(); path(feats[i]);
    const g = ctx.createLinearGradient(cx - 400, cy - 300, cx + 400, cy + 300); g.addColorStop(0, colors[0]); g.addColorStop(1, colors[1]);
    ctx.shadowColor = colors[0]; ctx.shadowBlur = glow; ctx.fillStyle = g; ctx.fill(); ctx.shadowBlur = 0; ctx.lineWidth = 3; ctx.strokeStyle = '#fff'; ctx.stroke(); ctx.restore();
  }
  function render(t) {
    frameReset(); background(t);
    // ---- hook ----
    if (t < START + .3) {
      const hide = seg(t, START - .3, START);
      ctx.save(); ctx.globalAlpha = 1 - hide; globe({ cx: W / 2, cy: 1150, r: 400, center: [t * 30 + 20, 20] }); ctx.restore();
      const e = env(t, .1, null, .45);
      txt(CFG.hook1, W / 2, 400 + e.dy - hide * 40, { size: 74, alpha: e.a * (1 - hide), scale: e.s, stroke: 11, maxW: 1000 });
      marker(CFG.hook2, W / 2, 530, t, .6, { size: 96, hide });
      const e2 = env(t, 1.6, START, .4, .3);
      chip(CFG.hook3, W / 2, 1660 + e2.dy, { size: 38, alpha: e2.a, scale: e2.s, accent: ['#ffd23f', '#ff8a00'] });
    }
    // ---- countdown ----
    order.forEach((i, k) => {
      const t0 = START + k * ITEM, t1 = t0 + ITEM, it = L[i];
      if (t < t0 - .05 || t > t1 + .05) return;
      const pin = seg(t, t0, t0 + .5), pout = k === N - 1 ? seg(t, TFIN, TFIN + .4) : seg(t, t1 - .3, t1);
      const a = E.out(pin) * (1 - pout);
      // giant rank number in the background
      const rank = i + 1;
      txt(iso('#' + rank), W / 2, 1020, { size: 520, color: 'rgba(255,255,255,.07)', alpha: a, scale: lerp(1.3, 1, E.out(pin)), shadow: false });
      const sc = lerp(.6, 1, E.outBack(pin)) * lerp(1, .85, pout);
      const cx = W / 2 + (1 - E.outQuint(pin)) * 400 - E.in(pout) * 500, cy = 1030;
      shape(i, cx, cy, a, sc, rank === 1 ? ['#ff9eb1', '#ff2d55'] : ['#ffd86b', '#f0a020']);
      // rank chip + name
      chip(iso(`#${rank}`), W / 2, 360, { size: 54, alpha: a, scale: sc, bg: rank <= 3 ? 'rgba(120,60,0,.75)' : 'rgba(0,0,0,.6)', accent: rank === 1 ? ['#ffd23f', '#ff2d55'] : ['#ffd23f', '#ff8a00'] });
      txt(`${it.flag} ${it.name}`, W / 2, 480, { size: 96, alpha: a, scale: sc, stroke: 12 });
      const area = it.area * E.out(seg(t, t0 + .2, t0 + 1.1));
      chip(`${fmt(area)} كم²`, W / 2, 1560, { size: 50, alpha: a, scale: sc, bg: 'rgba(0,0,0,.65)', color: '#ffd23f' });
      if (it.note) txt(it.note, W / 2, 1670, { size: 36, weight: 800, alpha: a * E.out(seg(t, t0 + .6, t0 + 1.0)), stroke: 8 });
      // progress ladder
      for (let j = 0; j < N; j++) { const on = j <= k; ctx.fillStyle = on ? '#ffd23f' : 'rgba(255,255,255,.25)'; ctx.beginPath(); ctx.arc(W / 2 + (j - (N - 1) / 2) * 40, 1780, on ? 9 : 6, 0, TAU); ctx.fill(); }
    });
    // ---- final comparison: rank 1 vs home country at the same scale ----
    if (cmp && t > TFIN - .05 && t < TCTA + .4) {
      const e = env(t, TFIN, TCTA + .3, .5, .35);
      const cx = W / 2, cy = 1020;
      shape(0, cx, cy, e.a * .9, .95, ['#ff9eb1', '#ff2d55'], 20);
      const P = d3.geoAzimuthalEqualArea().rotate([-cmpC[0], -cmpC[1]]).scale(S * .95).translate([cx + 120, cy + 60]), path = d3.geoPath(P, ctx);
      const pc = E.outBack(seg(t, TFIN + 1.5, TFIN + 2.0));
      ctx.save(); ctx.globalAlpha = e.a * clamp(pc * 2); ctx.translate(cx + 120, cy + 60); ctx.scale(pc, pc); ctx.translate(-(cx + 120), -(cy + 60));
      ctx.beginPath(); path(cmp); ctx.shadowColor = '#ffd23f'; ctx.shadowBlur = 30; ctx.fillStyle = '#ffd86b'; ctx.fill(); ctx.lineWidth = 3; ctx.strokeStyle = '#fff'; ctx.stroke(); ctx.restore();
      txt(CFG.compare.q, W / 2, 400 + e.dy, { size: 64, alpha: e.a, scale: e.s, stroke: 11, maxW: 1000 });
      if (t > TFIN + 1.6) marker(CFG.compare.answer, W / 2, 530, t, TFIN + 1.6, { size: 90, hide: seg(t, TCTA - .2, TCTA + .1) });
      const [lx, ly] = [cx + 120, cy + 170];
      txt(`${CFG.compare.flag} ${CFG.compare.name}`, lx, ly, { size: 40, alpha: e.a * clamp(pc * 2), stroke: 8 });
      const e2 = env(t, TFIN + 2.4, TCTA + .3, .4, .3);
      chip(CFG.compare.stat, W / 2, 1600 + e2.dy, { size: 36, alpha: e2.a, scale: e2.s, accent: ['#ffd23f', '#ff2d55'] });
    }
    // ---- CTA ----
    if (t > TCTA - .05) {
      const hide = seg(t, D - .35, D);
      const e1 = env(t, TCTA + .1, null, .45);
      txt(CFG.cta1, W / 2, 470 + e1.dy - hide * 40, { size: 60, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 11, maxW: 1000 });
      marker('اكتبه في الكومنتات 👇', W / 2, 600, t, TCTA + .45, { size: 90, hide, rot: .02 });
      bubbles(t, TCTA + 1.0, CFG.cta, hide);
    }
    flash((1 - E.out(seg(t, 0, .35))) * .8);
    badge(t); post(t);
  }
  window.SCENE = { duration: D, cues, render, drops: [] };
})();
