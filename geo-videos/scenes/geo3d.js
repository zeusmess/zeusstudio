/* Series: الأرض 3D (generic). A Blender-rendered background (window.__BG3D) with a data-driven 2D layer on top.
   The episode JSON lists `events`; positions can follow 3D points through CFG.proj (exported by blender/lib.py).

   Event kinds (all take t0, t1 in seconds):
     title  {text, sub?, subColors?, y?, size?}            headline + optional coloured marker underneath
     chip   {text, at? | x,y, dx?, dy?, accent?, size?, dot?, leader?, count?:[from,to], dec?, cdur?}
            text may contain {n}: replaced by the count-up value
     span   {a, b, color?, grow?:[s,e], ticks?, off?:[dx,dy], offB?:[dx,dy]}   measuring line between two 3D points
     panel  {head, big, sub?, y?, h?, accent?, count?:[from,to], dec?, cdur?}   glass card, `big` may contain {n}
     dot    {at, color?, r?}
     ring   {at, color?, r?}                                pulsing ring on a 3D point
     vignette {color?, a?}
     note   {text}                                           small footnote at the bottom
     icon   {name, x, y, size?, rot?}                        picture sticker from CFG.icons (episode `icons`: {name: svg/png path})
     cta    {}                                               uses CFG.cta1 / cta2 / cta list
   Extra sound cues: CFG.cues [{t, k, ...}]. Flashes: CFG.flashes [{t, a?, color?}]. */
(() => {
  const { W, H, TAU, CFG, ctx, clamp, lerp, seg, E, txt, env, chip, marker, panel, post, flash, badge, bubbles, frameReset } = G;
  const D = CFG.duration, EV = CFG.events;
  const PF = CFG.proj.frames, PFPS = CFG.proj.fps, PLAST = Math.max(...Object.keys(PF).map(Number));
  const P = (k, t) => {
    const f = clamp(t * PFPS + 1, 1, PLAST), a = Math.floor(f), b = Math.min(PLAST, a + 1), u = f - a;
    const A = PF[a][k], Bp = PF[b][k];
    if (!A) throw new Error('unknown anchor ' + k);
    return [lerp(A[0], Bp[0], u), lerp(A[1], Bp[1], u)];
  };
  const ACC = { amber: ['#ffd86b', '#f59e0b'], cyan: ['#4fd1ff', '#b36bff'], red: ['#ff6b8b', '#ff2d55'], green: ['#6bffb0', '#1fbf75'], orange: ['#ffb36b', '#ff4d1a'] };
  const COL = { amber: '#ffd86b', cyan: '#7ff0ff', red: '#ff5d7a', green: '#6bffb0', orange: '#ff9a3c', white: '#ffffff' };
  const fmtN = (v, dec = 0) => dec ? v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) : Math.round(v).toLocaleString('en-US');
  const fade = (t, a, b, dIn = .4, dOut = .35) => E.out(seg(t, a, a + dIn)) * (b == null ? 1 : 1 - seg(t, b - dOut, b));
  const countVal = (e, t) => {
    if (!e.count) return null;
    const c0 = e.t0 + (e.cdelay ?? .15), q = E.out(seg(t, c0, c0 + (e.cdur ?? 1.2)));
    return lerp(e.count[0], e.count[1], q);
  };
  const fill = (s, e, t) => { const v = countVal(e, t); return v == null ? s : s.replace('{n}', fmtN(v, e.dec || 0)); };

  // ---- sound ----
  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'boom', { g: .5 }); cue(.15, 'whoosh', { d: .5, f0: 900, f1: 4200, g: .3 }); cue(.6, 'hit', { g: .6 });
  for (const e of EV) {
    if (e.silent) continue;
    if (e.k === 'title' && e.t0 > .5) { cue(e.t0, 'whoosh', { d: .9, f0: 400, f1: 2600, g: .25 }); if (e.sub) cue(e.t0 + .35, 'pop', { f: 700 }); }
    if (e.k === 'chip') cue(e.t0, 'pop', { f: 640 + (e.t0 * 37 % 300), d: .1, g: .3 });
    if (e.k === 'icon') cue(e.t0, 'pop', { f: 520, d: .12, g: .3 });
    if (e.k === 'panel') { cue(e.t0, 'hit', { g: .5 }); cue(e.t0 + .1, 'ding', { f: 1046.5 }); }
    if (e.k === 'span') cue(e.t0 + .1, 'riser', { d: Math.max(.5, ((e.grow || [0, 1])[1] || 1) * .9), f0: 300, f1: 1400, g: .16 });
    if ((e.k === 'chip' || e.k === 'panel') && e.count) {
      const c0 = e.t0 + (e.cdelay ?? .15), n = Math.round((e.cdur ?? 1.2) / .09);
      for (let k = 0; k < n; k++) cue(c0 + k * .09, 'tick', { f: 2600 - k * 40, g: .2 });
      cue(c0 + (e.cdur ?? 1.2), 'ding', { f: 1175 });
    }
    if (e.k === 'cta') { cue(e.t0, 'hit', { g: .6 }); CFG.cta.forEach((_, i) => cue(e.t0 + 1.0 + i * .32, 'pop', { f: 900 + i * 60, d: .1, g: .25 })); }
  }
  for (const c of CFG.cues || []) cues.push(c);

  // ---- drawing helpers ----
  function dot(x, y, a, color = '#fff', r = 10) {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.shadowColor = color; ctx.shadowBlur = 24; ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.restore();
  }
  function line(x0, y0, x1, y1, a, color = 'rgba(255,255,255,.85)', w = 3) {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = color; ctx.lineWidth = w;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.restore();
  }
  function span(p0, p1, prog, a, color, ticks) {
    if (a <= 0 || prog <= 0) return;
    const x1 = lerp(p0[0], p1[0], prog), y1 = lerp(p0[1], p1[1], prog);
    const dx = p1[0] - p0[0], dy = p1[1] - p0[1], L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L;
    ctx.save(); ctx.globalAlpha *= a; ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(0,0,0,.55)'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(x1, y1); ctx.stroke();
    ctx.shadowColor = color; ctx.shadowBlur = 18; ctx.strokeStyle = color; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(x1, y1); ctx.stroke();
    ctx.shadowBlur = 0; ctx.lineWidth = 3;
    for (let k = 0; k <= ticks; k++) {
      const u = k / ticks; if (u > prog + 1e-3) break;
      const x = lerp(p0[0], p1[0], u), y = lerp(p0[1], p1[1], u), w = k % 5 === 0 ? 20 : 11;
      ctx.beginPath(); ctx.moveTo(x - nx * w, y - ny * w); ctx.lineTo(x + nx * w, y + ny * w); ctx.stroke();
    }
    ctx.lineWidth = 5;
    for (const [x, y] of [[p0[0], p0[1]], [x1, y1]]) { ctx.beginPath(); ctx.moveTo(x - nx * 26, y - ny * 26); ctx.lineTo(x + nx * 26, y + ny * 26); ctx.stroke(); }
    ctx.restore();
  }
  const pos = (e, t) => {
    if (e.at) { const p = P(e.at, t); return [p[0] + (e.dx || 0), p[1] + (e.dy || 0), p]; }
    return [e.x ?? W / 2, e.y ?? 960, null];
  };

  function render(t) {
    frameReset();
    if (window.__BG3D) ctx.drawImage(window.__BG3D, 0, 0, W, H); else { ctx.fillStyle = '#07102a'; ctx.fillRect(0, 0, W, H); }
    let g = ctx.createLinearGradient(0, 0, 0, 640); g.addColorStop(0, 'rgba(3,6,20,.8)'); g.addColorStop(1, 'rgba(3,6,20,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, 640);
    g = ctx.createLinearGradient(0, H - 560, 0, H); g.addColorStop(0, 'rgba(3,6,20,0)'); g.addColorStop(1, 'rgba(3,6,20,.85)'); ctx.fillStyle = g; ctx.fillRect(0, H - 560, W, 560);

    // vignettes first (under the text)
    for (const e of EV) if (e.k === 'vignette') {
      const a = fade(t, e.t0, e.t1, .8, .5); if (a <= 0) continue;
      const vg = ctx.createRadialGradient(W / 2, H / 2, 200, W / 2, H / 2, H * .7);
      vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, `rgba(${e.color || '0,0,10'},${(e.a ?? .55) * a})`); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
    }
    for (const e of EV) {
      if (t < e.t0 - .01 || (e.t1 != null && t > e.t1 + .01)) continue;
      const a = fade(t, e.t0, e.t1);
      switch (e.k) {
        case 'span': {
          const off = e.off || [0, 0], offB = e.offB || off;
          const p0 = P(e.a, t), p1 = P(e.b, t), gr = e.grow || [.2, 1.2];
          span([p0[0] + off[0], p0[1] + off[1]], [p1[0] + offB[0], p1[1] + offB[1]], E.inOut(seg(t, e.t0 + gr[0], e.t0 + gr[1])), a, COL[e.color] || e.color || COL.amber, e.ticks ?? 10);
          break;
        }
        case 'dot': { const p = P(e.at, t); dot(p[0], p[1], a, COL[e.color] || e.color || '#fff', e.r || 10); break; }
        case 'ring': {
          const p = P(e.at, t), c = COL[e.color] || e.color || COL.red;
          dot(p[0], p[1], a, c, e.r || 9);
          for (let k = 0; k < 3; k++) {
            const q = ((t - e.t0) * .8 + k / 3) % 1; ctx.save(); ctx.globalAlpha = a * (1 - q); ctx.strokeStyle = c; ctx.lineWidth = 4;
            ctx.beginPath(); ctx.arc(p[0], p[1], 14 + q * (e.R || 70), 0, TAU); ctx.stroke(); ctx.restore();
          }
          break;
        }
        case 'chip': {
          const [x, y, p] = pos(e, t);
          if (p && e.dot !== false) dot(p[0], p[1], a, COL[e.accent] || '#fff', 9);
          if (p && e.leader !== false && (e.dx || e.dy)) line(p[0], p[1], x, y, a * .9);
          chip(fill(e.text, e, t), x, y, { size: e.size || 38, alpha: a, bg: e.bg || 'rgba(6,14,36,.86)', accent: ACC[e.accent || 'amber'], scale: lerp(.7, 1, E.outBack(seg(t, e.t0, e.t0 + .4))) });
          break;
        }
        case 'title': {
          const en = env(t, e.t0, e.t1, .45, .3); if (!en.on) break;
          const y = e.y ?? 360;
          if (e.text) txt(e.text, W / 2, y + en.dy, { size: e.size || 62, alpha: en.a, scale: en.s, stroke: 12, maxW: 1000 });
          if (e.sub) marker(e.sub, W / 2, y + (e.text ? 122 : 0), t, e.t0 + (e.text ? .3 : 0), { size: e.subSize || 88, hide: e.t1 == null ? 0 : seg(t, e.t1 - .3, e.t1), colors: ACC[e.subColors] || e.subColors || ACC.amber, textColor: e.subText || '#111' });
          break;
        }
        case 'panel': {
          const en = env(t, e.t0, e.t1, .45, .3); if (!en.on) break;
          const y = e.y ?? 1540, h = e.h ?? 300, acc = ACC[e.accent || 'cyan'];
          panel(W / 2, y + en.dy, 960, h, { alpha: en.a, scale: en.s, accent: acc });
          const top = y - h / 2;
          if (e.head) txt(e.head, W / 2, top + 62 + en.dy, { size: 42, color: acc[0], alpha: en.a, scale: en.s, shadow: false, maxW: 880 });
          if (e.big) txt(fill(e.big, e, t), W / 2, top + (e.head ? 150 : 110) + en.dy, { size: e.bigSize || 96, alpha: en.a, scale: en.s, shadow: false, glow: 26, glowColor: acc[0], maxW: 880 });
          if (e.sub) txt(e.sub, W / 2, top + h - 52 + en.dy, { size: 36, weight: 800, alpha: en.a, scale: en.s, shadow: false, maxW: 880 });
          break;
        }
        case 'icon': {
          const im = (window.__ICONS || {})[e.name]; if (!im) break;
          const s = (e.size || 170) * E.outBack(seg(t, e.t0, e.t0 + .45)); if (s <= 0) break;
          ctx.save(); ctx.globalAlpha = a; ctx.translate(e.x ?? W / 2, (e.y ?? 960) + Math.sin((t - e.t0) * 2.2) * 6); ctx.rotate((e.rot || 0) + Math.sin((t - e.t0) * 1.7) * .03);
          ctx.shadowColor = 'rgba(0,0,0,.45)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10; ctx.drawImage(im, -s / 2, -s / 2, s, s); ctx.restore(); break;
        }
        case 'note': txt(e.text, W / 2, H - 92, { size: 26, weight: 700, alpha: a * .8, color: '#cfe3ff', shadow: true, maxW: 1000 }); break;
        case 'cta': {
          const hide = seg(t, D - .35, D);
          ctx.fillStyle = `rgba(2,6,20,${.45 * E.out(seg(t, e.t0, e.t0 + .5)) * (1 - hide)})`; ctx.fillRect(0, 0, W, H);
          const e1 = env(t, e.t0 + .1, null, .45);
          txt(CFG.cta1, W / 2, 520 + e1.dy - hide * 40, { size: 64, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 12, maxW: 1000 });
          marker(CFG.cta2, W / 2, 650, t, e.t0 + .45, { size: 86, hide, rot: .02 });
          bubbles(t, e.t0 + 1.0, CFG.cta, hide);
          break;
        }
      }
    }
    flash((1 - E.out(seg(t, 0, .35))) * .8);
    for (const f of CFG.flashes || []) if (t > f.t) flash((1 - E.out(seg(t, f.t, f.t + .35))) * (f.a ?? .3), f.color || '255,255,255');
    badge(t); post(t);
  }
  window.SCENE = { duration: D, cues, render, drops: [] };
})();
