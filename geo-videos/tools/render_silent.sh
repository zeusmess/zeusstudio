#!/usr/bin/env bash
# Renders one episode WITHOUT voice and packs it for the voice step.
# usage: tools/render_silent.sh <slug> <blender_script_name> [samples]
#  -> out/<slug>.mp4 (silent preview with sound effects) and handoff/<slug>/ (bg.mp4 + proj.json + preview.mp4)
set -euo pipefail; cd "$(dirname "$0")/.."
SLUG=$1; BL=$2; SAMPLES=${3:-6}
mkdir -p out/3d handoff/$SLUG
echo "== 3D frames (resumable)"; .blender-venv/bin/python blender/$BL.py -- out/3d/$SLUG --samples $SAMPLES > out/3d/$SLUG.log 2>&1
N=$(ls out/3d/$SLUG/*.jpg | wc -l); echo "frames: $N"
echo "== overlay preview";     node render.mjs episodes/$SLUG.json
echo "== pack";               ffmpeg -v error -y -framerate 24 -i out/3d/$SLUG/%05d.jpg -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p handoff/$SLUG/bg.mp4
cp out/3d/$SLUG/proj.json handoff/$SLUG/proj.json
ffmpeg -v error -y -i out/$SLUG.mp4 -vf scale=540:-2 -c:v libx264 -crf 26 -c:a aac -b:a 96k handoff/$SLUG/preview.mp4
du -sh handoff/$SLUG; echo "done: handoff/$SLUG"
