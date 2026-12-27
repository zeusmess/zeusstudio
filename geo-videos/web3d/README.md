# Geo 3D without Blender
`earth.html` draws the same Earth as the Blender episodes with three.js in headless Chromium.
`compare_blender_left_web_right.jpg`: same camera, Blender left (with the water ball), browser right.
Test: `cd geo-videos && node web3d/test.cjs` -> `web3d/test.jpg` and seconds per frame (about 0.23 on 2 CPU cores).

Still to build for each episode:
- Port the objects, camera timeline and animation from `blender/<name>.py` (use it as the reference, do not run it).
  Same axes: Z up, `d(lat, lon)`. Blender lens L (36 mm sensor on the tall side) = vertical fov `2*atan(18/L)`.
- Write the frames in the format `render.mjs` already reads: `out/3d/<slug>/00001.jpg ...` at 24 fps, plus
  `proj.json` = `{"fps":24,"frames":{"1":{"anchor":[x,y,depth]}}}` with x,y in 1080x1920 pixels. The anchor
  names are in each script's `anchors()`. Then the overlay, voice and end card steps work unchanged.
- Contact shadows under objects matter: without them they look pasted on.
