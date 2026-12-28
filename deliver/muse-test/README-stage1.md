# Stage 1 — style test (muse-test)

Source branch: `claude/practical-mccarthy-hqhtxs` @ `dfb150662e08db985d3d4bbef63dcbf1ffb81b24`.
No shared files or old episodes were edited; new code is in `deliver/muse-test/tools/` only.

## Comparisons (finished frame | re-render, same scale)

- Geo عربي ep09 (sky-1), t = 12.0 s (frame 720 of the 60 fps finished video):
  [geo09-compare.svg](geo09-compare.svg)
- حارة 8 بت ep07 (إيجار الشمس), t = 12.5 s (frame 750 of the 60 fps finished video):
  [hara07-compare.svg](hara07-compare.svg)

The `.svg` files wrap the comparison JPGs because this machine's GitHub connector
pushes UTF-8 text only (no binary PNG/JPG). The full-size PNG frames
(`geo09-finished-frame.png`, `geo09-rerender.png`, `hara07-finished-frame.png`,
`hara07-rerender.png`, `geo09-compare.jpg`, `hara07-compare.jpg`) were produced
locally alongside this README but could not be pushed through that connector.

## Verdict: both match

| Frame | MAE (0–255) | Pixels within 12/255 | PSNR |
|---|---|---|---|
| Geo 09 @ 12.0 s | 2.23 | 98.8% | 36.9 dB |
| حارة 07 @ 12.5 s | 1.39 | 94.9% | 36.6 dB |

Visually identical: same layout, characters, Arabic text, captions, badge/handle,
colours. Remaining differences are only H.264 compression and film grain in the
finished videos. Re-renders were passed through the same colour conversion the
production pipeline uses (full-range canvas → BT.709 limited → back) before comparing.

## How they were re-rendered (repo code only, no AI, no Blender)

- حارة: `page5/tools/cast_assets.py` + `page5/tools/prepare.py` build the cast/background
  assets, then `tools/hara-frame.cjs` (new) paints t=12.5 with `page5/tools/animate.js`
  on `@napi-rs/canvas`, exactly like `page5/tools/film.cjs`.
- Geo: `tools/geo-frame.cjs` (new) assembles the same page as
  `geo-videos/web3d/batch/render.cjs` (earth.html + space.js + sky-1.js three.js scene,
  common.js + scenes/geo3d.js overlay, beats.js camera holds, watermark) but inlines
  every file into one page, because this machine's sandboxed Chromium cannot reach the
  localhost server render.cjs uses. SwiftShader WebGL, `paint(12.0)`.
- Finished frames extracted frame-accurately with ffmpeg `select='eq(n,720)'` / `eq(n,750)`.
- `tools/compare.py` (new) builds the side-by-side sheets and the stats above.

Finished videos probed: Geo 09 = 1080×1920, 60 fps, H.264 + AAC 48 kHz stereo, 44.0 s.
حارة 07 = 1080×1920, 60 fps, H.264 + AAC 48 kHz stereo, 63.4 s.

## Machine capability

Works: Node 24, Python 3.12 (venv with Pillow 13 + raqm — the system Pillow 10.2 crashes
in `cast_assets.py` on rounded rectangles), ffmpeg 9.1, `@napi-rs/canvas` (~55 ms/frame
for حارة), headless Chromium with SwiftShader WebGL for Geo.
Limits: `@sparticuz/chromium` and Playwright's Chromium download are blocked by this
machine's package policy; the sandboxed system Chromium is used instead and cannot
reach localhost (hence the inlined Geo renderer). No GPU.

## Voices (note only — samples are Stage 2)

`page5/assets/vo/CAST_VOICES.md` defines the cast as ElevenLabs voice IDs (via vidIQ),
e.g. يوسف and وَنَس have named voices there. This machine has no ElevenLabs/vidIQ access
or API key, so those exact voices cannot be generated here yet; reference recordings
exist in `final/voice/` (sky-1.mp3, hara-narration.mp3, haraA.mp3). No voice was swapped.

Stopped after Stage 1, waiting for approval.
