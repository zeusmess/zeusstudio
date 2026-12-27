# حارة 8 بت: rules for coding agents

Read `README.md` in this folder first: it is the show bible (characters, places, palette, rules).
Published: ep01-ep05. Handle on every frame: `@hara.8bit`.

## Never change (this is what makes it the same show)
- Character designs in `tools/characters.py`: face shapes, hair, glasses, clothes, signature colours, proportions.
- Places and shop names in `tools/make_world.py`; palette in `tools/style.py`; fonts Lalezar and Cairo.
- Caption box, word-by-word highlight, speaker colours, position (`tools/epkit.py`).
- Theme, instruments and sonic logo (`tools/music.py`); door-and-light transition; arch framing.
- Exactly ONE red detail per episode, and it is the key to the twist.
- Kahraman (the cat) and the hidden neon eye appear in every episode.
- 1080x1920, 30 fps, 60-80 seconds. End: lesson card, question, "حكاية رقم NN", teaser of the next
  episode, then `assets/endcard/card_social.mp4`.

## May be improved (same drawing, better craft)
- Light and shade on faces and clothes, contact shadows, rim light from lanterns and windows.
- Richer backgrounds: brick and wood texture, depth layers, parallax, dust, steam, rain, reflections.
- Acting: anticipation, follow-through on hair and clothes, breathing, eye darts, brows, hand gestures.
- Staging: more shot sizes (wide, medium, close, over-shoulder), camera pushes, foreground framing.
- Put new shared drawing code in `tools/craft2.py`. Do not edit the shared files above.

## Files for one episode
`episodes/epNN_name.md` (script, scenes, voice table) -> `assets/vo/epNN/NN.wav` -> `tools/epN.py`
-> `out/epNN_name.mp4` and `out/epNN_cover.png`. Closest template: `tools/ep5.py`.
Setup: `pip install -r requirements.txt` and ffmpeg. Pillow must have raqm (Arabic shaping).
Stills: `python3 page5/tools/ep5.py preview`. Without voice files the engine estimates timing (animatic).

## Voices (keep the same voice per character)
The approved cast is `assets/vo/CAST_VOICES.md` (voice IDs and pitch changes). It overrides the older voice
names inside the ep02-ep04 scripts. ep05 was voiced later: compare by ear with `assets/vo/ep05` and tell the
owner if a character sounds different there. Never use another voice silently: write the voice table, then
ask for the files.
