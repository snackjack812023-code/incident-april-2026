#!/usr/bin/env python3
"""The new presenter must not change anything else: compare every frame outside the presenter scenes with the first version, and the audio of both files."""
import subprocess, sys, re, hashlib, os
B = os.path.dirname(os.path.abspath(__file__)) + '/'; old, new = B + 'out/final_v1.mp4', B + 'out/final.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', old, '-i', new, '-lavfi', f'psnr=stats_file={B}out/psnr.txt', '-f', 'null', '-'], check=True)
P = {}
for l in open(B + 'out/psnr.txt'):
    n = int(re.search(r'n:(\d+)', l)[1]) - 1; v = re.search(r'psnr_avg:(\S+)', l)[1]; P[n] = 99.0 if v == 'inf' else float(v)
man = [(0, 152), (343, 473), (883, 1024), (1330, 1596)]; rest = [n for n in P if not any(a <= n < b for a, b in man)]
aud = lambda f: hashlib.md5(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-map', '0:a', '-f', 's16le', '-'], capture_output=True).stdout).hexdigest()
r = sorted(rest, key=lambda n: P[n]); out = [f'frames in both files {len(P)}', f'frames outside the presenter scenes {len(rest)}: lowest similarity {P[r[0]]:.1f} dB at {r[0] / 30:.2f}s, median {sorted(P[n] for n in rest)[len(rest) // 2]:.1f} dB', 'audio identical: ' + str(aud(old) == aud(new))]
open(B + 'qc/same_as_v1.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
