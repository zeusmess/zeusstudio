#!/usr/bin/env bash
# Remux the exact stereo effects track for editors. No lossy re-encode.
set -euo pipefail
mkdir -p deliver/sfx
for video in "$@"; do
  name=$(basename "$video" .mp4)
  file="deliver/sfx/$name.m4a"
  ffmpeg -v error -y -i "$video" -map 0:a:0 -c:a copy -movflags faststart "$file"
  audio_hash() { ffmpeg -v error -i "$1" -map 0:a:0 -c:a copy -f hash -; }
  test "$(audio_hash "$video")" = "$(audio_hash "$file")"
  echo "$name: same AAC packets"
done
