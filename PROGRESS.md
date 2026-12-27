# Stage 1 • waiting for the owner's style approval

Scope on claude/happy-rubin-sny8h7 follows ASTRA_START.md. No new episode, script, voice, video or publishing work started.

- deliver/hara-ep05.jpg — existing ٧ دقايق frame 412 at 30 fps (left), same pose, captions and handle with morning light, shadows and texture (right).
- deliver/geo-planets.jpg — full two-panel Earth reference (left), planets-1 WebGL background at 20.25 s (right). The wide shot uses the existing 34 mm camera, ring tilt and object positions. The Earth reference is a different scene. No overlay changes. Only the single still is implemented.
- Badge numbers in the five Geo JSON files match the batch. Confirm on-screen facts against the approved sources before scripts. No factual numbers on these Geo test frames.

## Reproduce from repo root

Run bash cloud_setup.sh. Use a Playwright Chromium with SwiftShader. If the dependency install needs root, use an existing Chromium via CHROMIUM_PATH. Here the setup's browser install failed, so the test used the Chromium binary from @sparticuz/chromium extracted outside the repo with executablePath(). Playwright was available in the environment. No Blender.

```sh
page5/.venv/bin/python -B page5/tools/craft2.py
page5/.venv/bin/python -B geo-videos/web3d/compare.py
```

## After approval only

Pull latest changes. Stage 2 is scripts and voice-file lists only, then stop again. Keep Geo overlays and scripts. No other batch.

- حارة 8 بت • 06 الدعوة، 07 إيجار الشمس، 08 أسبوع مع كهرمان (صامتة)، 09 الرقم الغلط، 10 جوابات من غير إمضا
- Geo عربي • 7 planets-1، 9 sky-1، 10 sun-1، 11 nile-2، 12 sahara-1
