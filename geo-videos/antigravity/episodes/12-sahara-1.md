# الحلقة 12: الصحراء الكبرى قد إيه؟

- **slug:** `sahara-1` · **Blender script:** `blender/sahara.py` · **episode:** 12 · **duration (story):** 41 s
- **Template to copy:** `blender/water.py Earth + animated material masks (spin.py)`

> ✅ **الكود جاهز:** `blender/sahara.py` (المشهد) · `episodes/sahara-1.json` (الكتابة على الشاشة) · `voice/scripts/sahara-1.json` (جمل الصوت).
> اتجرّب على لقطات صغيرة. فاضل بس: الصوت (`python3 voice/tts_elevenlabs.py sahara-1`) والرندر (`bash tools/make_episode.sh sahara-1 sahara`).

## Facts (only these numbers go on screen)
- Sahara ≈ 9.2 million km² (Britannica) — about the size of China (9.6 million km²) and ~9 times Egypt (1.0 million km²).

## 3D scene (Blender)
Earth over Africa. The Sahara area glows amber (mask: paint a simple equirectangular PNG of the Sahara outline into blender/tex/,
or use a soft ellipse in the shader). Then a copy of China's outline (simple extruded shape) slides over it to compare, then 9 small
Egypt-sized squares fill it.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines
In `voice/scripts/sahara-1.json` (story times in seconds).

## On-screen events (`episodes/sahara-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['صحرا أتاكاما', 'الربع الخالي 🇸🇦', 'صحرا جوبي', 'الصحرا الغربية 🇪🇬', 'أنتاركتيكا 🧊']

## Done when
`out/sahara-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
