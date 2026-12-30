import os
#!/usr/bin/env python3
"""QC measurements on the final mp4: frame-jump check vs shot cuts, safe-zone sweep sheets."""
import subprocess, re, sys, numpy as np, json
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.abspath(__file__)) + '/'
V = B + 'out/final.mp4'
F = ImageFont.truetype(B + 'web/fonts/Kanit-Bold.ttf', 22)
src = open(B + 'web/shots.js').read()
cuts = sorted(float(a) for a in re.findall(r'\{ a: ([\d.]+), b: [\d.]+, fn:', src))[1:]
# --- frame-jump check (gray 135x240) ---
w, h = 135, 240
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', V, '-vf', f'scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))          # d[i] = change from frame i to i+1
cutf = [round(c * 30) for c in cuts]
near_cut = lambda i: any(abs((i + 1) - cf) <= 1 for cf in cutf)
order = np.argsort(-d)
lines = [f'frames {len(fr)}  shots {len(cuts) + 1}  median change {np.median(d):.2f}  p99 {np.percentile(d, 99):.2f}']
lines.append('largest 15 frame-to-frame changes (gray level 0-255, mean abs):')
for i in order[:15]:
    lines.append(f'  {i:4d}->{i + 1:4d}  t={(i + 1) / 30:6.2f}s  change {d[i]:5.1f}  {"at shot cut" if near_cut(i) else "inside shot"}')
inside = [i for i in range(len(d)) if not near_cut(i)]
mi = max(inside, key=lambda i: d[i])
lines.append(f'largest change inside a shot: {mi}->{mi + 1} t={(mi + 1) / 30:.2f}s change {d[mi]:.1f}')
still = [i for i in range(len(d)) if d[i] < 0.05]
lines.append(f'frames with almost no change (<0.05): {len(still)}')
open(B + 'qc/frame_check.txt', 'w').write('\n'.join(lines) + '\n'); print('\n'.join(lines))
# --- safe-zone sweep every 0.5 s ---
W, H = 1080, 1920; sc = 0.16; tw, th = int(W * sc), int(H * sc)
for part, (a, b) in enumerate([(0.0, 27.0), (27.0, 53.5)]):
    ts = np.arange(a, b, 0.5); cols = 10; rows = int(np.ceil(len(ts) / cols))
    S = Image.new('RGB', (cols * tw, rows * (th + 26)), (16, 16, 20)); dd = ImageDraw.Draw(S)
    for k, t in enumerate(ts):
        fi = min(int(round(t * 30)), len(fr) - 1)
        rawf = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{fi / 30 + 0.001:.3f}', '-i', V, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        im = Image.frombytes('RGB', (W, H), rawf).convert('RGBA')
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); o = ImageDraw.Draw(ov)
        red = (255, 40, 60, 80)
        o.rectangle([0, 0, W, 160], fill=red); o.rectangle([960, 640, W, 1520], fill=red); o.rectangle([0, 1520, W, H], fill=red)
        o.rectangle([90, 1300, 930, 1500], outline=(80, 255, 160, 255), width=8)
        im = Image.alpha_composite(im, ov).convert('RGB').resize((tw, th))
        x, y = (k % cols) * tw, (k // cols) * (th + 26)
        S.paste(im, (x, y + 26)); dd.text((x + 4, y + 1), f'{t:.1f}s', fill=(255, 214, 90), font=F)
    S.save(B + f'qc/safezone_sweep_{int(a):02d}-{int(b) - 1:02d}s.jpg', quality=85)
print('sweeps ok')
