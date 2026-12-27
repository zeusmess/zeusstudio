/* Series: حقيقة في 30 ثانية — episode: the Nile flows "up" the map. River courses are approximate (drawn from known towns). */
(() => {
  const { W, H, TAU, CFG, ctx, byId, clamp, lerp, seg, E, txt, env, chip, marker, panel, background, post, flash, flatMap, hlShape, ripples, pin, badge, bubbles, frameReset, fmt, iso, hash } = G;
  const D = 34;
  const T = { draw0: 3.2, draw1: 9.2, why: 9.6, basin: 15.2, blue: 21.6, myth: 26.6, cta: 30.4 };
  // White Nile + main Nile, south -> north (lon, lat)
  const MAIN = [[33.20, 0.42], [32.9, 1.5], [32.2, 1.7], [31.5, 2.3], [31.8, 3.2], [32.06, 3.6], [31.6, 4.85], [31.55, 6.2], [30.9, 7.6], [30.4, 9.5], [31.65, 9.53], [32.2, 11.5],
    [32.66, 13.17], [32.53, 15.6], [33.43, 16.7], [33.98, 17.7], [33.32, 19.53], [32.6, 18.9], [31.83, 18.55], [30.9, 18.7], [30.48, 19.17], [30.5, 20.4], [31.35, 21.8],
    [32.2, 22.5], [32.88, 23.2], [32.90, 24.09], [32.87, 24.98], [32.64, 25.69], [32.72, 26.16], [32.25, 26.05], [31.70, 26.55], [31.18, 27.18], [30.75, 28.10], [30.95, 28.70],
    [31.10, 29.07], [31.25, 29.60], [31.24, 30.04], [31.20, 30.20], [30.90, 30.60], [30.62, 31.05], [30.37, 31.46]];
  const DAMIETTA = [[31.20, 30.20], [31.25, 30.70], [31.55, 31.10], [31.84, 31.52]];
  const BLUE = [[37.4, 11.9], [37.9, 11.3], [38.2, 10.4], [37.2, 10.0], [36.2, 10.3], [35.3, 10.6], [34.9, 11.3], [34.38, 11.8], [33.6, 13.55], [33.5, 14.4], [32.53, 15.6]];
  const ellipse = (c, rx, ry) => ({ type: 'Polygon', coordinates: [d3.range(0, 361, 10).map(a => [c[0] + rx * Math.cos(a * Math.PI / 180), c[1] + ry * Math.sin(a * Math.PI / 180)]).reverse()] });
  const VICTORIA = ellipse([33, -1], 1.45, 1.35), TANA = ellipse([37.3, 12.0], .32, .36);
  const BASIN = CFG.basin; // [{id,name,flag}] south -> north
  const basinF = BASIN.map(b => byId(b.id));
  const ETH = byId(231);
  const P = d3.geoAzimuthalEqualArea().rotate([-33, -14]).fitExtent([[40, 560], [1040, 1880]], { type: 'MultiPoint', coordinates: [[23, -4], [44, -4], [23, 32], [44, 32]] }).clipExtent([[-10, -10], [W + 10, H + 10]]);
  // cumulative length (for partial drawing)
  const cum = [0]; for (let i = 1; i < MAIN.length; i++) cum.push(cum[i - 1] + d3.geoDistance(MAIN[i - 1], MAIN[i]));
  const partial = (pts, c, p) => { const L = c[c.length - 1] * p; const out = [pts[0]]; for (let i = 1; i < pts.length; i++) { if (c[i] <= L) out.push(pts[i]); else { const q = (L - c[i - 1]) / (c[i] - c[i - 1]); out.push(d3.geoInterpolate(pts[i - 1], pts[i])(q)); break; } } return out; };
  const cumB = [0]; for (let i = 1; i < BLUE.length; i++) cumB.push(cumB[i - 1] + d3.geoDistance(BLUE[i - 1], BLUE[i]));
  const at = (pts, c, p) => partial(pts, c, p).slice(-1)[0];

  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'boom', { g: .5 }); cue(.2, 'whoosh', { d: .35, f0: 1200, f1: 5000, g: .25 }); cue(.75, 'hit', { g: .7 });
  cue(T.draw0, 'ding', { f: 1046 }); cue(T.draw0 + .1, 'whoosh', { d: 6.0, f0: 200, f1: 2200, g: .35 }); cue(T.draw1, 'ding', { f: 1568 }); cue(T.draw1, 'splash', { g: .4 });
  cue(T.why, 'whoosh', { d: .5, f0: 600, f1: 5000 }); cue(T.why + .2, 'pop', { f: 600 }); cue(T.why + 2.2, 'whoosh', { d: 2.0, f0: 3000, f1: 300, g: .3 });
  BASIN.forEach((_, i) => cue(T.basin + .6 + i * .42, 'pop', { f: 600 + i * 40, g: .3 }));
  cue(T.basin + .6 + BASIN.length * .42 + .1, 'ding', { f: 1318 });
  cue(T.blue, 'whoosh', { d: .5, f0: 600, f1: 5000 }); cue(T.blue + .3, 'whoosh', { d: 2.0, f0: 300, f1: 2000, g: .3 }); cue(T.blue + 2.4, 'hit', { g: .5 });
  cue(T.myth, 'pop', { f: 700 }); cue(T.myth + 1.2, 'pop', { f: 820 });
  cue(T.cta, 'hit', { g: .6 }); [.1, .45, .9].forEach((d, k) => cue(T.cta + d, 'pop', { f: 600 + k * 150 }));
  CFG.cta.forEach((_, i) => cue(T.cta + 1.0 + i * .32, 'pop', { f: 900 + i * 60, d: .1, g: .25 }));

  function river(path, pts, color, glow, w) {
    ctx.save(); ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    ctx.beginPath(); path({ type: 'LineString', coordinates: pts }); ctx.shadowColor = glow; ctx.shadowBlur = 25; ctx.strokeStyle = glow; ctx.lineWidth = w * 2.2; ctx.globalAlpha *= .45; ctx.stroke();
    ctx.globalAlpha /= .45; ctx.shadowBlur = 0; ctx.strokeStyle = color; ctx.lineWidth = w; ctx.stroke(); ctx.restore();
  }
  function flow(path, pts, c, p, t, color) { // particles moving downstream
    for (let i = 0; i < 70; i++) {
      const q = ((t * .045 + i / 70) % 1); if (q > p) continue;
      const [x, y] = P(at(pts, c, q)); ctx.fillStyle = color; ctx.globalAlpha = .9; ctx.beginPath(); ctx.arc(x, y, 3 + hash(i, 2) * 2.5, 0, TAU); ctx.fill();
    }
    ctx.globalAlpha = 1;
  }
  function render(t) {
    frameReset();
    const hl = [];
    basinF.forEach((f, i) => { const tb = T.basin + .6 + i * .42; if (t >= tb && t < T.blue + .5) hl.push({ f, a: E.out(seg(t, tb, tb + .3)) * (1 - seg(t, T.blue, T.blue + .5)) * .9, glow: 15 }); });
    if (t > T.blue) hl.push({ f: ETH, a: E.out(seg(t, T.blue + .2, T.blue + .7)) * (1 - seg(t, T.myth, T.myth + .5)), c: ['#7cc4ff', '#2563eb'], glow: 25 });
    const path = flatMap(P, { hl, landA: 1 });
    // lakes
    for (const l of [VICTORIA, TANA]) { ctx.beginPath(); path(l); ctx.fillStyle = '#1d6fd1'; ctx.fill(); ctx.strokeStyle = '#9fe0ff'; ctx.lineWidth = 2; ctx.stroke(); }
    // nile
    const pm = E.inOutSine(seg(t, T.draw0, T.draw1));
    river(path, MAIN, 'rgba(120,210,255,.35)', 'rgba(0,0,0,0)', 4);
    if (pm > 0) {
      river(path, partial(MAIN, cum, pm), '#8fe3ff', 'rgba(60,180,255,1)', 7);
      if (pm >= 1) river(path, DAMIETTA, '#8fe3ff', 'rgba(60,180,255,1)', 6);
      flow(path, MAIN, cum, pm, t, '#ffffff');
      if (pm < 1) { const [x, y] = P(at(MAIN, cum, pm)); ctx.save(); ctx.shadowColor = '#fff'; ctx.shadowBlur = 30; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.arc(x, y, 11, 0, TAU); ctx.fill(); ctx.restore(); }
    }
    const pb = E.inOutSine(seg(t, T.blue + .3, T.blue + 2.3));
    if (pb > 0) { river(path, partial(BLUE, cumB, pb), '#5ab0ff', 'rgba(40,110,255,1)', 8); flow(path, BLUE, cumB, pb, t * 1.4, '#d8ecff'); }
    // pins
    const [vx, vy] = P([33, -1]), [mx, my] = P([31.0, 31.9]), [tx, ty] = P([37.3, 12]);
    if (t > T.draw0 && t < T.why + .3) { pin(vx, vy, seg(t, T.draw0, T.draw0 + .6), '#00c2ff', 1); const e = env(t, T.draw0 + .3, T.why + .3, .4, .3); chip('🌊 بحيرة فيكتوريا', vx, vy + 70 + e.dy, { size: 36, alpha: e.a, scale: e.s }); }
    if (t > T.draw1 && t < T.why + 5.4) { ripples(mx, my, t, T.draw1, '160,230,255', 3, 120); const e = env(t, T.draw1, T.why + 5.4, .4, .3); chip('البحر المتوسط 🏁', mx + 40, my - 70 + e.dy, { size: 36, alpha: e.a, scale: e.s }); }
    if (t > T.blue) { const e = env(t, T.blue + .2, T.myth, .4, .3); pin(tx, ty, seg(t, T.blue + .1, T.blue + .7), '#2563eb', .9); chip('بحيرة تانا 🇪🇹', tx - 40, ty + 64 + e.dy, { size: 34, alpha: e.a, scale: e.s }); }
    // dim the map behind text at the top
    const tg = ctx.createLinearGradient(0, 0, 0, 760); tg.addColorStop(0, 'rgba(2,8,24,.92)'); tg.addColorStop(.75, 'rgba(2,8,24,.6)'); tg.addColorStop(1, 'rgba(2,8,24,0)'); ctx.fillStyle = tg; ctx.fillRect(0, 0, W, 760);
    // ---- hook ----
    const hide0 = seg(t, T.draw0 - .3, T.draw0);
    { const e = env(t, .1, null, .45); txt('على الخريطة… النهر ده بيمشي لفوق!', W / 2, 390 + e.dy - hide0 * 40, { size: 56, alpha: e.a * (1 - hide0), scale: e.s, stroke: 10, maxW: 1000 }); }
    marker('النيل بيجري لفوق؟! ⬆️', W / 2, 520, t, .6, { size: 104, hide: hide0 });
    // ---- drawing ----
    { const e = env(t, T.draw0, T.why, .45, .3);
      txt('بيبدأ من بحيرة فيكتوريا… وبيطلع شمال 6,650 كم', W / 2, 390 + e.dy, { size: 44, alpha: e.a, scale: e.s, stroke: 9, maxW: 1000 });
      txt(`${fmt(6650 * pm)} كم`, W / 2, 500 + e.dy, { size: 100, color: '#8fe3ff', alpha: e.a, scale: e.s, stroke: 12, glow: 30, glowColor: 'rgba(60,180,255,.8)' }); }
    // ---- why ----
    { const e = env(t, T.why, T.basin, .45, .3);
      if (e.on) {
        panel(W / 2, 470 + e.dy, 980, 420, { alpha: e.a, scale: e.s });
        txt('طب إزاي بيطلع لفوق؟ 🤔', W / 2, 315 + e.dy, { size: 50, color: '#ffd23f', alpha: e.a, scale: e.s, shadow: false });
        txt('"فوق" دي على الخريطة بس! المية بتمشي من العالي للواطي', W / 2, 385 + e.dy, { size: 33, weight: 800, alpha: e.a, scale: e.s, shadow: false, maxW: 920 });
        // elevation profile
        const x0 = W / 2 + 400, x1 = W / 2 - 400, y0 = 450 + e.dy, y1 = 610 + e.dy, pr = seg(t, T.why + .6, T.why + 4.2);
        ctx.save(); ctx.globalAlpha = e.a;
        ctx.beginPath(); ctx.moveTo(x0, y1 + 20); ctx.lineTo(x0, y0); for (let k = 0; k <= 40; k++) { const q = k / 40; ctx.lineTo(lerp(x0, x1, q), lerp(y0, y1, Math.pow(q, .7)) + Math.sin(q * 30) * 3 * (1 - q)); } ctx.lineTo(x1, y1 + 20); ctx.closePath();
        const g = ctx.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, '#8b6b4a'); g.addColorStop(1, '#3a7d5a'); ctx.fillStyle = g; ctx.fill();
        const bx = lerp(x0, x1, pr), by = lerp(y0, y1, Math.pow(pr, .7)) - 14;
        ctx.shadowColor = '#5ff3ff'; ctx.shadowBlur = 20; ctx.fillStyle = '#7fd3ff'; ctx.beginPath(); ctx.arc(bx, by, 14, 0, TAU); ctx.fill();
        ctx.restore();
        txt('فيكتوريا: 1,134 م ⛰️', x0 - 120, y0 - 6, { size: 28, weight: 800, alpha: e.a, shadow: false });
        txt('🌊 المتوسط: 0 م', x1 + 110, y1 - 40, { size: 28, weight: 800, alpha: e.a, shadow: false });
      } }
    // ---- basin ----
    { const e = env(t, T.basin, T.blue, .45, .3);
      if (e.on) {
        const n = BASIN.filter((_, i) => t >= T.basin + .6 + i * .42).length;
        marker(`حوض النيل فيه ${n} ${n > 10 || n < 3 ? 'دولة' : 'دول'}! 🌍`, W / 2, 390, t, T.basin, { size: 80, hide: seg(t, T.blue - .3, T.blue) });
        BASIN.forEach((b, i) => { const tb = T.basin + .6 + i * .42; const ef = env(t, tb, T.blue, .3, .3); const x = W / 2 + (5 - i) * 88; txt(b.flag, x, 530 + e.dy, { size: 66, alpha: ef.a, scale: ef.s, shadow: false }); });
        const cur = BASIN.findIndex((_, i) => t >= T.basin + .6 + i * .42 && t < T.basin + 1.02 + i * .42);
        if (cur >= 0) txt(BASIN[cur].name, W / 2, 625, { size: 46, weight: 900, stroke: 8 });
      } }
    // ---- blue nile ----
    { const e = env(t, T.blue, T.myth, .45, .3);
      txt('النيل الأزرق 💙 من إثيوبيا', W / 2, 380 + e.dy, { size: 64, color: '#7cc4ff', alpha: e.a, scale: e.s, stroke: 11 });
      const e2 = env(t, T.blue + 2.4, T.myth, .45, .3);
      txt('حوالي 85% من مية النيل', W / 2, 500 + e2.dy, { size: 84, color: '#ffd23f', alpha: e2.a, scale: e2.s, stroke: 12, glow: 30, glowColor: 'rgba(255,200,0,.5)' });
      txt('جاية من هضبة الحبشة', W / 2, 600 + e2.dy, { size: 50, alpha: e2.a, scale: e2.s, stroke: 10 }); }
    // ---- myth ----
    { const e = env(t, T.myth, T.cta, .45, .3);
      txt('وعلى فكرة… 😉', W / 2, 380 + e.dy, { size: 58, alpha: e.a, scale: e.s, stroke: 10 });
      marker('مش هو النهر الوحيد اللي بيجري للشمال!', W / 2, 500, t, T.myth + .2, { size: 70, hide: seg(t, T.cta - .3, T.cta) });
      const e2 = env(t, T.myth + 1.2, T.cta, .4, .3);
      chip('زي الراين 🇩🇪 وأوب ولينا 🇷🇺 وماكنزي 🇨🇦', W / 2, 630 + e2.dy, { size: 38, alpha: e2.a, scale: e2.s, accent: ['#4fd1ff', '#b36bff'] }); }
    // ---- CTA ----
    if (t > T.cta - .05) {
      const hide = seg(t, D - .35, D);
      ctx.fillStyle = `rgba(2,6,20,${.55 * E.out(seg(t, T.cta, T.cta + .5)) * (1 - hide)})`; ctx.fillRect(0, 0, W, H);
      const e1 = env(t, T.cta + .1, null, .45);
      txt('عايز حقيقة عن نهر أو مكان تاني؟ 🌍', W / 2, 520 + e1.dy - hide * 40, { size: 56, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 11, maxW: 1000 });
      marker('اكتبه في الكومنتات 👇', W / 2, 650, t, T.cta + .45, { size: 90, hide, rot: .02 });
      bubbles(t, T.cta + 1.0, CFG.cta, hide);
    }
    flash((1 - E.out(seg(t, 0, .35))) * .8);
    badge(t); post(t);
  }
  window.SCENE = { duration: D, cues, render, drops: [] };
})();
