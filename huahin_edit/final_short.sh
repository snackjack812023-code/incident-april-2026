#!/bin/bash
# Mix score + real ambience, loudness-normalise (-14 LUFS / -1.5 dBTP), 2-pass H.264 export.
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-HuaHin_Cinematic_Travel_Final.mp4}"
# 1) mix
ffmpeg -v error -y -i music_short.wav -f f32le -ar 48000 -ac 2 -i amb_short.f32 -filter_complex \
 "[0:a]volume=-2dB[m];[1:a]afade=t=in:st=0:d=0.8,afade=t=out:st=54:d=4,volume=1.0[a];\
  [m][a]amix=inputs=2:normalize=0:duration=first,atrim=0:58[mix]" -map "[mix]" -c:a pcm_f32le mix_raw_s.wav
# 2) loudness: measure, then apply linear normalisation
J=$(ffmpeg -hide_banner -i mix_raw_s.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
MI=$(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
read II TP LRA TH OFF <<< "$MI"
ffmpeg -v error -y -i mix_raw_s.wav -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$II:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF:linear=true,aresample=48000" -c:a pcm_s16le mix_s.wav
# 3) 2-pass H.264 18 Mb/s (max 20)
V="-c:v libx264 -preset slow -profile:v high -level 4.2 -b:v 18M -maxrate 20M -bufsize 36M -pix_fmt yuv420p -r 30 -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709"
ffmpeg -v error -y -i master_short.mp4 $V -pass 1 -passlogfile x264log_s -an -f mp4 /dev/null
ffmpeg -v error -y -i master_short.mp4 -i mix_s.wav -map 0:v -map 1:a $V -pass 2 -passlogfile x264log_s \
  -c:a aac -b:a 320k -ar 48000 -t 58 -movflags +faststart -metadata title="HUA HIN - A LITTLE ESCAPE" "$OUT"
echo "exported $OUT"
