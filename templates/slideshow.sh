#!/bin/bash
# Usage: slideshow.sh <slides dir> <out.mp4> <music.wav>  — carousel slides (1080x1350) -> 1080x1920 reel, 2.4s each, crossfade + slow zoom
set -e
D=$1; OUT=$2; MUS=$3; SEC=2.4; XF=0.35
n=$(ls $D/slide*.jpg | wc -l)
inputs=""; filt=""
for i in $(seq 1 $n); do
  inputs="$inputs -loop 1 -framerate 30 -t $(echo "$SEC+$XF" | bc) -i $D/slide$i.jpg"
  j=$((i-1))
  filt="$filt[$j]scale=1080:1350,zoompan=z='min(1+0.0009*on,1.06)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1350:fps=30,pad=1080:1920:0:285:color=0xEEF3F9,setsar=1[v$j];"
done
prev="v0"; off=0
for i in $(seq 1 $((n-1))); do
  off=$(echo "$off+$SEC" | bc)
  filt="$filt[$prev][v$i]xfade=transition=slideleft:duration=$XF:offset=$off[x$i];"; prev="x$i"
done
total=$(echo "$SEC*$n+$XF" | bc)
ffmpeg -y -loglevel error $inputs -i $MUS -filter_complex "${filt%;}" -map "[$prev]" -map $n:a -t $total -c:v libx264 -pix_fmt yuv420p -crf 20 -af "afade=t=out:st=$(echo "$total-1.5" | bc):d=1.5,loudnorm=I=-14:TP=-1.0:LRA=9" -ar 48000 -c:a aac -b:a 192k -movflags +faststart $OUT
echo "$OUT $total s"
