# 5 + 5 • production

The owner explicitly requested all ten after the style test, with effects only. No speech or music. They will add VO themselves. Don't publish, schedule, or generate more episodes. The five Hara timelines are in page5/episodes/ep06.json through ep10.json. Geo source JSONs and the existing series renderers stay untouched. Stage 1 references are deliver/hara-ep05.jpg and deliver/geo-planets.jpg.

## Handoff

- deliver/voice-guide.md has 83 timed recording cues. The VO timing and mouth movement are estimates until the owner records them. Episode 08 of Hara is dialogue-free.
- deliver/captions.md contains suggested social copy. No post was sent.
- Phone exports in deliver/ are 1080×1920 H.264, 30 fps, animation on twos, stereo AAC at 48 kHz. SFX target about −18 LUFS before VO for headroom. Each has a cover and a -check.jpg sheet with a reference frame first (Hara ep05 or browser Earth).
- Hara 06–10 and Geo 7 planets-1, 9 sky-1, 10 sun-1, 11 nile-2, 12 sahara-1 only. See the export table below.

## Resume production

Pull before resuming. Run bash cloud_setup.sh. The environment here could not install Playwright system dependencies. A local Playwright-compatible Chromium with SwiftShader was used. No Blender. From the project root, use an absolute cache path outside the tracked files. Set CHROMIUM_PATH to the path printed by the Chromium package if using the fallback below.

```sh
export WORK="$PWD/.studio" OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$WORK"
npm install --prefix "$WORK" --no-audit --no-fund @napi-rs/canvas @sparticuz/chromium playwright
export NODE_PATH="$WORK/node_modules:$NODE_PATH"
export CHROMIUM_PATH=$(cd "$WORK" && TMPDIR="$WORK" node --input-type=module -e "import c from '@sparticuz/chromium';console.log(await c.executablePath())")
page5/.venv/bin/python page5/tools/cast_assets.py
page5/.venv/bin/python page5/tools/prepare.py
python3 geo-videos/web3d/batch/guide.py
bash geo-videos/web3d/batch/queue.sh ep06 ep07 ep08 ep09 ep10
bash geo-videos/web3d/batch/queue.sh planets-1 sky-1 sun-1 nile-2 sahara-1
# Optional transport step for this GitHub connector. Keep full exports first.
for name in hara-{06,07,08,09,10} geo-{planets-1,sky-1,sun-1,nile-2,sahara-1}; do
  bash geo-videos/web3d/batch/mobile.sh "$name"
done
bash geo-videos/web3d/batch/stems.sh deliver/*.mp4
python3 geo-videos/web3d/batch/guide.py --ready-only
```

Completed 10-second chunks are reused within WORK. Use a fresh directory to rebuild changed scenes. Never commit the cache, raw frames, keys, or dependencies. Render production audio from foley.py for Hara and sfx.py in effects-only mode for Geo. Sky's aircraft, buildings and ISS illustrate heights and use exaggerated widths for phone readability. Camera holds and reframing in beats.js keep the original overlay clock. The next Hara title on the teaser is provisional.

## Current exports (10/10)

Each listed file has a JPG cover, a comparison sheet, and a matching AAC effects track in deliver/sfx. Open deliver/README.md for a phone-friendly index. For exports over the connector limit, mobile.sh preserves the original in the untracked master directory before encoding a smaller copy at the same resolution. The separate editing masters are handed off privately. The exports already contain the effects. Add speech on a separate track, then check levels against the final mix target and adjust cue timing after recording.

| Video | Runtime | GitHub size | Editing copy |
| --- | --- | --- | --- |
| [hara-06](deliver/hara-06.mp4) | 78 s | 10.81 MB | separate master |
| [hara-07](deliver/hara-07.mp4) | 79 s | 10.88 MB | separate master |
| [hara-08](deliver/hara-08.mp4) | 83 s | 11.58 MB | separate master |
| [hara-09](deliver/hara-09.mp4) | 78 s | 10.63 MB | separate master |
| [hara-10](deliver/hara-10.mp4) | 81 s | 10.85 MB | separate master |
| [geo-planets-1](deliver/geo-planets-1.mp4) | 44 s | 7.58 MB | separate master |
| [geo-sky-1](deliver/geo-sky-1.mp4) | 44 s | 8.36 MB | separate master |
| [geo-sun-1](deliver/geo-sun-1.mp4) | 44 s | 9.73 MB | separate master |
| [geo-nile-2](deliver/geo-nile-2.mp4) | 44 s | 7.41 MB | separate master |
| [geo-sahara-1](deliver/geo-sahara-1.mp4) | 44 s | 7.69 MB | separate master |

All ten effects-only episodes delivered. Recording and final voice alignment are with the owner. No pending renders in this batch.
