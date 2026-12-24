# الحلقة 16: المحيط الهادي أكبر من كل اليابسة

- **slug:** `pacific-1` · **Blender script:** `blender/pacific.py` · **episode:** 16 · **duration (story):** 41 s
- **Template to copy:** `blender/water.py Earth + material masks`

> ✅ **الكود جاهز:** `blender/pacific.py` (المشهد) · `episodes/pacific-1.json` (الكتابة على الشاشة) · `voice/scripts/pacific-1.json` (جمل الصوت).
> اتجرّب على لقطات صغيرة. فاضل بس: الصوت (`python3 voice/tts_elevenlabs.py pacific-1`) والرندر (`bash tools/make_episode.sh pacific-1 pacific`).

## Facts (only these numbers go on screen)
- Pacific Ocean ≈ 165.25 million km² (NOAA/Britannica); all land on Earth ≈ 148.9 million km².
- It covers about a third of the Earth's surface.

## 3D scene (Blender)
Earth turns to show the Pacific side (almost all blue). Then all continents 'lift off' as amber shapes (use the earth texture land
mask with a key-framed offset/scale) and gather inside the Pacific outline — they fit with room to spare.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines
In `voice/scripts/pacific-1.json` (story times in seconds).

## On-screen events (`episodes/pacific-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['أفريقيا 🌍', 'آسيا', 'القمر 🌙', 'المريخ 🔴', 'البحر المتوسط']

## Done when
`out/pacific-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
