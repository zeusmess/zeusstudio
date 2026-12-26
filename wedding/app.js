{
  // Guests write straight to the database; database.rules.json lets nobody but
  // the couple read. The key of an answer is random and stays on the guest's phone.
  const DB = 'https://starbucks-career-default-rtdb.europe-west1.firebasedatabase.app'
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
    }, calm ? 50 : 2300)
  }, { once: true })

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
      const r = await fetch(`${DB}/wedding/${path}.json?print=silent`, {
        method: 'PUT', signal: stop.signal, body: JSON.stringify({ ...value, at: { '.sv': 'timestamp' } }),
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
}
