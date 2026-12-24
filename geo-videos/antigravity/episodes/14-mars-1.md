# الحلقة 14: المريخ جنب الأرض

- **slug:** `mars-1` · **Blender script:** `blender/mars.py` · **episode:** 14 · **duration (story):** 41 s
- **Template to copy:** `blender/water.py (two planets side by side)`

## Facts (only these numbers go on screen)
- Mars diameter 6,779 km (~53% of Earth). Gravity 3.71 m/s² ≈ 38% of Earth → 70 kg feels like ~27 kg.
- Olympus Mons ≈ 21.9 km high (~2.5 × Everest). A Mars day = 24 h 37 min (NASA Mars fact sheet).

## 3D scene (Blender)
Earth and Mars (red procedural material: noise + dark patches) side by side at true scale, then camera on Mars with a tiny
Everest cone next to Olympus Mons (wide shield volcano). Simple person figure jumping higher on Mars (2 capsules).
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines → `voice/scripts/mars-1.json`
```json
{"story": [
  [0.2, "لو المريخ وقف جنب الأرض… هيبان قد إيه؟"],
  [4.5, "قطره حوالي نص قطر الأرض بس."],
  [9.0, "والجاذبية فيه ضعيفة: لو وزنك سبعين كيلو، هتحس إنك سبعة وعشرين بس!"],
  [16.0, "وفيه أعلى بركان في المجموعة الشمسية: أوليمبوس، ارتفاعه حوالي اتنين وعشرين كيلو."],
  [23.0, "يعني أعلى من إفرست مرتين ونص!"],
  [29.0, "واليوم هناك أطول من يومنا بسبعة وتلاتين دقيقة بس."],
  [36.0, "تحب تعيش على المريخ؟ اكتب رأيك في الكومنتات."]
]}
```

## On-screen events (`episodes/mars-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['أيوه 🚀', 'لا طبعًا 😅', 'لو فيه نت', 'سنة واحدة بس', 'مع صحابي']

## Done when
`out/mars-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
