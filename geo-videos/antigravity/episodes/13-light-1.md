# الحلقة 13: النور بيلف الأرض كام مرة في الثانية؟

- **slug:** `light-1` · **Blender script:** `blender/light.py` · **episode:** 13 · **duration (story):** 41 s
- **Template to copy:** `blender/water.py Earth + a moving emissive streak`

## Facts (only these numbers go on screen)
- Speed of light 299,792 km/s. Equator 40,075 km → ~7.5 laps per second.
- Earth→Moon ~1.3 s · Sun→Earth ~8 min 20 s (NASA).

## 3D scene (Blender)
Earth; a bright cyan streak (emissive tube with a trail made from a curve + taper) laps the equator. A counter ticks the laps.
Then the streak shoots to a small Moon (to the side) and a timer shows 1.3 s.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines → `voice/scripts/light-1.json`
```json
{"story": [
  [0.2, "لو قدرت تجري بسرعة النور… هتلف الأرض كام مرة في ثانية واحدة؟"],
  [5.0, "النور سرعته حوالي تلتمية ألف كيلو في الثانية."],
  [10.0, "ومحيط الأرض عند خط الاستوا حوالي أربعين ألف كيلو."],
  [15.0, "يعني في ثانية واحدة بس… هتلف الأرض سبع مرات ونص!"],
  [22.0, "ولو رايح القمر؟ ثانية وتلت بس."],
  [28.0, "لكن من الشمس لحد عندنا… بياخد حوالي تمن دقايق."],
  [36.0, "تحب نحسب إيه بسرعة النور المرة الجاية؟"]
]}
```

## On-screen events (`episodes/light-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['المريخ 🔴', 'أقرب نجم ⭐', 'مصر لأمريكا', 'آخر الكون 🌌', 'الشمس ☀️']

## Done when
`out/light-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
