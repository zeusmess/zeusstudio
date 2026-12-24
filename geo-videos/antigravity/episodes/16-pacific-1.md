# الحلقة 16: المحيط الهادي أكبر من كل اليابسة

- **slug:** `pacific-1` · **Blender script:** `blender/pacific.py` · **episode:** 16 · **duration (story):** 41 s
- **Template to copy:** `blender/water.py Earth + material masks`

## Facts (only these numbers go on screen)
- Pacific Ocean ≈ 165.25 million km² (NOAA/Britannica); all land on Earth ≈ 148.9 million km².
- It covers about a third of the Earth's surface.

## 3D scene (Blender)
Earth turns to show the Pacific side (almost all blue). Then all continents 'lift off' as amber shapes (use the earth texture land
mask with a key-framed offset/scale) and gather inside the Pacific outline — they fit with room to spare.
Anchors to export in `anchors()`: every point a chip/ring/span points at (e.g. object centres, tops, edges).

## Voice lines → `voice/scripts/pacific-1.json`
```json
{"story": [
  [0.2, "لو جمعنا كل قارات العالم… هتدخل جوه محيط واحد؟"],
  [4.5, "دي الأرض من ناحية المحيط الهادي… شايف؟ كلها تقريبًا مية!"],
  [10.0, "المحيط الهادي مساحته حوالي مية خمسة وستين مليون كيلو مربع."],
  [16.0, "وكل اليابسة على الأرض: حوالي مية تمانية وأربعين مليون."],
  [22.0, "يعني كل القارات مع بعض… تدخل جوه المحيط الهادي وتفضل مساحة!"],
  [29.0, "المحيط ده لوحده بيغطي حوالي تلت الكوكب."],
  [36.0, "تحب نقارن إيه بالمحيط الهادي المرة الجاية؟"]
]}
```

## On-screen events (`episodes/pacific-1.json`, copy `episodes/spin-1.json`)
- One `title` per voice line, starting at the line's story time (short version of the line, 1 emoji).
- A `chip` with `count` for every big number, a `panel` for the main surprise, a `note` with the source.
- `cta` at ~37 s with `cta1` = the last question, `cta2` = "اكتبها في الكومنتات", `cta` =
  ['أفريقيا 🌍', 'آسيا', 'القمر 🌙', 'المريخ 🔴', 'البحر المتوسط']

## Done when
`out/pacific-1_final.mp4` exists, ~45–55 s, ends with the end card, stills checked (no text off screen, numbers correct).
