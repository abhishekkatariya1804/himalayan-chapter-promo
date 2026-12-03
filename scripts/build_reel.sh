#!/usr/bin/env bash
# Build a 9:16 promo reel from event clips + text overlays + an end-card poster.
# Usage: scripts/build_reel.sh <audio_clip> <end_card_image> <output.mp4> "<clip>|<start>|<dur>|<overlay.png>" ...
# - Audio: ONLY <audio_clip> is used, from its start, for the whole reel (trimmed to video length).
#   To keep lip-sync, place segments cut from the audio clip at the same timeline position as their start time.
# - Overlays: render with `node scripts/render_overlays.js` (edit templates/reel_overlay.html first) -> reel/s1.png ...
# - End card: any poster image; it is centred on a blurred copy of itself and slowly zoomed (3.9 s).
# Example (3 Dec 2026 Open Mic):
#   scripts/build_reel.sh harshit_10nov.mp4 events/2026-12-03-open-mic/final_poster_used.png out/reel.mp4 \
#     "harshit_10nov.mp4|0|3.0|reel/s1.png" "crowd_9nov.mp4|0.3|2.5|reel/s2.png" ...
set -euo pipefail
AUDIO=$1; END=$2; OUT=$3; shift 3
W=$(mktemp -d); i=0; : > "$W/list.txt"
for spec in "$@"; do IFS='|' read -r SRC ST DUR OV <<<"$spec"; i=$((i+1))
  N=$(python3 -c "print(round($DUR*30))"); PAD=$(python3 -c "print($DUR+0.2)")
  ffmpeg -loglevel error -y -ss "$ST" -t "$PAD" -i "$SRC" -loop 1 -t "$PAD" -i "$OV" -filter_complex \
   "[0:v]fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,unsharp=5:5:0.6,eq=contrast=1.06:saturation=1.12,setsar=1[v];[1:v]format=rgba,fade=in:st=0.1:d=0.4:alpha=1[o];[v][o]overlay=0:0:shortest=1,format=yuv420p[out]" \
   -map "[out]" -an -frames:v "$N" -c:v libx264 -crf 18 -preset medium "$W/s$i.mp4"
  echo "file '$W/s$i.mp4'" >> "$W/list.txt"; done
ffmpeg -loglevel error -y -loop 1 -i "$END" -filter_complex "[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.12[bg];[b]scale=1080:1920:force_original_aspect_ratio=decrease:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,scale=2160:3840,zoompan=z='1+0.0010*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=117:s=1080x1920:fps=30,fade=in:st=0:d=0.3:color=white,format=yuv420p" -frames:v 117 -c:v libx264 -crf 18 "$W/end.mp4"
echo "file '$W/end.mp4'" >> "$W/list.txt"
ffmpeg -loglevel error -y -f concat -safe 0 -i "$W/list.txt" -c copy "$W/v.mp4"
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$W/v.mp4")
ffmpeg -loglevel error -y -i "$W/v.mp4" -i "$AUDIO" -filter_complex "[1:a]atrim=0:$D,asetpts=PTS-STARTPTS,aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.2,afade=t=out:st=$(python3 -c "print($D-1.6)"):d=1.6[a]" \
  -map 0:v -map "[a]" -c:v libx264 -crf 21 -preset slow -c:a aac -b:a 192k -movflags +faststart -shortest "$OUT"
rm -rf "$W"; echo "done: $OUT ($D s)"
