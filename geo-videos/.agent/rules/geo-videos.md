# Geo عربي — rules for coding agents (Antigravity, Claude Code, …)

This folder makes the vertical 3D series **"الأرض 3D"** for the page **Geo عربي**
(YouTube @geo_arabic1 · TikTok @geo.arabic1 · Instagram @geo.arabic1).
Every new episode must look **exactly** like episodes 1–6: never invent a new style.

## The look (do not change)
- 1080×1920, Blender (Cycles, `blender/lib.py`) background + Canvas overlay `scenes/geo3d.js`.
- Overlay events only from the list at the top of `scenes/geo3d.js` (title, chip, span, panel, dot, ring, note, cta).
- Accent colours: amber, cyan, red, green, orange. Font Cairo. Series badge "🧊 الأرض 3D • الحلقة N".
- Earth: `blender/tex/earth.jpg` with the `earth_build` material copied from `blender/water.py`. Space world `space_world()`.
- Every video ends with the CTA (question + comment chips) **and then** the end card `logos/endcard_v.png`
  (added by `tools/add_endcard.sh`). Never skip the end card.
- Egyptian Arabic, short punchy lines. Numbers in Western digits with commas (1,670).

## Pipeline for one episode `<slug>` (story time first, then fitted to the voice)
1. `blender/<name>.py` — copy the closest template (`water.py` spheres on the Earth, `towers.py` objects side by side,
   `core.py` cut through the Earth, `ice.py`, `spin.py` animated materials). Keep `run(duration, anchors)`.
   Test: `.blender-venv/bin/python blender/<name>.py -- /tmp/test --res 360 --samples 4 --step 120`
2. `episodes/<slug>.json` — copy `episodes/spin-1.json`, set slug, episode number, bg3d `out/3d/<slug>`, events, cta.
3. `voice/scripts/<slug>.json` — `{"story": [[t, "line"], ...]}` (t = story seconds where the beat starts).
4. Voice: `python3 voice/tts_elevenlabs.py <slug>` → `voice/lines/<slug>/00.mp3 …` (needs ELEVENLABS_API_KEY).
5. Everything else: `bash tools/make_episode.sh <slug> <blender_script_name>` → `out/<slug>_final.mp4`.
   (renders the 3D frames, fits the timemap to the voice, renders the overlay, mixes voice + music + sfx, adds the end card)
6. Check stills: `node render.mjs episodes/<slug>.json --stills 1,8,16,24,32` and look at `out/stills/`.

## Facts
Every number on screen must come from the episode brief in `antigravity/episodes/` (sources listed there).
If you change a number, re-check it from a reliable source (NASA, USGS, UN, Britannica) and update the brief.

## Parallel work
Each episode only touches its own files: `blender/<name>.py`, `episodes/<slug>.json`, `voice/scripts/<slug>.json`,
`voice/lines/<slug>/`, `out/…<slug>…`. Never edit `voice/script.json`, `lib.py`, `geo3d.js`, `common.js` or `render.mjs`
from an episode task (ask first: they are shared by every episode).

## Captions (one per platform, same text, links to the OTHER two platforms)
```
<hook line> <emoji>
<one surprising fact>
<question for comments> 👇

📺 يوتيوب: youtube.com/@geo_arabic1        (not on YouTube)
🎵 تيك توك: tiktok.com/@geo.arabic1        (not on TikTok)
📸 إنستجرام: instagram.com/geo.arabic1     (not on Instagram)

#جغرافيا #هل_تعلم #معلومات + 2–3 topic tags (+ #Shorts on YouTube, #fyp on TikTok, #ريلز #explore on Instagram)
```
