{
  // Guests write through server/wedding-api.ts; only the couple's private link can
  // read. The key of an answer is random and stays on the guest's phone.
  const START = Date.parse('2027-01-01T19:00:00+02:00')
  const END = Date.parse('2027-01-01T23:00:00+02:00')
  const MAX_GUESTS = 10
  const PREVIEW = !!window.WEDDING_PREVIEW

  const $ = (id) => document.getElementById(id)
  const ar = (n) => n.toLocaleString('ar-EG', { useGrouping: false })
  const store = {
    get(k) { try { return JSON.parse(localStorage.getItem('wedding-' + k)) } catch { return null } },
    set(k, v) { try { localStorage.setItem('wedding-' + k, JSON.stringify(v)) } catch { /* private mode */ } },
  }
  const newId = () => Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, '0')).join('')

  // --- envelope and music
  const song = $('song'), music = $('music'), main = $('main')
  let wanted = false
  const showMusic = () => music.setAttribute('aria-pressed', String(!song.paused))
  const play = () => { wanted = true; song.play().then(showMusic, showMusic) }
  song.addEventListener('play', showMusic)
  song.addEventListener('pause', showMusic)
  music.addEventListener('click', () => {
    if (song.paused) play()
    else { wanted = false; song.pause() }
  })
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) song.pause()
    else if (wanted) play()
  })
  main.inert = true
  $('open').addEventListener('click', () => {
    play()
    document.body.classList.add('opening')
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
    setTimeout(() => {
      document.body.classList.remove('sealed')
      main.inert = false
      music.hidden = false
      $('env').inert = true
      show.start()
      river.start()
      setTimeout(() => { $('tap').style.opacity = 0 }, 14000)
    }, calm ? 50 : 2300)
  }, { once: true })

  // --- the lanterns: every guest who is coming floats one on the Nile
  const firstName = (full) => { // the same rule as server/wedding-api.ts
    const words = full.replace(/[^\p{L}\p{M}\s./]/gu, ' ').split(/[\s/]+/).filter((w) => w && !w.endsWith('.') && w.length > 1)
    while (words.length > 1 && /^(دكتور|دكتوره|دكتورة|مهندس|مهندسة|استاذ|أستاذ|أستاذة|الحاج|الحاجة|حاج|مدام|مستر|مس|dr|mr|mrs|eng)$/i.test(words[0])) words.shift()
    const first = words[0] ?? ''
    const name = /^(عبد|أبو|ابو|أم|ام)$/.test(first) && words[1] ? `${first} ${words[1]}` : first
    return name.length <= 16 ? name : ''
  }
  const river = (() => {
    const cv = $('river'), c = cv.getContext('2d'), hero = $('hero')
    const calm = matchMedia('(prefers-reduced-motion: reduce)')
    const COUPLE = ['محمد', 'خلود']
    const SCALE = [0.8, 0.96, 1.12]
    let w = 0, h = 0, k = 1, on = false, clock = 0, names = [], mine = '', turn = 0
    let floats = [], lights = [], letters = null, gatherAt = 0
    const sprites = new Map()

    const glow = (() => {
      const s = document.createElement('canvas'); s.width = s.height = 128
      const x = s.getContext('2d'), g = x.createRadialGradient(64, 64, 0, 64, 64, 64)
      g.addColorStop(0, 'rgba(255,214,130,.85)'); g.addColorStop(0.35, 'rgba(255,186,84,.32)'); g.addColorStop(1, 'rgba(255,170,60,0)')
      x.fillStyle = g; x.fillRect(0, 0, 128, 128)
      return s
    })()
    // One paper lantern with a name, drawn once and reused.
    function sprite(name, own) {
      const id = name + own
      if (sprites.has(id)) return sprites.get(id)
      const s = document.createElement('canvas'), x = s.getContext('2d'), font = '700 17px Amiri, serif'
      x.font = font
      const bw = Math.max(46, x.measureText(name).width + 20), sw = bw + 8, sh = 40
      s.width = sw * 3; s.height = sh * 3; x.scale(3, 3)
      const g = x.createLinearGradient(0, 0, 0, 32)
      g.addColorStop(0, own ? '#fff3cf' : '#ffe2a0'); g.addColorStop(0.65, own ? '#ffd977' : '#f9b953'); g.addColorStop(1, '#e98f35')
      x.fillStyle = g
      x.beginPath(); x.moveTo(7, 2); x.lineTo(sw - 7, 2); x.lineTo(sw - 3, 31); x.lineTo(3, 31); x.closePath(); x.fill()
      x.strokeStyle = own ? '#fffaf0' : 'rgba(122,72,20,.55)'; x.lineWidth = own ? 1.6 : 1; x.stroke()
      x.fillStyle = '#5a3512'; x.beginPath(); x.moveTo(0, 31); x.lineTo(sw, 31); x.lineTo(sw - 8, 37); x.lineTo(8, 37); x.closePath(); x.fill()
      x.font = font; x.direction = 'rtl'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillStyle = '#3a1e06'
      x.fillText(name, sw / 2, 17)
      const made = { s, w: sw, h: sh }
      sprites.set(id, made)
      return made
    }
    const horizon = () => $('nile').offsetTop + $('nile').offsetHeight * 0.532
    const laneY = (l) => horizon() + (h - horizon()) * [0.2, 0.39, 0.6][l]
    const pool = () => [...(mine ? [{ name: mine, own: true }] : []), ...COUPLE.map((name) => ({ name, own: false })), ...names.map((name) => ({ name, own: false }))]
    // The lanterns take turns, so that with hundreds of guests every name still passes by.
    function next(lane, x) {
      const all = pool()
      // skip names already on the water while there are others waiting
      for (let i = 0; i < all.length; i++) {
        const p = all[turn++ % all.length]
        if (floats.some((f) => f.name === p.name && f.own === p.own)) continue
        const sp = sprite(p.name, p.own)
        floats.push({ ...p, sp, lane, x: x ?? -sp.w, seed: Math.random() * 7, drop: 0 })
        return true
      }
      return false
    }
    function fill() {
      floats = []; turn = 0
      // A few lanterns gather around the middle; many spread over the whole river.
      const n = Math.min(pool().length, 3 * Math.max(1, Math.round(w / 210))), span = Math.min(0.92, 0.32 + 0.11 * n)
      for (let i = 0; i < n; i++) next([1, 2, 0][i % 3], w * ((1 - span) / 2 + (span * (i + 0.5)) / n) - 28)
    }
    // Far away every guest is a small light, so the river brightens as the answers come in.
    function farLights() {
      lights = Array.from({ length: Math.min(160, names.length) }, (_, i) => ({ x: (i * 0.618034 + 0.07) % 1, y: (i * 0.37) % 1, s: i * 1.7 }))
    }
    function lantern(f, y, scale, alpha = 1) {
      const { sp } = f, W = sp.w * scale, H = sp.h * scale
      c.globalAlpha = alpha * (0.72 + 0.12 * Math.sin(clock * 2.3 + f.seed * 5))
      c.globalCompositeOperation = 'lighter'
      const r = W * (f.own ? 1.15 : 0.9)
      c.drawImage(glow, f.x + W / 2 - r, y - H / 2 - r, r * 2, r * 2)
      c.drawImage(glow, f.x + W * 0.1, y + 1, W * 0.8, H * 0.62) // its light on the water
      c.globalCompositeOperation = 'source-over'
      c.globalAlpha = alpha
      c.save(); c.translate(f.x + W / 2, y); c.rotate(0.035 * Math.sin(clock * 1.1 + f.seed)); c.drawImage(sp.s, -W / 2, -H, W, H); c.restore()
    }
    // The points of the couple's names, where the big title stands.
    function spell() {
      // Word by word, from where the page really sets each one: a canvas spaces them differently.
      const h1 = hero.querySelector('h1'), node = h1.firstChild, top = hero.getBoundingClientRect().top
      const css = getComputedStyle(h1), s = document.createElement('canvas'), x = s.getContext('2d', { willReadFrequently: true })
      const box = h1.getBoundingClientRect(), pad = parseFloat(css.fontSize) * 0.3, from = box.top - pad
      s.width = w; s.height = Math.ceil(box.height + pad * 2)
      x.font = `700 ${css.fontSize} Ruqaa, Amiri, serif`; x.direction = 'rtl'; x.textAlign = 'center'; x.textBaseline = 'alphabetic'
      for (const word of node.data.split(' ')) {
        const at = document.createRange(), i = node.data.indexOf(word)
        at.setStart(node, i); at.setEnd(node, i + word.length)
        const r = at.getBoundingClientRect(), m = x.measureText(word), asc = m.fontBoundingBoxAscent, desc = m.fontBoundingBoxDescent
        x.fillText(word, r.left + r.width / 2, r.top - from + (r.height - asc - desc) / 2 + asc)
      }
      const d = x.getImageData(0, 0, s.width, s.height).data, gap = Math.max(2.3, parseFloat(css.fontSize) / 32), out = []
      for (let py = 0; py < s.height; py += gap) for (let px = 0; px < s.width; px += gap) {
        if (d[(Math.floor(py) * s.width + Math.floor(px)) * 4 + 3] > 120) out.push([px, py + from - top])
      }
      return out.map(([px, py], i) => ({ halo: i % 3 === 0, tx: px, ty: py, x: Math.random() * w, y: laneY(0) + Math.random() * (h - laneY(0)) * 0.7, wait: 1 + Math.random() * 3, s: Math.random() * 7, r: gap }))
    }
    function draw(dt) {
      clock += dt
      c.clearRect(0, 0, w, h)
      c.globalCompositeOperation = 'lighter'
      const hy = horizon()
      for (const l of lights) {
        const r = 5 + l.y * 4
        c.globalAlpha = 0.6 + 0.3 * Math.sin(clock * 1.6 + l.s)
        c.drawImage(glow, ((l.x * w + clock * 1.2) % w) - r, hy + 3 + l.y * (h - hy) * 0.1 - r, r * 2, r * 2)
        c.fillStyle = '#ffe9b8'; c.fillRect(((l.x * w + clock * 1.2) % w) - 0.9, hy + 2 + l.y * (h - hy) * 0.1, 1.8, 2)
      }
      if (letters) {
        const t = clock - gatherAt, lit = t > 8.6
        if (lit) hero.classList.add('lit') // everyone has arrived: the names light up whole
        for (const f of floats) { // the named lanterns lift off the river
          const up = Math.max(0, t - f.seed * 0.35), rise = up * up * 9 + up * 14
          const y = laneY(f.lane) - rise
          if (y > -60) lantern(f, y, SCALE[f.lane], Math.min(1, Math.max(0, (y + 40) / 200)))
        }
        c.globalCompositeOperation = 'lighter'
        for (const p of letters) {
          const q = Math.min(1, Math.max(0, (t - p.wait) / 4.5)), e = q * q * (3 - 2 * q)
          const x = p.x + (p.tx - p.x) * e + Math.sin(clock * 1.4 + p.s) * 26 * (1 - e) * (q > 0 ? 1 : 0.2), y = p.y + (p.ty - p.y) * e
          const r = p.r * (3.4 - 1.2 * e)
          c.globalAlpha = 0.55 + 0.2 * Math.sin(clock * 3 + p.s)
          if (p.halo) c.drawImage(glow, x - r, y - r, r * 2, r * 2)
          c.globalAlpha = lit ? 0.25 + 0.4 * Math.max(0, Math.sin(clock * 2.2 + p.s * 3)) : 0.9; c.fillStyle = '#ffe6ad'
          c.beginPath(); c.arc(x, y, p.r * 0.36, 0, 7); c.fill()
        }
        c.globalAlpha = 1
        return
      }
      for (const lane of [0, 1, 2]) {
        const sc = SCALE[lane], speed = [6, 8, 10.5][lane], y = laneY(lane)
        let first = Infinity
        for (const f of floats) if (f.lane === lane) {
          f.drop = Math.max(0, f.drop - dt)
          if (!f.drop) f.x += speed * dt
          first = Math.min(first, f.x)
          const fall = f.drop > 0 ? (f.drop / 1.8) ** 2 * h * 0.5 : 0
          lantern(f, y + Math.sin(clock * 1.3 + f.seed) * 1.8 - fall, sc * (f.own ? 1.12 : 1))
        }
        if (first > Math.max(60, w * 0.16)) next(lane)
      }
      floats = floats.filter((f) => f.x < w + 10)
      c.globalAlpha = 1
    }
    function size() {
      k = Math.min(2, devicePixelRatio || 1)
      const was = w
      w = hero.clientWidth; h = hero.clientHeight
      cv.width = w * k; cv.height = h * k
      c.setTransform(k, 0, 0, k, 0, 0)
      if (on && was !== w) { if (letters) letters = spell(); else fill() }
      if (on && calm.matches) draw(0)
    }
    async function load() {
      if (PREVIEW) return
      try {
        const r = await fetch('/api/lanterns')
        if (!r.ok) return
        const got = (await r.json()).names, i = mine ? got.indexOf(mine) : -1
        if (i >= 0) got.splice(i, 1) // the guest's own lantern is drawn apart
        const fresh = got.length && !names.length
        names = got
        farLights()
        if (fresh && !letters) fill()
        if (calm.matches) draw(0)
      } catch { /* the couple's two lanterns still float */ }
    }
    function gather() {
      if (letters || !on) return
      document.fonts.ready.then(() => {
        letters = spell()
        gatherAt = calm.matches ? clock - 60 : clock
        hero.classList.add('gather')
        if (calm.matches) draw(0)
      })
    }
    return {
      draw, gather,
      start() {
        on = true
        const a = store.get('answer')
        mine = a?.coming === 'yes' && a.lantern ? firstName(a.name) : ''
        size(); fill(); load()
        new ResizeObserver(size).observe(hero)
        setInterval(() => document.hidden || load(), 30000)
        if (Date.now() >= START || location.hash === '#finale') setTimeout(() => { gather(); show.party() }, 1500)
      },
      setMine(name) { mine = name; if (on && !letters) { fill(); if (calm.matches) draw(0) } },
      // The guest's own lantern comes down from the sky onto the middle of the river.
      launch() {
        if (!mine || letters) return
        floats = floats.filter((f) => !f.own && (f.lane !== 1 || f.x + f.sp.w < w * 0.18 || f.x > w * 0.72))
        const sp = sprite(mine, true)
        floats.push({ name: mine, own: true, sp, lane: 1, x: w / 2 - sp.w * 0.54, seed: 1, drop: calm.matches ? 0 : 3.2 })
        if (calm.matches) draw(0)
      },
    }
  })()

  // --- fireworks: every one opens on a romantic word
  const show = (() => {
    const WORDS = ['بحبك', 'حب عمري', 'روحي', 'للأبد', 'قلبي', 'نصي التاني', 'دنيتي', 'يا فرحتي', 'سندي', 'نور عيني', 'أول وآخر حب', 'معاك العمر أحلى']
    const COLORS = [['#ffe3a8', '#f0b95e'], ['#ffc4cf', '#f0718c'], ['#fff3e6', '#ecca93'], ['#ffb49a', '#e8574f'], ['#f3c9ff', '#c77be0']]
    const FONT = 'Ruqaa, Amiri, serif'
    const sky = $('sky'), c = sky.getContext('2d'), hero = $('hero')
    const calm = matchMedia('(prefers-reduced-motion: reduce)')
    let w = 0, h = 0, on = false, visible = true, frame = 0, last = 0, next = 0, every = 2.3, n = 0, shells = []

    // The open sky: under the date, over the water. Wide screens use the sides of the sail.
    function spot() {
      const top = $('hero-text').offsetTop + $('hero-text').offsetHeight
      const bottom = $('nile').offsetTop + $('nile').offsetHeight * (w < 760 ? 0.26 : 0.4)
      const r = Math.min(w * 0.3, (bottom - top) * 0.52, 170)
      const x = w < 760 ? [0.34, 0.66, 0.5][n % 3] : [0.29, 0.71, 0.36, 0.64][n % 4]
      const low = top + r * 0.8, high = Math.max(low, bottom - r * 0.6)
      return { x: Math.min(w - r, Math.max(r, w * x)), y: low + (high - low) * [0.2, 0.75, 0.45][n % 3], r }
    }
    function launch(at = spot()) {
      const color = COLORS[n % COLORS.length], word = WORDS[n++ % WORDS.length]
      const sparks = Array.from({ length: 84 }, (_, i) => {
        const outer = i < 52
        return { a: (i / (outer ? 52 : 32)) * Math.PI * 2 + Math.random() * 0.08, d: (outer ? 1 : 0.7) * (0.92 + Math.random() * 0.13), c: color[outer ? 1 : 0], s: 1.3 + Math.random() * 1.3 }
      })
      shells.push({ ...at, from: h * 0.8, color, word, sparks, t: 0 })
      if (shells.length > 6) shells.shift()
    }
    const RISE = 0.75, LIFE = 3.6
    function draw(s) {
      c.globalCompositeOperation = 'lighter'
      if (s.t < RISE) {
        const k = 1 - (1 - s.t / RISE) ** 2, y = s.from + (s.y - s.from) * k
        const g = c.createLinearGradient(0, y, 0, y + 60)
        g.addColorStop(0, s.color[0]); g.addColorStop(1, 'transparent')
        c.globalAlpha = 1; c.strokeStyle = g; c.lineWidth = 2.5
        c.beginPath(); c.moveTo(s.x, y); c.lineTo(s.x, y + 60); c.stroke()
        return
      }
      const t = s.t - RISE, open = 1 - Math.exp(-t * 4.2), fade = Math.max(0, 1 - t / 2.1)
      if (t < 0.35) {
        const g = c.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.r)
        g.addColorStop(0, s.color[0]); g.addColorStop(1, 'transparent')
        c.globalAlpha = 0.55 * (1 - t / 0.35); c.fillStyle = g
        c.fillRect(s.x - s.r, s.y - s.r, s.r * 2, s.r * 2)
      }
      if (fade > 0) for (const p of s.sparks) {
        const d = s.r * p.d * open, tail = s.r * p.d * (1 - Math.exp(-Math.max(0, t - 0.13) * 4.2)), fall = 16 * t * t
        const cos = Math.cos(p.a), sin = Math.sin(p.a)
        c.globalAlpha = fade * (t > 1 ? 0.6 + 0.4 * Math.sin(t * 30 + p.a * 9) : 1)
        c.strokeStyle = c.fillStyle = p.c; c.lineWidth = p.s
        c.beginPath(); c.moveTo(s.x + cos * tail, s.y + sin * tail + fall); c.lineTo(s.x + cos * d, s.y + sin * d + fall); c.stroke()
        c.beginPath(); c.arc(s.x + cos * d, s.y + sin * d + fall, p.s, 0, 7); c.fill()
      }
      // the word
      c.globalCompositeOperation = 'source-over'
      const show = Math.min(1, Math.max(0, (t - 0.12) / 0.35)) * Math.min(1, Math.max(0, (LIFE - s.t) / 0.7) ** 1.5)
      if (!show) return
      let size = Math.min(s.r * 0.56, 62)
      c.font = `700 ${size}px ${FONT}`
      const wide = c.measureText(s.word).width
      if (wide > s.r * 1.55) { size *= (s.r * 1.55) / wide; c.font = `700 ${size}px ${FONT}` }
      c.save()
      c.translate(s.x, s.y); c.scale(0.8 + 0.2 * Math.min(1, t * 3), 0.8 + 0.2 * Math.min(1, t * 3))
      c.direction = 'rtl'; c.textAlign = 'center'; c.textBaseline = 'middle'
      c.globalAlpha = show; c.shadowColor = s.color[1]; c.shadowBlur = 20; c.fillStyle = '#fff6e4'
      c.fillText(s.word, 0, 0)
      c.restore()
    }
    function size() {
      const k = Math.min(2, devicePixelRatio || 1)
      w = hero.clientWidth; h = hero.clientHeight
      sky.width = w * k; sky.height = h * k
      c.setTransform(k, 0, 0, k, 0, 0)
      if (on && calm.matches) still()
    }
    // Reduced motion: one open firework, no movement.
    function still() {
      const s = shells.at(-1)
      c.clearRect(0, 0, w, h)
      if (s) { s.t = RISE + 0.85; draw(s) }
      c.globalAlpha = 1
    }
    function step(now) {
      const dt = Math.min(0.05, (now - last) / 1000)
      last = now; next -= dt
      if (next <= 0) { launch(); next = every }
      c.clearRect(0, 0, w, h)
      shells.forEach((s, i) => {
        s.t += dt
        // Two words never sit on each other: the older one leaves when a new one opens beside it.
        const covered = shells.some((o, j) => j > i && o.t > RISE && Math.abs(o.x - s.x) < s.r * 1.7 && Math.abs(o.y - s.y) < s.r)
        if (covered) s.t = Math.max(s.t, LIFE - 0.25)
        draw(s)
      })
      c.globalAlpha = 1
      shells = shells.filter((s) => s.t < LIFE)
      river.draw(dt)
      frame = requestAnimationFrame(step)
    }
    function sync() {
      cancelAnimationFrame(frame)
      if (!on) return
      if (calm.matches) { if (!shells.length) launch(); still(); return }
      if (visible && !document.hidden) { last = performance.now(); frame = requestAnimationFrame(step) }
    }
    new IntersectionObserver(([e]) => { visible = e.isIntersecting; sync() }).observe(hero)
    new ResizeObserver(size).observe(hero)
    document.addEventListener('visibilitychange', sync)
    calm.addEventListener('change', sync)
    sky.addEventListener('click', (e) => {
      const r = Math.min(w * 0.3, 150)
      launch({ x: Math.min(w - r * 0.9, Math.max(r * 0.9, e.offsetX)), y: Math.max(r * 0.7, e.offsetY), r })
      next = every
      if (calm.matches) still()
    })
    return { start() { on = true; size(); sync() }, party() { every = 1 } }
  })()

  // --- countdown
  let timer
  const tick = () => {
    const now = Date.now(), left = Math.max(0, Math.floor((START - now) / 1000))
    if (!left) {
      $('count-title').textContent = now < END ? 'الفرح بدأ، مستنيينكم' : 'شكرًا لكل اللي فرحوا معانا'
      $('clock').hidden = true
      river.gather(); show.party()
      if (now >= END) { $('rsvp').hidden = true; clearInterval(timer) }
      return
    }
    $('d').textContent = ar(Math.floor(left / 86400))
    $('h').textContent = ar(Math.floor(left / 3600) % 24)
    $('m').textContent = ar(Math.floor(left / 60) % 60)
    $('s').textContent = ar(left % 60)
  }
  timer = setInterval(tick, 1000)
  tick()

  // --- saving
  async function save(path, value) {
    if (PREVIEW) return
    const stop = new AbortController(), late = setTimeout(() => stop.abort(), 15000)
    try {
      const r = await fetch(`/api/${path}`, {
        method: 'PUT', signal: stop.signal, body: JSON.stringify(value),
      })
      if (!r.ok) throw new Error('HTTP ' + r.status)
    } finally { clearTimeout(late) }
  }
  function onSend(form, err, send) {
    const button = form.querySelector('[type=submit]')
    form.addEventListener('submit', async (e) => {
      e.preventDefault()
      if (button.disabled) return
      err.textContent = ''
      button.disabled = true
      try { await send() } catch (x) {
        console.error(x)
        err.textContent = 'الرد ما اتبعتش. اتأكد من النت وجرّب تاني.'
      }
      button.disabled = false
    })
  }
  const need = (input, err, text) => { err.textContent = text; input.setAttribute('aria-invalid', 'true'); input.focus() }
  for (const id of ['r-name', 'w-name', 'w-text']) $(id).addEventListener('input', (e) => e.target.removeAttribute('aria-invalid'))
  const NOT_SAVED = 'دي نسخة معاينة، فمفيش حاجة اتحفظت.'

  // --- attendance
  let guests = 1
  const drawGuests = () => {
    $('g-n').textContent = ar(guests)
    $('g-less').disabled = guests <= 1
    $('g-more').disabled = guests >= MAX_GUESTS
  }
  const setGuests = (n) => { guests = Math.min(MAX_GUESTS, Math.max(1, n)); drawGuests() }
  $('g-more').addEventListener('click', () => setGuests(guests + 1))
  $('g-less').addEventListener('click', () => setGuests(guests - 1))
  const toggle = () => { $('guests').hidden = $('float').hidden = $('r-no').checked }
  $('r-yes').addEventListener('change', toggle)
  $('r-no').addEventListener('change', toggle)

  const showAnswer = (a) => {
    const yes = a.coming === 'yes'
    $('rsvp-big').textContent = yes ? 'مستنيينكم' : 'هتوحشونا'
    $('rsvp-small').textContent = PREVIEW ? NOT_SAVED
      : yes ? `سجلنا حضورك يا ${a.name}، وعدد الأفراد ${ar(a.guests)}.` : `وصلنا اعتذارك يا ${a.name}. شكرًا إنك بلّغتنا.`
    $('see').hidden = !(yes && a.lantern && firstName(a.name))
    $('rsvp-form').hidden = true
    $('rsvp-done').hidden = false
  }
  onSend($('rsvp-form'), $('r-err'), async () => {
    const name = $('r-name').value.trim()
    if (name.length < 2) return need($('r-name'), $('r-err'), 'اكتب اسمك الأول.')
    const coming = $('r-no').checked ? 'no' : 'yes'
    const answer = { name, coming, guests: coming === 'yes' ? guests : 0, lantern: coming === 'yes' && $('r-lantern').checked }
    const id = store.get('id') ?? newId()
    store.set('id', id) // before sending, so a retry replaces the answer instead of doubling it
    await save('rsvps/' + id, answer)
    if (!PREVIEW) store.set('answer', answer)
    if (!$('w-name').value) $('w-name').value = name
    river.setMine(answer.lantern ? firstName(name) : '')
    showAnswer(answer)
    $('rsvp-done').focus()
  })
  $('see').addEventListener('click', () => {
    const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
    $('hero').scrollIntoView({ behavior: calm ? 'auto' : 'smooth' })
    setTimeout(river.launch, calm ? 0 : 700)
  })
  $('rsvp-edit').addEventListener('click', () => {
    $('rsvp-done').hidden = true
    $('rsvp-form').hidden = false
    $('r-name').focus()
  })
  const before = store.get('answer')
  if (before) {
    $('r-name').value = $('w-name').value = before.name
    $(before.coming === 'yes' ? 'r-yes' : 'r-no').checked = true
    setGuests(before.guests || 1)
    $('r-lantern').checked = before.coming === 'no' || !!before.lantern
    showAnswer(before)
  }
  toggle()
  drawGuests()

  // --- a word for the couple
  let wishId = newId()
  onSend($('wish-form'), $('w-err'), async () => {
    const text = $('w-text').value.trim(), name = $('w-name').value.trim()
    if (text.length < 2) return need($('w-text'), $('w-err'), 'اكتب كلمتك الأول.')
    if (name.length < 2) return need($('w-name'), $('w-err'), 'اكتب اسمك عشان يعرفوا الكلمة من مين.')
    await save('wishes/' + wishId, { name, text })
    wishId = newId()
    $('w-text').value = ''
    if (PREVIEW) $('wish-small').textContent = NOT_SAVED
    $('wish-form').hidden = true
    $('wish-done').hidden = false
    $('wish-done').focus()
  })
  $('wish-again').addEventListener('click', () => {
    $('wish-done').hidden = true
    $('wish-form').hidden = false
    $('w-text').focus()
  })
  if (PREVIEW) $('ics').hidden = true

  // --- on the couple's own phone (they opened their private link once) the
  // messages also show here, under the invitation
  let couple = null
  try { couple = localStorage.getItem('wedding-couple') } catch { /* private mode */ }
  if (couple && !PREVIEW) {
    const load = async () => {
      const r = await fetch('/api/replies', { headers: { 'x-couple-key': couple } }).catch(() => null)
      if (!r?.ok) return
      const { wishes } = await r.json()
      $('inbox').hidden = false
      $('inbox-list').replaceChildren(...(wishes.length ? wishes.slice(0, 20) : [{ text: 'لسه محدش كتب.', name: '' }]).map((w) => {
        const li = document.createElement('li'), p = document.createElement('p'), b = document.createElement('b')
        p.textContent = w.text; b.textContent = w.name
        li.append(p, b)
        return li
      }))
    }
    load()
    setInterval(() => document.hidden || load(), 20000)
  }
}
