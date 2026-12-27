/* Series: الأرض 3D. A Blender-rendered background (window.__BG3D, one frame per call) with the 2D story on top.
   Screen positions of key 3D points come from CFG.proj (exported by blender/deep.py), interpolated per frame.
   Beats (seconds) and all text live in the episode JSON: hook, ev, deep, drop, above, pressure, wait, mk, cta. */
(() => {
  const { W, H, TAU, CFG, ctx, clamp, lerp, seg, E, txt, env, chip, marker, panel, post, flash, badge, bubbles, frameReset, measure, fmt } = G;
  const B = CFG.beats, D = CFG.duration;
  const PF = CFG.proj.frames, PFPS = CFG.proj.fps, PLAST = Math.max(...Object.keys(PF).map(Number));
  const P = (k, t) => {
    const f = clamp(t * PFPS + 1, 1, PLAST), a = Math.floor(f), b = Math.min(PLAST, a + 1), u = f - a;
    const A = PF[a][k], Bp = PF[b][k];
    return [lerp(A[0], Bp[0], u), lerp(A[1], Bp[1], u)];
  };

  const cues = [];
  const cue = (t, k, o = {}) => cues.push({ t, k, ...o });
  cue(0, 'boom', { g: .5 }); cue(.15, 'whoosh', { d: .5, f0: 900, f1: 4200, g: .3 }); cue(.6, 'hit', { g: .6 }); cue(1.5, 'pop', { f: 700 });
  cue(B.ev, 'whoosh', { d: 1.2, f0: 300, f1: 2400, g: .3 }); cue(B.ev + 1.2, 'ding', { f: 988 }); cue(B.ev + 1.6, 'riser', { d: 1.6, f0: 300, f1: 1400, g: .2 });
  cue(B.deep, 'whoosh', { d: 2.4, f0: 2400, f1: 250, g: .35 });
  for (let k = 0; k < 14; k++) cue(B.deep + 3.8 + k * .21, 'tick', { f: 2600 - k * 90, g: .25 });
  cue(B.deep + 6.8, 'hit', { g: .6 }); cue(B.deep + 6.9, 'ding', { f: 784 });
  cue(B.drop, 'pop', { f: 520 }); cue(B.drop + .4, 'riser', { d: 1.4, f0: 200, f1: 900, g: .25 });
  cue(B.splash, 'splash', { g: .9 }); cue(B.splash, 'boom', { g: .45, d: 2.2 });
  cue(B.land, 'hit', { g: .75 }); cue(B.land + .05, 'boom', { g: .35, d: 1.6, f0: 80, f1: 30 });
  cue(B.above, 'pop', { f: 640 }); cue(B.above + .6, 'ding', { f: 1175 });
  cue(B.pressure, 'whoosh', { d: 1.4, f0: 200, f1: 800, g: .25 }); cue(B.pressure + .5, 'hit', { g: .5 });
  cue(B.wait, 'pop', { f: 500 }); cue(B.mk, 'whoosh', { d: 1.6, f0: 300, f1: 3000, g: .35 });
  cue(B.mk + 1.4, 'ding', { f: 1046.5 }); cue(B.mk + 2.4, 'pop', { f: 760 }); cue(B.mk + 3.4, 'hit', { g: .55 }); cue(B.mk + 3.5, 'ding', { f: 1318.5 });
  cue(B.cta, 'hit', { g: .6 }); CFG.cta.forEach((_, i) => cue(B.cta + 1.0 + i * .32, 'pop', { f: 900 + i * 60, d: .1, g: .25 }));

  const AMBER = ['#ffd86b', '#f59e0b'], CYAN = ['#4fd1ff', '#b36bff'];
  const fade = (t, a, b, dIn = .4, dOut = .35) => E.out(seg(t, a, a + dIn)) * (1 - seg(t, b - dOut, b));

  // vertical measuring ruler between two screen points (grows from y0 to y1 with p)
  function ruler(x, y0, y1, p, a, color = '#ffd86b', ticks = 10) {
    if (a <= 0 || p <= 0) return;
    const ye = lerp(y0, y1, p);
    ctx.save(); ctx.globalAlpha *= a; ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(0,0,0,.55)'; ctx.lineWidth = 10; ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, ye); ctx.stroke();
    ctx.shadowColor = color; ctx.shadowBlur = 18; ctx.strokeStyle = color; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, ye); ctx.stroke();
    ctx.shadowBlur = 0; ctx.lineWidth = 3;
    for (let k = 0; k <= ticks; k++) { const y = lerp(y0, y1, k / ticks); if ((y - y0) * Math.sign(y1 - y0) > (ye - y0) * Math.sign(y1 - y0) + .5) break; const w = k % 5 === 0 ? 22 : 12; ctx.beginPath(); ctx.moveTo(x - w, y); ctx.lineTo(x + w, y); ctx.stroke(); }
    for (const y of [y0, ye]) { ctx.beginPath(); ctx.moveTo(x - 26, y); ctx.lineTo(x + 26, y); ctx.lineWidth = 5; ctx.stroke(); }
    ctx.restore();
  }
  function dot(x, y, a, color = '#fff', r = 10) {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.shadowColor = color; ctx.shadowBlur = 24; ctx.fillStyle = color;
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); ctx.restore();
  }
  function leader(x0, y0, x1, y1, a) {
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke(); ctx.restore();
  }
  function splash(x, y, t, t0) {
    const u = t - t0; if (u < 0 || u > 1.6) return;
    ctx.save();
    for (let k = 0; k < 3; k++) {
      const q = seg(u, k * .12, .9 + k * .12); if (q <= 0 || q >= 1) continue;
      ctx.globalAlpha = (1 - q) * .9; ctx.strokeStyle = '#bff4ff'; ctx.lineWidth = 6 * (1 - q) + 1;
      ctx.beginPath(); ctx.ellipse(x, y, 60 + q * 420, 12 + q * 70, 0, 0, TAU); ctx.stroke();
    }
    for (let k = 0; k < 26; k++) {
      const ang = -Math.PI / 2 + (G.hash(k, 4) - .5) * 2.2, sp = 500 + G.hash(k, 7) * 900, q = u;
      const px = x + Math.cos(ang) * sp * q, py = y + Math.sin(ang) * sp * q + 1100 * q * q;
      ctx.globalAlpha = clamp(1 - q / 1.2) * .95; ctx.fillStyle = k % 3 ? '#e8fbff' : '#7fdcff';
      ctx.beginPath(); ctx.arc(px, py, 5 + G.hash(k, 9) * 9, 0, TAU); ctx.fill();
    }
    ctx.restore();
  }

  function render(t) {
    frameReset();
    if (window.__BG3D) ctx.drawImage(window.__BG3D, 0, 0, W, H); else { ctx.fillStyle = '#07102a'; ctx.fillRect(0, 0, W, H); }
    // top & bottom scrims so text reads over the 3D
    let g = ctx.createLinearGradient(0, 0, 0, 640); g.addColorStop(0, 'rgba(3,6,20,.82)'); g.addColorStop(1, 'rgba(3,6,20,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, W, 640);
    g = ctx.createLinearGradient(0, H - 560, 0, H); g.addColorStop(0, 'rgba(3,6,20,0)'); g.addColorStop(1, 'rgba(3,6,20,.85)'); ctx.fillStyle = g; ctx.fillRect(0, H - 560, W, 560);

    // ---- hook ----
    if (t < B.ev + .3) {
      const hide = seg(t, B.ev - .3, B.ev);
      const e = env(t, .1, null, .45);
      txt(CFG.hook1, W / 2, 390 + e.dy - hide * 40, { size: 70, alpha: e.a * (1 - hide), scale: e.s, stroke: 12 });
      marker(CFG.hook2, W / 2, 520, t, .5, { size: 92, hide });
      const e2 = env(t, 1.3, null, .4);
      chip(CFG.hook3, W / 2, 1620 + e2.dy, { size: 44, alpha: e2.a * (1 - hide), scale: e2.s, accent: CYAN });
    }

    // ---- Everest height ----
    {
      const a = fade(t, B.ev + .6, B.deep + .2);
      if (a > 0) {
        const pk = P('evPeak', t), bs = P('evBase', t), x = Math.max(pk[0], bs[0]) + 250;
        const p = E.inOut(seg(t, B.ev + .9, B.ev + 2.2));
        ruler(Math.min(x, W - 70), bs[1], pk[1], p, a);
        dot(pk[0], pk[1], a * p, '#fff');
        leader(pk[0], pk[1], Math.min(x, W - 70), pk[1], a * p);
        const n = Math.round(CFG.everest * p);
        chip(`${fmt(n)} م`, Math.min(x, W - 70) - 150, lerp(bs[1], pk[1], .5), { size: 50, alpha: a * seg(t, B.ev + .9, B.ev + 1.2), accent: AMBER });
        const e = env(t, B.ev + .2, B.deep + .2, .45, .3);
        txt(CFG.evTitle, W / 2, 360 + e.dy, { size: 66, alpha: e.a, scale: e.s, stroke: 12 });
        marker(CFG.evName, W / 2, 480, t, B.ev + .5, { size: 86, hide: seg(t, B.deep - .1, B.deep + .2), colors: ['#e9f3ff', '#a9c8ff'] });
      }
    }

    // ---- the deep ----
    {
      const a = fade(t, B.deep + 3.6, B.drop + .3);
      if (a > 0) {
        const s0 = P('deepSurf', t), d0 = P('deep', t);
        const p = E.inOut(seg(t, B.deep + 3.8, B.deep + 6.8)), x = clamp(s0[0] - 300, 90, W - 330);
        ruler(x, s0[1], d0[1], p, a, '#4fd1ff', 11);
        const y = lerp(s0[1], d0[1], p);
        chip(`${fmt(CFG.deepM * p)} م`, x + 150, y, { size: 46, alpha: a, bg: 'rgba(6,20,48,.85)', accent: CYAN });
        const q = seg(t, B.deep + 6.8, B.deep + 7.2);
        dot(d0[0], d0[1], a * q, '#4fd1ff', 12);
        chip(CFG.deepName, W / 2, Math.min(H - 360, d0[1] + 100), { size: 40, alpha: a * q, scale: lerp(.7, 1, E.outBack(q)), accent: CYAN });
      }
      const e = env(t, B.deep + .3, B.drop, .45, .3);
      if (e.on) {
        txt(CFG.deepTitle, W / 2, 360 + e.dy, { size: 64, alpha: e.a, scale: e.s, stroke: 12 });
        marker(CFG.deepSub, W / 2, 478, t, B.deep + .6, { size: 80, hide: seg(t, B.drop - .3, B.drop), colors: ['#4fd1ff', '#2a7fff'], textColor: '#fff' });
      }
    }

    // ---- drop ----
    {
      const e = env(t, B.drop, B.land + .2, .4, .3);
      if (e.on) marker(CFG.dropText, W / 2, 430, t, B.drop, { size: 104, hide: seg(t, B.land - .1, B.land + .2), rot: -.03 });
      const s0 = P('deepSurf', t);
      splash(s0[0], s0[1], t, B.splash);
    }

    // ---- water above the summit ----
    {
      const a = fade(t, B.above, B.pressure + .2);
      if (a > 0) {
        const pk = P('evPeak', t), s0 = P('deepSurf', t), x = pk[0] + 230;
        const p = E.inOut(seg(t, B.above + .3, B.above + 1.4));
        ruler(x, pk[1], s0[1], p, a, '#7ff0ff', 4);
        dot(pk[0], pk[1], a, '#fff'); leader(pk[0], pk[1], x, pk[1], a);
        chip(`${fmt(CFG.aboveM * p)} م مية`, x - 10, Math.max(pk[1], s0[1]) + 85, { size: 42, alpha: a * seg(t, B.above + .3, B.above + .6), bg: 'rgba(6,20,48,.85)', accent: CYAN });
        const e = env(t, B.above + .1, B.pressure + .2, .45, .3);
        txt(CFG.aboveTitle, W / 2, 360 + e.dy, { size: 62, alpha: e.a, scale: e.s, stroke: 12 });
        marker(CFG.aboveSub, W / 2, 480, t, B.above + .5, { size: 84, hide: seg(t, B.pressure - .1, B.pressure + .2) });
      }
    }

    // ---- pressure ----
    {
      const e = env(t, B.pressure + .2, B.wait, .45, .3);
      if (e.on) {
        const h = 330, cy = 1500;
        panel(W / 2, cy + e.dy, 960, h, { alpha: e.a, scale: e.s, accent: CYAN });
        txt(CFG.pressureHead, W / 2, cy - 92 + e.dy, { size: 44, color: '#7ff0ff', alpha: e.a, scale: e.s, shadow: false, maxW: 880 });
        const q = E.out(seg(t, B.pressure + .6, B.pressure + 2.2));
        txt(`× ${fmt(1000 * q)}+`, W / 2, cy + 6 + e.dy, { size: 112, alpha: e.a, scale: e.s, shadow: false, glow: 30, glowColor: 'rgba(79,209,255,.8)' });
        txt(CFG.pressureSub, W / 2, cy + 108 + e.dy, { size: 36, weight: 800, alpha: e.a, scale: e.s, shadow: false, maxW: 880 });
      }
      // a slow "squeeze" vignette while the pressure fact is on
      const sq = fade(t, B.pressure + .3, B.wait, .8, .4);
      if (sq > 0) { const vg = ctx.createRadialGradient(W / 2, H / 2, 200, W / 2, H / 2, H * .7); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, `rgba(0,0,10,${.55 * sq})`); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H); }
    }

    // ---- wait... ----
    {
      const e = env(t, B.wait, B.mk + .6, .35, .3);
      if (e.on) marker(CFG.waitText, W / 2, 470, t, B.wait, { size: 100, hide: seg(t, B.mk + .3, B.mk + .6), colors: ['#ff6b8b', '#ff2d55'], textColor: '#fff' });
    }

    // ---- Mauna Kea ----
    {
      const a = fade(t, B.mk + 1.2, B.cta + .2);
      if (a > 0) {
        const pk = P('mkPeak', t), sea = P('mkSea', t), bs = P('mkBase', t), x = Math.min(W - 80, P('mkBaseR', t)[0] + 40);
        const p1 = E.inOut(seg(t, B.mk + 1.4, B.mk + 2.3)), p2 = E.inOut(seg(t, B.mk + 2.4, B.mk + 3.4));
        ruler(x, sea[1], pk[1], p1, a, '#ffd86b', 4);
        ruler(x, sea[1], bs[1], p2, a, '#4fd1ff', 6);
        leader(pk[0], pk[1], x, pk[1], a * p1); dot(pk[0], pk[1], a * p1, '#fff');
        chip(`${fmt(CFG.mkUp * p1)} م فوق المية`, x - 250, lerp(sea[1], pk[1], .55), { size: 36, alpha: a * seg(t, B.mk + 1.4, B.mk + 1.7), accent: AMBER });
        chip(`~${fmt(CFG.mkDown * p2)} م تحت المية`, x - 250, lerp(sea[1], bs[1], .5), { size: 36, alpha: a * seg(t, B.mk + 2.4, B.mk + 2.7), bg: 'rgba(6,20,48,.85)', accent: CYAN });
        const e3 = env(t, B.mk + 3.4, B.cta + .2, .45, .3);
        if (e3.on) {
          panel(W / 2, 1540 + e3.dy, 960, 200, { alpha: e3.a, scale: e3.s, accent: AMBER });
          txt(`= ${fmt(CFG.mkTotal)} م من القاعدة للقمة`, W / 2, 1500 + e3.dy, { size: 50, color: '#ffd23f', alpha: e3.a, scale: e3.s, shadow: false, maxW: 900 });
          txt(CFG.mkVs, W / 2, 1582 + e3.dy, { size: 38, weight: 800, alpha: e3.a, scale: e3.s, shadow: false, maxW: 900 });
        }
      }
      const e = env(t, B.mk + .4, B.cta + .2, .45, .3);
      if (e.on) {
        txt(CFG.mkTitle, W / 2, 360 + e.dy, { size: 64, alpha: e.a, scale: e.s, stroke: 12 });
        marker(CFG.mkName, W / 2, 480, t, B.mk + .7, { size: 90, hide: seg(t, B.cta - .1, B.cta + .2), colors: ['#ff9a3c', '#ff4d1a'], textColor: '#fff' });
      }
    }

    // footnote on scale while the cross-section is on screen
    { const a = fade(t, B.deep + .4, B.cta, .6, .4) * .75; if (a > 0) txt(CFG.scaleNote, W / 2, H - 92, { size: 26, weight: 700, alpha: a, color: '#cfe3ff', shadow: true }); }

    // ---- CTA ----
    if (t > B.cta - .05) {
      const hide = seg(t, D - .35, D);
      ctx.fillStyle = `rgba(2,6,20,${.45 * E.out(seg(t, B.cta, B.cta + .5)) * (1 - hide)})`; ctx.fillRect(0, 0, W, H);
      const e1 = env(t, B.cta + .1, null, .45);
      txt(CFG.cta1, W / 2, 520 + e1.dy - hide * 40, { size: 64, alpha: e1.a * (1 - hide), scale: e1.s, stroke: 12 });
      marker(CFG.cta2, W / 2, 650, t, B.cta + .45, { size: 86, hide, rot: .02 });
      bubbles(t, B.cta + 1.0, CFG.cta, hide);
    }

    flash((1 - E.out(seg(t, 0, .35))) * .8);
    flash((1 - E.out(seg(t, B.splash, B.splash + .35))) * .35 * (t > B.splash), '200,245,255');
    flash((1 - E.out(seg(t, B.land, B.land + .3))) * .2 * (t > B.land));
    badge(t); post(t);
  }
  window.SCENE = { duration: D, cues, render, drops: [] };
})();
