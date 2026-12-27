#!/usr/bin/env bash
# One episode end to end. usage: tools/make_episode.sh <slug> <blender_script_name> [--samples 6]
# needs: voice/scripts/<slug>.json and voice/lines/<slug>/*.mp3 (python3 voice/tts_elevenlabs.py <slug>)
set -euo pipefail; cd "$(dirname "$0")/.."
SLUG=$1; BL=$2; SAMPLES=${4:-6}
mkdir -p out/3d
echo "== 3D frames (resumable)"; .blender-venv/bin/python blender/$BL.py -- out/3d/$SLUG --samples $SAMPLES > out/3d/$SLUG.log 2>&1
echo "== fit to voice";        python3 voice/fit_timemap.py $SLUG
echo "== overlay + sfx";       node render.mjs episodes/$SLUG.json
echo "== voice + music";       python3 voice/mix.py $SLUG
echo "== end card";            bash tools/add_endcard.sh out/${SLUG}_vo.mp4 out/${SLUG}_final.mp4
