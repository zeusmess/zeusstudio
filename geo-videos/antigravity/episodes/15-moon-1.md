# الحلقة 15: القمر قد أفريقيا؟

- **slug:** `moon-1` · **Blender script:** `blender/moon.py` · **episode:** 15 · **duration (story):** 41 s
- **Template to copy:** `blender/water.py (moon sphere over Africa)`

## Facts (only these numbers go on screen)
- Moon diameter 3,474 km (NASA); Africa is ~7,400 km wide east–west (Britannica).
- Moon surface area ≈ 37.9 million km² vs Africa ≈ 30.4 million km² → only ~25% more than Africa.
- About 49–50 Moons fit inside the Earth by volume.

## 3D scene (Blender)
Moon (grey noise material) drops onto the Earth and rests over Africa at true scale — it fits inside Africa's width.
Then the Moon's surface 'peels' into a flat disc over Africa (simple scale animation) to compare areas.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines → `voice/scripts/moon-1.json`
```json
{"story": [
  [0.2, "لو حطينا القمر على خريطة أفريقيا… هيغطيها؟"],
  [4.5, "قطر القمر حوالي تلات آلاف وخمسمية كيلو."],
  [10.0, "وعرض أفريقيا حوالي سبعة آلاف وأربعمية كيلو… يعني القمر يدخل جواها مرتين!"],
  [17.0, "بس لو فرّدنا سطح القمر كله… مساحته أكبر من أفريقيا بحوالي الربع بس."],
  [24.0, "وجوه الأرض تساع حوالي خمسين قمر."],
  [30.0, "القمر أصغر بكتير من ما بنتخيل لما نشوفه في السما."],
  [36.0, "تحب نحط القمر على أنهي دولة المرة الجاية؟"]
]}
```

## On-screen events (`episodes/moon-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['مصر 🇪🇬', 'السعودية 🇸🇦', 'أمريكا 🇺🇸', 'أوروبا', 'أستراليا 🇦🇺']

## Done when
`out/moon-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
