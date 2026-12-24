# الحلقة 8: 8 مليار إنسان في مربع واحد

- **slug:** `people-1` · **Blender script:** `blender/people.py` · **episode:** 8 · **duration (story):** 41 s
- **Template to copy:** `blender/core.py / water.py Earth, zoom to Egypt + a flat square`

> ✅ **الكود جاهز:** `blender/people.py` (المشهد) · `episodes/people-1.json` (الكتابة على الشاشة) · `voice/scripts/people-1.json` (جمل الصوت).
> اتجرّب على لقطات صغيرة. فاضل بس: الصوت (`python3 voice/tts_elevenlabs.py people-1`) والرندر (`bash tools/make_episode.sh people-1 people`).

## Facts (only these numbers go on screen)
- World population ≈ 8.2 billion (UN World Population Prospects 2024).
- If each person stands on 1 m²: 8,200 km² → a square of about 90.5 km per side.
- Lebanon ≈ 10,452 km² (Britannica) → the square is smaller than Lebanon. Egypt ≈ 1,002,000 km² → ~0.8% of Egypt.

## 3D scene (Blender)
Earth with earth.jpg; camera flies from space to Egypt. A thin amber square (plane, emission edge) of 90.5 km side drawn on the
surface near Cairo, it grows from 0 to full size. Then camera pulls back to show how tiny it is next to Egypt and Africa.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines
In `voice/scripts/people-1.json` (story times in seconds).

## On-screen events (`episodes/people-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['القاهرة 🇪🇬', 'طوكيو 🇯🇵', 'دبي 🇦🇪', 'الإسكندرية', 'الرياض 🇸🇦']

## Done when
`out/people-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
