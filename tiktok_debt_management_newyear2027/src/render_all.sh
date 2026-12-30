#!/bin/bash
# full render in 3 parallel chunks, lossless concat, then mux with the master audio
cd "$(dirname "$0")"
mkdir -p out
N=1596
node render.js web/index.html 30 0 532 out/c0.mp4 > out/c0.log 2>&1 &
node render.js web/index.html 30 532 1064 out/c1.mp4 > out/c1.log 2>&1 &
node render.js web/index.html 30 1064 $N out/c2.mp4 > out/c2.log 2>&1 &
wait
printf "file 'c0.mp4'\nfile 'c1.mp4'\nfile 'c2.mp4'\n" > out/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i out/list.txt -c copy out/video.mp4
ffmpeg -y -loglevel error -i out/video.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart out/final.mp4
ffprobe -v error -show_entries stream=codec_name,nb_frames,width,height,r_frame_rate,sample_rate,channels -show_entries format=duration -of compact out/final.mp4
echo RENDER_DONE
