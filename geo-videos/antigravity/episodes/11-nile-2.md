# الحلقة 11: النيل أطول من نص قطر الأرض

- **slug:** `nile-2` · **Blender script:** `blender/nile.py` · **episode:** 11 · **duration (story):** 41 s
- **Template to copy:** `blender/core.py (cut through the Earth)`

> ✅ **الكود جاهز:** `blender/nile.py` (المشهد) · `episodes/nile-2.json` (الكتابة على الشاشة) · `voice/scripts/nile-2.json` (جمل الصوت).
> اتجرّب على لقطات صغيرة. فاضل بس: الصوت (`python3 voice/tts_elevenlabs.py nile-2`) والرندر (`bash tools/make_episode.sh nile-2 nile`).

## Facts (only these numbers go on screen)
- Nile length ≈ 6,650 km (Britannica).
- Earth's mean radius 6,371 km → the Nile is ~280 km longer than the distance from the surface to the centre.

## 3D scene (Blender)
Earth cut open like core.py. A glowing blue ribbon (the Nile) is lifted from Africa, straightened and lowered into a straight
shaft from Egypt to the Earth's centre; it reaches the centre and sticks out the other side by ~280 km.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines
In `voice/scripts/nile-2.json` (story times in seconds).

## On-screen events (`episodes/nile-2.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['الأمازون 🌳', 'الفرات', 'دجلة', 'المسيسيبي', 'اليانغتسي']

## Done when
`out/nile-2_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
