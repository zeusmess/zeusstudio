#!/usr/bin/env bash
# 12 s teaser story for deep-1: hook, the drop up to the splash, then the "tonight 7 pm" card.
set -euo pipefail; cd "$(dirname "$0")/.."
ffmpeg -v error -y -ss 0 -t 4.35 -i out/deep-1_vo.mp4 -ss 16.1 -t 2.65 -i out/deep-1_vo.mp4 -loop 1 -framerate 30 -t 5 -i out/social/story_card.png -ss 22.5 -t 5 -i out/deep-1.mp4 -filter_complex \
"[0:v]fps=30,trim=0:2.6,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1.75,setsar=1,format=yuv420p[a];[1:v]fps=30,setsar=1,format=yuv420p[b];[2:v]setsar=1,format=yuv420p,fade=in:0:5:color=white[c];[0:a]aresample=48000,afade=out:st=4.2:d=0.15[x];[1:a]aresample=48000,afade=out:st=2.5:d=0.15[y];[3:a]aresample=48000,volume=.9,afade=in:d=0.15,afade=out:st=4:d=1[z];[a][x][b][y][c][z]concat=n=3:v=1:a=1[v][o]" \
 -map "[v]" -map "[o]" -c:v libx264 -crf 19 -pix_fmt yuv420p -c:a aac -b:a 160k -ar 48000 -movflags +faststart out/social/story_deep.mp4
