# Studio batch: 5 episodes of حارة 8 بت + 5 episodes of Geo عربي

**THIS BATCH ONLY: حارة 06-10 and Geo 7, 9, 10, 11, 12.** The rows under "Later" are for another batch:
do not write, voice or render them now.

Reply to the owner in simple Egyptian Arabic, short messages. They follow from a phone.
Two shows live here. Never mix their styles:
- `page5/`      حارة 8 بت  -> read `page5/AGENTS.md` and `page5/README.md`
- `geo-videos/` Geo عربي    -> read `geo-videos/AGENTS.md` and `geo-videos/antigravity/README.md`
Do not touch the games, Android, Firebase or workflow files. Never print, store or commit a key.

## Working in the cloud (the owner only has a phone)
- Setup: `bash cloud_setup.sh`. حارة runs with `page5/.venv/bin/python`.
- There is no GPU and the disk is small. Render in resumable parts, delete raw frames after each finished
  episode, and time a few frames before a full render. Tell the owner if a render will not fit.
- The owner cannot open local files. Put everything they must see in `deliver/` and commit and push it:
  comparison images as JPG, videos as MP4 under 45 MB each (`git add -f` if ignored). Then give the exact
  GitHub link to each file.
- Push to your own working branch. Later stages may start on a new machine, so `PROGRESS.md` must hold
  everything needed to continue. Audio files arrive as commits: pull before each stage.

## حارة 8 بت: episodes 06-10
| No. | Title | Lead | Premise |
|---|---|---|---|
| 06 | الدعوة | دهشان | Already promised by the ep05 teaser. README section 6 |
| 07 | إيجار الشمس | برعي | README section 6 |
| 08 | أسبوع مع كهرمان | كهرمان | No dialogue at all. README section 6 |
| 09 | الرقم الغلط | برعي + يوسف | README section 6 |
| 10 | جوابات من غير إمضا | برعي + ونس | README section 3, Wanas |

Later:

| No. | Title | Lead | Premise |
|---|---|---|---|
| 11 | شعرة معاوية | the barber (new) | Two brothers have not spoken for ten years; the barber keeps "mistakenly" booking them at the same hour. Red: his appointment book |
| 12 | الروشتة الأخيرة | يوسف + ونس | README section 3, Wanas |
| 13 | العيش والملح | the baker (new) | Customers complain that the count is wrong: there is always one extra loaf. Red: the thread on that loaf. Why it is there is the twist |
| 14 | الجواب | يوسف | He opens his father's letter. Must agree with ep01, ep10 and ep12 |
| 15 | آخر مشهد | الكل | README section 6 |
Titles 11 and 13 are proposals, not approved yet. Episodes 06-10 need no new main character.
New characters follow the README rule: rare name, unused colour, one secret, one relation.

## Geo عربي: episodes 7, 9, 10, 11, 12
Overlay and script already exist for these and for 13-16: keep them. Only the 3D background is redrawn.
| No. | slug | Reference scene in `blender/` |
|---|---|---|
| 7 | planets-1 | planets |
| 9 | sky-1 | sky |
| 10 | sun-1 | sun |
| 11 | nile-2 | nile2 |
| 12 | sahara-1 | sahara |

Later:

| No. | slug | Reference scene in `blender/` |
|---|---|---|
| 13 | light-1 | light |
| 14 | mars-1 | mars |
| 15 | moon-1 | moon |
| 16 | pacific-1 | pacific |
| 17 | NEW | propose 3 topics; the owner picks one |
Episode 8 is finished (`ball-1`, every human in one ball). `people-1` is an older, similar idea with the same
number: do NOT produce it. Check that the badge number in each `episodes/<slug>.json` matches this table.
**No Blender.** The owner does not want it. Draw the 3D with code in the browser: read `geo-videos/web3d/README.md`.
It already matches the published Earth. The files in `blender/` are only the reference for positions, camera and
timing. This overrides every Blender instruction in `geo-videos/AGENTS.md`, `tools/` and the Antigravity guide.
Re-check every number on screen against NASA, USGS, UN or Britannica.

## "Same look, better craft"
- Geo: keep the layout, colours, fonts, badge, overlay and end card. Improve only Earth detail, clouds,
  atmosphere glow, night lights, materials, sun light, camera easing, and render samples.
- حارة: keep / improve lists are in `page5/AGENTS.md`.
- Put improvements in NEW helper files, so old episodes still render exactly as before.

## Stages. Stop after each one and wait for approval
1. STYLE TEST. No episodes yet.
   a. حارة: take one existing ep05 frame; show the original beside your improved version.
   b. Geo: one frame of the planets-1 scene drawn in the browser, beside `web3d/compare_blender_left_web_right.jpg`.
   c. List the 5 titles for each show, one line each.
   If a character or layout looks different and not just better drawn, fix it before showing.
2. SCRIPTS. Full scripts for حارة 06-10, with voice tables. Finished voice lines for Geo 7, 9, 10, 11, 12.
   Then list exactly which audio files are needed: path, character, line.
3. PILOT. One full episode of each show (حارة 06, Geo 7). Without voice files, deliver an animatic and say so.
4. THE OTHER EIGHT. One episode of each show at a time (حارة 07 + Geo 9, and so on). For each: contact sheet beside a published episode, check text inside
   the safe area, Arabic shaping, captions in sync, one red detail, Kahraman and the eye, correct handle,
   duration, audio level about -14 LUFS, end card. Deliver MP4, cover, and captions per platform.
Commit after each episode and update `PROGRESS.md` (done / next / waiting for owner). Never publish or schedule.
Do not commit raw frames. If the machine is too slow for a full render, render in resumable parts and say so.
