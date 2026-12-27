/* Series: خمّن الدولة — guess the country from its silhouette, 5 rounds getting harder. */
(() => {
  const { W, H, TAU, CFG, ctx, byId, clamp, lerp, seg, E, txt, env, chip, marker, panel, background, post, flash, globe, ripples, pin, badge, bubbles, frameReset, iso, hash } = G;
  const R = CFG.rounds; // [{id, name, flag, level, levelColor}]
  const ROUND = 5.3, START = 3.2, D = START + R.length * ROUND + 3.6;
  const feats = R.map(r => byId(r.id));
  const cents = feats.map(f => d3.geoCentroid(f));
  const HOOK = (CFG.hookIds || [36, 76, 356]).map(byId); // teaser shapes that are not in the quiz
  // fit on the main land masses only, so far-off specks (tiny islands) don't shrink the shape
  const mainland = f => { const g = f.geometry; if (g.type !== 'MultiPolygon') return f;
    const parts = g.coordinates.map(c => ({ c, a: d3.geoArea({ type: 'Polygon', coordinates: c }) })); const max = Math.max(...parts.map(p => p.a));
    return { type: 'Feature', geometry: { type: 'MultiPolygon', coordinates: parts.filter(p => p.a > max * .02).map(p => p.c) } }; };
  const projs = feats.map((f, i) => d3.geoAzimuthalEqualArea().rotate([-cents[i][0], -cents[i][1]]).fitExtent([[190, 560], [890, 1240]], mainland(f)));
  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'boom', { g: .5 }); cue(.2, 'whoosh', { d: .35, f0: 1200, f1: 5000, g: .25 }); cue(.7, 'hit', { g: .7 }); cue(1.6, 'pop', { f: 700 }); cue(2.2, 'pop', { f: 820 });
  R.forEach((r, i) => {
    const t0 = START + i * ROUND;
    cue(t0, 'whoosh', { d: .45, f0: 500, f1: 5000, g: .4 }); cue(t0 + .15, 'pop', { f: 480 + i * 60 });
    for (let k = 0; k < 3; k++) cue(t0 + .6 + k, 'tick', { f: k === 2 ? 2400 : 1800, g: .5, d: .05 });
    cue(t0 + 3.6, 'hit', { g: .55 }); cue(t0 + 3.65, 'ding', { f: [1046.5, 1174.7, 1318.5, 1568, 1760][i % 5] });
  });
  const tc = START + R.length * ROUND;
  cue(tc, 'hit', { g: .6 }); [.1, .45, .9].forEach((d, k) => cue(tc + d, 'pop', { f: 600 + k * 150 }));
  CFG.cta.forEach((_, i) => cue(tc + 1.0 + i * .32, 'pop', { f: 900 + i * 60, d: .1, g: .25 }));

  function silhouette(i, t, t0) {
    const P = projs[i], path = d3.geoPath(P, ctx), f = feats[i];
    const pin_ = E.outBack(seg(t, t0 + .1, t0 + .6)), reveal = E.out(seg(t, t0 + 3.6, t0 + 4.1)), out = E.in(seg(t, t0 + ROUND - .3, t0 + ROUND));
    if (pin_ <= 0 || out >= 1) return;
    const cx = 540, cy = 900;
    ctx.save();
    ctx.translate(cx, cy); ctx.scale(pin_ * (1 - out * .3) * (1 + .015 * Math.sin(t * 3)), pin_ * (1 - out * .3) * (1 + .015 * Math.sin(t * 3)));
    ctx.rotate((1 - pin_) * -.4 + Math.sin(t * 1.3) * .015 + out * .3); ctx.translate(-cx, -cy - out * 0);
    ctx.globalAlpha = 1 - out;
    // spotlight
    const sg = ctx.createRadialGradient(cx, cy, 50, cx, cy, 560); sg.addColorStop(0, 'rgba(120,170,255,.25)'); sg.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = sg; ctx.fillRect(cx - 600, cy - 600, 1200, 1200);
    ctx.beginPath(); path(f);
    ctx.shadowColor = reveal > 0 ? 'rgba(255,200,60,.8)' : 'rgba(120,200,255,.9)'; ctx.shadowBlur = 50;
    const g = ctx.createLinearGradient(cx - 350, cy - 350, cx + 350, cy + 350);
    g.addColorStop(0, `rgb(${lerp(245, 255, reveal) | 0},${lerp(248, 214, reveal) | 0},${lerp(255, 90, reveal) | 0})`);
    g.addColorStop(1, `rgb(${lerp(180, 240, reveal) | 0},${lerp(200, 150, reveal) | 0},${lerp(235, 20, reveal) | 0})`);
    ctx.fillStyle = g; ctx.fill(); ctx.shadowBlur = 0;
    ctx.lineWidth = 4; ctx.strokeStyle = '#fff'; ctx.stroke();
    ctx.restore();
  }
  function countdown(t, t0) {
    const p = seg(t, t0 + .6, t0 + 3.6); if (p <= 0 || p >= 1) return;
    const n = 3 - Math.floor((t - t0 - .6)), local = (t - t0 - .6) % 1, cx = 540, cy = 1420;
    ctx.save(); ctx.lineWidth = 14; ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(255,255,255,.15)'; ctx.beginPath(); ctx.arc(cx, cy, 80, 0, TAU); ctx.stroke();
    ctx.strokeStyle = n === 1 ? '#ff2d55' : '#ffd23f'; ctx.shadowColor = ctx.strokeStyle; ctx.shadowBlur = 20;
    ctx.beginPath(); ctx.arc(cx, cy, 80, -Math.PI / 2, -Math.PI / 2 + TAU * (1 - p)); ctx.stroke(); ctx.restore();
    txt(String(n), cx, cy + 4, { size: 96 * (1 + .25 * (1 - E.out(clamp(local * 3)))), color: n === 1 ? '#ff2d55' : '#fff', shadow: false });
  }
  function render(t) {
    frameReset();
    background(t);
    // ---- hook ----
    const hide0 = seg(t, START - .3, START);
    if (t < START) {
      const st = { cx: W / 2, cy: 1080, r: 360, center: [t * 25 - 20, 15] };
      ctx.save(); ctx.globalAlpha = 1 - hide0; globe(st); ctx.restore();
      // floating mystery silhouettes
      for (let k = 0; k < 3; k++) {
        const f = HOOK[k], c = d3.geoCentroid(f), P = d3.geoAzimuthalEqualArea().rotate([-c[0], -c[1]]).fitSize([200, 200], f);
        const x = [180, 860, 520][k], y = [1500, 1480, 1650][k] + Math.sin(t * 2 + k) * 14, e = env(t, 1.6 + k * .15, START, .4, .3);
        ctx.save(); ctx.globalAlpha = e.a; ctx.translate(x - 100, y - 100); ctx.beginPath(); d3.geoPath(P, ctx)(f); ctx.fillStyle = '#fff'; ctx.shadowColor = '#4fd1ff'; ctx.shadowBlur = 30; ctx.fill(); ctx.restore();
        txt('؟', x, y, { size: 80, color: '#111', alpha: e.a, shadow: false });
      }
      const e = env(t, .1, START, .45, .3);
      txt('خمّن الدولة من شكلها 🧩', W / 2, 400 + e.dy, { size: 72, alpha: e.a, scale: e.s, stroke: 11 });
      marker('5 مستويات… والأخير مستحيل 💀', W / 2, 530, t, .55, { size: 70, hide: hide0 });
      const e2 = env(t, 1.2, START, .4, .3);
      chip('لو جبت 5 من 5 تبقى عبقري جغرافيا 🧠', W / 2, 660 + e2.dy, { size: 38, alpha: e2.a, scale: e2.s, accent: ['#4fd1ff', '#b36bff'] });
    }
    // ---- rounds ----
    R.forEach((r, i) => {
      const t0 = START + i * ROUND, t1 = t0 + ROUND;
      if (t < t0 || t > t1) return;
      silhouette(i, t, t0);
      countdown(t, t0);
      const e = env(t, t0 + .05, t1, .4, .3);
      chip(`${r.level}  •  ${iso(`${i + 1}/${R.length}`)}`, W / 2, 380 + e.dy, { size: 44, alpha: e.a, scale: e.s, bg: 'rgba(0,0,0,.6)', accent: [r.levelColor, r.levelColor] });
      const eq = env(t, t0 + .2, t0 + 3.7, .4, .25);
      txt('دي أنهي دولة؟ 🤔', W / 2, 500 + eq.dy, { size: 66, alpha: eq.a, scale: eq.s, stroke: 10 });
      // reveal
      if (t > t0 + 3.6) {
        marker(`${r.flag} ${r.name}`, W / 2, 500, t, t0 + 3.6, { size: 96, hide: seg(t, t1 - .3, t1) });
        const eg = env(t, t0 + 3.8, t1, .4, .3);
        if (eg.on) { // where is it
          const st = { cx: W / 2, cy: 1470 + eg.dy, r: 190 * eg.s, center: cents[i] };
          ctx.save(); ctx.globalAlpha = eg.a;
          const P = globe(st, { hl: [{ f: feats[i], a: 1, glow: 20 }] });
          const [x, y] = P(cents[i]); ripples(x, y, t, t0 + 4.0, '255,210,63', 2, 60);
          ctx.restore();
        }
      }
      flash((1 - E.out(seg(t, t0 + 3.6, t0 + 3.9))) * (t > t0 + 3.6 ? .5 : 0));
    });
    // ---- CTA ----
    const tc = START + R.length * ROUND;
    if (t > tc - .05) {
      const hide = seg(t, D - .35, D);
      const e1 = env(t, tc + .1, null, .45);
      txt('جبت كام من 5؟ 👀', W / 2, 560 + e1.dy - hide * 40, { size: 78, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 12 });
      marker('اكتب سكورك في الكومنتات 👇', W / 2, 700, t, tc + .45, { size: 72, hide, rot: .02 });
      const e3 = env(t, tc + .9, null, .45);
      txt('ولو عايز مستوى أصعب… قول', W / 2, 840 + e3.dy - hide * 40, { size: 46, alpha: e3.a * (1 - hide), scale: e3.s, stroke: 9 });
      bubbles(t, tc + 1.0, CFG.cta, hide);
    }
    flash((1 - E.out(seg(t, 0, .35))) * .8);
    badge(t);
    post(t);
  }
  window.SCENE = { duration: D, cues, render, drops: [] };
})();
