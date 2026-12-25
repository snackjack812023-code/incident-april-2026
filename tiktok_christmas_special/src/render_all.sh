#!/bin/bash
# full render in 3 parallel chunks, then lossless concat
cd "$(dirname "$0")"
mkdir -p out
N=1740
node render.js web/index.html 30 0 580 out/c0.mp4 > out/c0.log 2>&1 &
node render.js web/index.html 30 580 1160 out/c1.mp4 > out/c1.log 2>&1 &
node render.js web/index.html 30 1160 $N out/c2.mp4 > out/c2.log 2>&1 &
wait
printf "file 'c0.mp4'\nfile 'c1.mp4'\nfile 'c2.mp4'\n" > out/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/list.txt -c copy out/video.mp4
ffprobe -v error -show_entries stream=nb_frames,width,height,r_frame_rate -of csv=p=0 out/video.mp4
echo RENDER_DONE
