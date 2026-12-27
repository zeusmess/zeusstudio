#!/usr/bin/env bash
# GitHub integration accepts at most 16 MiB including base64 and JSON.
# Keep an untouched export outside Git for editing when a smaller copy is needed.
set -eu
name=$1
src=deliver/$name.mp4
mkdir -p "$WORK/masters"
raw="$WORK/masters/$name.mp4"
if [[ $(stat -c%s "$src") -gt 12500000 ]]; then
  cp "$src" "$raw"
  case "$name" in
    hara-*) rate=1050;;
    geo-*) rate=2010;;
  esac
  ffmpeg -y -v error -threads 2 -i "$raw" -map 0:v -map 0:a -c:v libx264 -pix_fmt yuv420p -crf 18 -preset veryfast -threads 2 -maxrate "${rate}k" -bufsize 2100k -g 120 -c:a copy -movflags faststart "$WORK/$name-mobile.mp4"
  test "$(stat -c%s "$WORK/$name-mobile.mp4")" -lt 12520000
  mv "$WORK/$name-mobile.mp4" "$src"
fi
ffprobe -v error -show_entries format=size,duration:stream=codec_name,width,height,nb_frames -of csv=p=0 "$src"
