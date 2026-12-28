# 3D world, original characters
Look approved by the owner on 2026-12-28: characters stay exactly as drawn (whole, unlayered, facing the lens);
only the place, the light and the camera are 3D. Do not model or split the characters.
- `whole.py`: renders each character from the show's own drawing code, body plus head states.
- `post.py`: bloom, light in the air and colour grade for a rendered place.
- `stage.js`: moves the camera through the real mesh, projects the rendered places on it, draws captions.
- `shoot.cjs`: stills or 120 fps video from Chromium.
Episode data and sets are kept outside this public repository because they contain the riddle answers.
