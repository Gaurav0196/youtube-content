#!/bin/bash
# Two-pass 1080p24 encode of .frames + the final mix -> final/<epNN_slug>_1080p.mp4, sized to fit one download (< 250 MB).
#   ./encode.sh [TARGET_MB]        default 235 MB
# The bitrate comes from the audio length: video_kbps = TARGET_MB * 8192 / seconds - 200 (audio), capped at 6000.
set -e; cd "$(dirname "$0")"; FF=../../tools/ffmpeg
NAME=$(basename "$(cd .. && pwd)" | tr '-' '_'); O=final/${NAME}_1080p.mp4; A=audio/final_mix_el.m4a
DUR=$($FF -i $A 2>&1 | sed -n 's/.*Duration: \([0-9:.]*\).*/\1/p' | awk -F: '{print $1*3600+$2*60+$3}')
KBPS=$(awk -v mb="${1:-235}" -v d="$DUR" 'BEGIN{b=int(mb*8192/d-200); if(b>6000)b=6000; print b}')
echo "encoding $O: ${DUR}s at ${KBPS}k"
V="-c:v libx264 -preset slow -tune animation -b:v ${KBPS}k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"
mkdir -p final
$FF -y -loglevel error -framerate 24 -i .frames/f%06d.jpg $V -pass 1 -passlogfile .x264 -an -f null /dev/null
$FF -y -loglevel error -framerate 24 -i .frames/f%06d.jpg -i $A $V -pass 2 -passlogfile .x264 -c:a aac -b:a 192k -shortest -movflags +faststart $O
rm -f .x264*; ls -la $O
