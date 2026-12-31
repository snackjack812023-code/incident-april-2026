#!/usr/bin/env python3
"""Pull frames from the final video and build the QC sheets (contact sheet, price check, lip sync strip, subtitles)."""
import json, subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont
B = os.path.dirname(os.path.abspath(__file__)) + '/'
VID = sys.argv[1] if len(sys.argv) > 1 else B + 'out/final.mp4'
FPS = 30
cues = json.load(open(B + 'vo/parts.json'))['cues']
contact = [0.6, 2.5, 3.6, 6.5, 8.0, 9.8, 12.5, 14.9, 15.6, 16.6, 18.2, 19.4, 20.4, 21.4, 22.9, 24.4, 25.7, 27.8, 30.5, 33.0, 35.0, 36.6, 38.5, 40.3, 41.5, 42.6, 45.0, 46.8, 47.6, 49.2, 50.8, 52.6]
price = [39.0, 40.3, 42.6]
lips = [round(2.0 + 0.1 * k, 2) for k in range(28)]          # line 2 (1.98-4.87 s)
subt = [round((c['t0'] + min(c['t1'], c['t0'] + 1.2)) / 2 + 0.2, 2) for c in cues]
frames = sorted(set(int(round(t * FPS)) for t in contact + price + lips + subt))
os.makedirs(B + 'out/qcf', exist_ok=True)
open(B + 'out/qcf/sel.txt', 'w').write("select='" + '+'.join(f'eq(n\\,{f})' for f in frames) + "'")
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', VID, '-filter_script:v', B + 'out/qcf/sel.txt', '-vsync', '0', B + 'out/qcf/x_%04d.png'], check=True)
files = sorted(f for f in os.listdir(B + 'out/qcf') if f.startswith('x_'))
assert len(files) == len(frames), (len(files), len(frames))
fmap = {fr: B + 'out/qcf/' + fn for fr, fn in zip(frames, files)}
get = lambda t: Image.open(fmap[int(round(t * FPS))]).convert('RGB')
F = ImageFont.truetype(B + 'web/fonts/Kanit-Medium.ttf', 22)


def sheet(ts_, cols, tw, name, crop=None, lab=None):
    ims = [get(t) for t in ts_]
    if crop: ims = [im.crop(crop) for im in ims]
    th = int(ims[0].height * tw / ims[0].width); rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (cols * tw, rows * (th + 30)), (14, 16, 22)); d = ImageDraw.Draw(S)
    for k, (t, im) in enumerate(zip(ts_, ims)):
        x, y = (k % cols) * tw, (k // cols) * (th + 30)
        S.paste(im.resize((tw, th)), (x, y + 30)); d.text((x + 6, y + 3), lab[k] if lab else f'{t:.1f}s', fill=(255, 214, 90), font=F)
    S.save(B + 'qc/' + name, quality=86); print(name, S.size)


sheet(contact, 8, 250, 'contact_sheet_32.jpg')
sheet(price, 3, 540, 'price_check_580_50_290.jpg', crop=(80, 600, 1000, 1420), lab=['39.0s ราคาปกติ 580 บาท', '40.3s ขีดฆ่า + ลด 50%', '42.6s ราคาพิเศษ 290 บาท'])
sheet(lips, 14, 140, 'lipsync_line2_2.0-4.7s.jpg', crop=(363, 770, 683, 1130))
sheet(subt, 3, 520, 'subtitles_33_cues.jpg', crop=(40, 1340, 1040, 1560), lab=[f"{c['t0']:.1f}s" for c in cues])
