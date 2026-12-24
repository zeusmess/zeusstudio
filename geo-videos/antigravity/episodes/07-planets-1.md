# الحلقة 7: كل الكواكب تدخل بين الأرض والقمر

- **slug:** `planets-1` · **Blender script:** `blender/planets.py` · **episode:** 7 · **duration (story):** 41 s
- **Template to copy:** `blender/towers.py (objects in a row) + water.py (Earth material)`

## Facts (only these numbers go on screen)
- Average Earth–Moon distance: 384,400 km (NASA).
- Planet diameters (NASA fact sheets, km): Mercury 4,879 · Venus 12,104 · Mars 6,779 · Jupiter 139,820 · Saturn 116,460 · Uranus 50,724 · Neptune 49,244.
- Sum = 380,010 km → about 4,390 km left over (at the AVERAGE distance; at perigee ~363,300 km they would not fit — say "في المتوسط").

## 3D scene (Blender)
Scale 1 unit = 1,000 km. Earth (r 6.371) at x=0, Moon (r 1.737) at x=384.4. Planets as spheres lined up touching, in order
Mercury→Neptune, starting at the Earth's surface. Simple procedural materials (Jupiter/Saturn bands with a wave texture,
Saturn ring = thin disc). Camera: start wide (whole line, lens 50), then a dolly along the line, ends on the small gap near the Moon.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines → `voice/scripts/planets-1.json`
```json
{"story": [
  [0.2, "لو صفّينا كل كواكب المجموعة الشمسية… هتدخل بين الأرض والقمر؟"],
  [4.5, "المسافة بين الأرض والقمر في المتوسط حوالي تلتمية أربعة وتمانين ألف كيلو."],
  [10.0, "نحط عطارد، والزهرة، والمريخ…"],
  [14.0, "والمشتري العملاق، وزحل، وأورانوس، ونبتون."],
  [20.0, "والنتيجة؟ دخلوا كلهم! وفاضل حوالي أربع آلاف كيلو بس."],
  [27.0, "ده معناه إن الفضاء بينا وبين القمر واسع جدًا… أوسع بكتير من ما بنتخيل."],
  [36.0, "تحب نحط إيه المرة الجاية بين الأرض والقمر؟ اكتبها في الكومنتات."]
]}
```

## On-screen events (`episodes/planets-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['الشمس ☀️', 'الأرض 50 مرة', 'برج خليفة 🏙️', 'كل المحيطات', 'الأهرامات 🔺']

## Done when
`out/planets-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
