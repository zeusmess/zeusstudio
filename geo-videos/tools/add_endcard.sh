#!/usr/bin/env bash
# Appends the "هتلاقينا برضه على" end card (3 s) to a vertical video. usage: tools/add_endcard.sh in.mp4 out.mp4
set -euo pipefail; cd "$(dirname "$0")/.."
[ -f logos/endcard_v.png ] || node endcard.mjs
ffmpeg -v error -y -i "$1" -loop 1 -t 3 -framerate 30 -i logos/endcard_v.png -f lavfi -t 3 -i anullsrc=r=48000:cl=stereo \
  -filter_complex "[1:v]format=yuv420p,fade=in:0:8,setsar=1,fps=30[e];[0:v]setsar=1,fps=30[m];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[m][a0][e][2:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$2"
echo "$2"
