#!/usr/bin/env bash
# Rebuilds out/3d/<slug>/ (frames + proj.json) from handoff/<slug>/ so the voice step can re-render the overlay.
set -euo pipefail; cd "$(dirname "$0")/.."
SLUG=$1; mkdir -p out/3d/$SLUG
ffmpeg -v error -y -i handoff/$SLUG/bg.mp4 -q:v 2 -start_number 1 out/3d/$SLUG/%05d.jpg
cp handoff/$SLUG/proj.json out/3d/$SLUG/proj.json; ls out/3d/$SLUG | wc -l
