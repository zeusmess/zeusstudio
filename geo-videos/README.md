# Geo videos — "احفر من بلدك" series

Generates vertical (1080×1920, 60fps) videos: *if you dug a hole from your city straight through the Earth, where would you come out?*
Everything is drawn in code (Canvas + d3-geo) and the sound is synthesized (no samples, no music licences).

## Make an episode

```bash
cd geo-videos
npm install
cp episodes/cairo.json episodes/alex.json   # edit city, coordinates, exit text
node render.mjs episodes/alex.json          # -> out/alex.mp4 and out/alex_no_music.mp4
node render.mjs episodes/alex.json --stills 2,9,14,21   # quick preview PNGs
```

The antipode and the distance to the nearest land are **computed** from the city's coordinates
(Natural Earth 1:10m land). The texts about the exit point (nearest island name, season, time zone)
are in the episode file: check them for every new city.

`_no_music.mp4` has sound effects only, so you can add a trending sound inside TikTok/Instagram.

## Facts used (and their sources)

| Fact | Value |
|---|---|
| Earth's diameter | 12,742 km (mean radius 6,371 km) |
| Deepest hole ever drilled | Kola Superdeep Borehole, 12,262 m |
| Layers | crust ~35 km under continents, mantle to 2,890 km, outer core to 5,150 km, inner core to 6,371 km |
| Centre temperature | ~5,200 °C (sun's surface ~5,500 °C) |
| Pressure at the centre | ~3.6 million atmospheres |
| Fall time through a tunnel | ~38 min with Earth's real density profile (Klotz, Am. J. Phys. 2015) |
| Car at 100 km/h | 12,742 km ÷ 100 = 127 h ≈ 5.3 days |

## Files

- `scene.js` — the whole animation, a pure function `render(t)`; the timeline is the `T` object at the top.
- `render.mjs` — loads the scene in Chromium, captures frames, encodes with ffmpeg, adds audio.
- `audio.py` — sound design (numpy), timed from the same timeline.
- `episodes/*.json` — one file per city.
