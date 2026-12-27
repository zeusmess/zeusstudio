#!/usr/bin/env bash
# Run at repo root with WORK pointing to the absolute per-batch cache path.
set -eu
id=$1
dir=$WORK/$id
py=page5/.venv/bin/python
mkdir -p deliver
if [[ $id == ep* ]]; then
  src=page5/assets/endcard/card_social.mp4
  end=$WORK/hara-end.mp4
  args=(-i "$src" -an -t 5)
  name=hara-${id:2}
  "$py" page5/tools/foley.py "$id"
else
  end=$WORK/geo-end.mp4
  args=(-loop 1 -framerate 30 -i geo-videos/logos/endcard_v.png -an -t 3)
  name=geo-$id
  "$py" geo-videos/sfx.py "$dir/sounds.json" "$dir/sfx.wav" 0
fi
if ! test -f "$end"; then
  ffmpeg -v error -y -filter_threads 1 "${args[@]}" -vf 'fps=30,fade=in:n=8,scale=1080:1920:out_color_matrix=bt709,format=yuv420p,setsar=1' -c:v libx264 -pix_fmt yuv420p -colorspace bt709 -color_trc bt709 -color_primaries bt709 -threads 2 -crf 16 -preset veryfast -video_track_timescale 15360 "$end.tmp.mp4"
  mv "$end.tmp.mp4" "$end"
fi
cat "$dir/parts.txt" > "$dir/all.txt"
echo "file $end" >> "$dir/all.txt"
ffmpeg -loglevel error -y -f concat -safe 0 -i "$dir/all.txt" -i "$dir/sfx.wav" -map 0:v -map 1:a -c:v copy -af 'loudnorm=I=-18:TP=-2:LRA=10,aresample=48000' -c:a aac -b:a 160k -movflags faststart "$dir/final.mp4"
mv "$dir/final.mp4" "deliver/$name.mp4"
ffprobe -v error -show_entries format=duration,size -of csv=p=0 "deliver/$name.mp4"
