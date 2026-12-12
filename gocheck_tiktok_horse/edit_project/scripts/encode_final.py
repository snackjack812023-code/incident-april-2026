"""Delivery encode: 2-pass x264 from the lossless master + AAC from the final mix -> TikTok-ready MP4."""
import sys, subprocess
sys.path.insert(0, "scripts")
from timeline import TOTAL_FRAMES, OUT_FPS
SRC, OUT = "build/master_lossless.mkv", sys.argv[1] if len(sys.argv) > 1 else "build/final.mp4"
VBR = sys.argv[2] if len(sys.argv) > 2 else "15M"
dur = f"{TOTAL_FRAMES / OUT_FPS:.6f}"
v = ["-c:v", "libx264", "-preset", "slow", "-b:v", VBR, "-maxrate", "24M", "-bufsize", "30M", "-profile:v", "high", "-level:v", "4.2",
     "-pix_fmt", "yuv420p", "-g", "48", "-keyint_min", "24", "-bf", "2", "-x264-params", "aq-mode=3:deblock=-1,-1",
     "-passlogfile", "work/x264pass"]
tags = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-an", *v, "-pass", "1", *tags, "-f", "null", "/dev/null"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", "build/mix.wav", "-map", "0:v", "-map", "1:a", *v, "-pass", "2", *tags,
                "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart",
                "-metadata", "title=Gocheck mic test – sea wind & waves (horse beach)", "-t", dur, OUT], check=True)
print("delivery encode done ->", OUT)
