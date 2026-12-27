#!/usr/bin/env bash
# Stamps the page watermark onto already-rendered videos (audio is copied untouched).
# usage: ./brand.sh out/cairo.mp4 out/cairo_no_music.mp4 ...
set -euo pipefail
cd "$(dirname "$0")"
WM=out/watermark.png
[ -f "$WM" ] || node watermark.mjs "${BRAND:-Geo عربي}" "$WM"
for f in "$@"; do
  tmp="${f%.mp4}.branding.mp4"
  ffmpeg -y -loglevel error -i "$f" -i "$WM" -filter_complex "[0:v][1:v]overlay=0:0" \
    -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -c:a copy -movflags +faststart "$tmp"
  mv "$tmp" "$f"; echo "branded $f"
done
