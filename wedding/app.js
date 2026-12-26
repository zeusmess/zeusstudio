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
    }, calm ? 50 : 2300)
  }, { once: true })

  // --- fireworks: every one opens on a romantic word
  const show = (() => {
    const WORDS = ['بحبك', 'حب عمري', 'روحي', 'للأبد', 'قلبي', 'نصي التاني', 'دنيتي', 'يا فرحتي', 'سندي', 'نور عيني', 'أول وآخر حب', 'معاك العمر أحلى']
    const COLORS = [['#ffe3a8', '#f0b95e'], ['#ffc4cf', '#f0718c'], ['#fff3e6', '#ecca93'], ['#ffb49a', '#e8574f'], ['#f3c9ff', '#c77be0']]
    const FONT = 'Ruqaa, Amiri, serif'
    const sky = $('sky'), c = sky.getContext('2d'), hero = $('hero')
    const calm = matchMedia('(prefers-reduced-motion: reduce)')
    let w = 0, h = 0, on = false, visible = true, frame = 0, last = 0, next = 0, n = 0, shells = []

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
      if (next <= 0) { launch(); next = 2.3 }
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
      next = 2.3
      if (calm.matches) still()
    })
    return { start() { on = true; size(); sync() } }
  })()

  // --- countdown
  let timer
  const tick = () => {
    const now = Date.now(), left = Math.max(0, Math.floor((START - now) / 1000))
    if (!left) {
      $('count-title').textContent = now < END ? 'الفرح بدأ، مستنيينكم' : 'شكرًا لكل اللي فرحوا معانا'
      $('clock').hidden = true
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
  const toggle = () => { $('guests').hidden = $('r-no').checked }
  $('r-yes').addEventListener('change', toggle)
  $('r-no').addEventListener('change', toggle)

  const showAnswer = (a) => {
    const yes = a.coming === 'yes'
    $('rsvp-big').textContent = yes ? 'مستنيينكم' : 'هتوحشونا'
    $('rsvp-small').textContent = PREVIEW ? NOT_SAVED
      : yes ? `سجلنا حضورك يا ${a.name}، وعدد الأفراد ${ar(a.guests)}.` : `وصلنا اعتذارك يا ${a.name}. شكرًا إنك بلّغتنا.`
    $('rsvp-form').hidden = true
    $('rsvp-done').hidden = false
  }
  onSend($('rsvp-form'), $('r-err'), async () => {
    const name = $('r-name').value.trim()
    if (name.length < 2) return need($('r-name'), $('r-err'), 'اكتب اسمك الأول.')
    const coming = $('r-no').checked ? 'no' : 'yes'
    const answer = { name, coming, guests: coming === 'yes' ? guests : 0 }
    const id = store.get('id') ?? newId()
    store.set('id', id) // before sending, so a retry replaces the answer instead of doubling it
    await save('rsvps/' + id, answer)
    if (!PREVIEW) store.set('answer', answer)
    if (!$('w-name').value) $('w-name').value = name
    showAnswer(answer)
    $('rsvp-done').focus()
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
