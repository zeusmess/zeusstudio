# الحلقة 13: النور بيلف الأرض كام مرة في الثانية؟

- **slug:** `light-1` · **Blender script:** `blender/light.py` · **episode:** 13 · **duration (story):** 41 s
- **Template to copy:** `blender/water.py Earth + a moving emissive streak`

> ✅ **الكود جاهز:** `blender/light.py` (المشهد) · `episodes/light-1.json` (الكتابة على الشاشة) · `voice/scripts/light-1.json` (جمل الصوت).
> اتجرّب على لقطات صغيرة. فاضل بس: الصوت (`python3 voice/tts_elevenlabs.py light-1`) والرندر (`bash tools/make_episode.sh light-1 light`).

## Facts (only these numbers go on screen)
- Speed of light 299,792 km/s. Equator 40,075 km → ~7.5 laps per second.
- Earth→Moon ~1.3 s · Sun→Earth ~8 min 20 s (NASA).

## 3D scene (Blender)
Earth; a bright cyan streak (emissive tube with a trail made from a curve + taper) laps the equator. A counter ticks the laps.
Then the streak shoots to a small Moon (to the side) and a timer shows 1.3 s.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines
In `voice/scripts/light-1.json` (story times in seconds).

## On-screen events (`episodes/light-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['المريخ 🔴', 'أقرب نجم ⭐', 'مصر لأمريكا', 'آخر الكون 🌌', 'الشمس ☀️']

## Done when
`out/light-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
