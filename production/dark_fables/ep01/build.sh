#!/bin/bash
# ep01/build.sh <work dir> : renders styles A and C at 60 fps in parts, adds the sound
set -e; cd "$(dirname "$0")/.."; W=$1; O=../../videos/dark_fables_ep01; mkdir -p $O
for s in A C; do for r in "0 0 33" "1 33 50" "2 50 66.69"; do set -- $r; [ -n "$PARTS" ] && [[ "$PARTS" != *$1* ]] && continue; node render_ep01.js $s $W/ep_${s}_$1.mp4 60 $2 $3 & done; done; wait
ffmpeg -v error -y -i ep01/mix.wav -af "loudnorm=I=-14.5:TP=-1.5:LRA=8" -ar 48000 $W/ep_mix.wav
for x in A:style_1_midnight_outline C:style_3_shadow_tale; do s=${x%%:*}; printf "file ep_${s}_0.mp4\nfile ep_${s}_1.mp4\nfile ep_${s}_2.mp4\n" > $W/l_$s.txt
ffmpeg -v error -y -f concat -i $W/l_$s.txt -i $W/ep_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $O/ep01_the_owls_door_${x#*:}.mp4; done; echo done
