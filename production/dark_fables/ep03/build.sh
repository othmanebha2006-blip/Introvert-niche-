#!/bin/bash
# ep03/build.sh <work dir> : renders styles A and C at 60 fps in parts, adds the sound
set -e; cd "$(dirname "$0")/.."; W=$1; O=../../videos/dark_fables_ep03; mkdir -p $O
for s in A C; do for r in "0 0 28" "1 28 56" "2 56 83.91"; do set -- $r; [ -n "$PARTS" ] && [[ "$PARTS" != *$1* ]] && continue; node render_ep03.js $s $W/e3_${s}_$1.mp4 60 $2 $3 & done; done; wait
cp ep03/mix.wav $W/e3_mix.wav  # no loudness processing: the voice must stay as recorded, only louder
for x in A:style_1_midnight_outline C:style_3_shadow_tale; do s=${x%%:*}; printf "file e3_${s}_0.mp4\nfile e3_${s}_1.mp4\nfile e3_${s}_2.mp4\n" > $W/l_$s.txt
ffmpeg -v error -y -f concat -i $W/l_$s.txt -i $W/e3_mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart $O/ep03_the_snake_${x#*:}.mp4; done; echo done
