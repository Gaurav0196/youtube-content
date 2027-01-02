#!/bin/bash
# Two-pass 1080p24 encode of .frames + final mix -> final/ep01_chhaya_sita_1080p.mp4 (~234 MB)
set -e; cd "$(dirname "$0")"; FF=../../tools/ffmpeg; O=final/ep01_chhaya_sita_1080p.mp4
V="-c:v libx264 -preset slow -tune animation -b:v 3600k -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709"
$FF -y -loglevel error -framerate 24 -i .frames/f%06d.jpg $V -pass 1 -passlogfile .x264 -an -f null /dev/null
$FF -y -loglevel error -framerate 24 -i .frames/f%06d.jpg -i audio/final_mix_el.m4a $V -pass 2 -passlogfile .x264 -c:a aac -b:a 192k -shortest -movflags +faststart $O
rm -f .x264*; ls -la $O
