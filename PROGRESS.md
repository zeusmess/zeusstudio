# 5 + 5 • production

The owner explicitly requested all ten after the style test, with effects only. No speech or music. They will add VO themselves. Don't publish, schedule, or generate more episodes. The five Hara timelines are in page5/episodes/ep06.json through ep10.json. Geo source JSONs and the existing series renderers stay untouched. Stage 1 references are deliver/hara-ep05.jpg and deliver/geo-planets.jpg.

## Handoff

- deliver/voice-guide.md has 83 timed recording cues. The VO timing and mouth movement are estimates until the owner records them. Episode 08 of Hara is dialogue-free.
- deliver/captions.md contains suggested social copy. No post was sent.
- Masters in deliver/ are 1080×1920 H.264, 30 fps, animation on twos, stereo AAC at 48 kHz. SFX target about −18 LUFS before VO for headroom. Each has a cover and a -check.jpg sheet with a reference frame first (Hara ep05 or browser Earth).
- Hara 06–10 and Geo 7 planets-1, 9 sky-1, 10 sun-1, 11 nile-2, 12 sahara-1 only. Check deliver/ for completed masters.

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
```

Completed 10-second chunks are reused within WORK. Use a fresh directory to rebuild changed scenes. Never commit the cache, raw frames, keys, or dependencies. Render production audio from foley.py for Hara and sfx.py in effects-only mode for Geo. Sky's aircraft, buildings and ISS illustrate heights and use exaggerated widths for phone readability. Camera holds and reframing in beats.js keep the original overlay clock. The next Hara title on the teaser is provisional.
