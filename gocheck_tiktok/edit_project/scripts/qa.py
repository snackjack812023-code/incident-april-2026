"""QA of a rendered MP4: specs, frame count, A/V alignment, protected-audio fidelity, loudness, contact sheet."""
import sys, json, subprocess, numpy as np, cv2, soundfile as sf
sys.path.insert(0, "scripts")
from timeline import SEGS, TOTAL_FRAMES, OUT_FPS, SR

MP4 = sys.argv[1]
SHEET = sys.argv[2] if len(sys.argv) > 2 else "work/qa_contact.jpg"

# ---------------------------------------------------------------- container / stream specs
pr = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", MP4],
                               capture_output=True, check=True, text=True).stdout)
for s in pr["streams"]:
    keys = ["codec_type", "codec_name", "profile", "level", "pix_fmt", "color_range", "color_space", "color_transfer",
            "color_primaries", "width", "height", "r_frame_rate", "avg_frame_rate", "nb_frames", "start_time", "duration",
            "bit_rate", "sample_rate", "channels"]
    print({k: s.get(k) for k in keys if k in s})
f = pr["format"]
print({k: f.get(k) for k in ["format_name", "duration", "size", "bit_rate"]})

# ---------------------------------------------------------------- frames
cap = cv2.VideoCapture(MP4)
n, luma, frames = 0, [], {}
want = [0, 3, 30, 60, 95, 120, 155, 158, 210, 300, 362, 366, 372, 452, 560, 580, 582, 620, 666, 700, 744, 760, 800, 845, 860, 900, 960, 1011]
while True:
    ok, fr = cap.read()
    if not ok: break
    luma.append(float(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).mean()))
    if n in want: frames[n] = fr
    n += 1
print(f"decoded frames: {n} (expected {TOTAL_FRAMES})")
luma = np.array(luma)
d = np.abs(np.diff(luma))
print("largest frame-to-frame luma jumps (frame, t, delta):",
      [(int(i + 1), round((i + 1) / OUT_FPS, 2), round(float(d[i]), 1)) for i in np.argsort(d)[::-1][:8]])
print(f"luma min/mean/max: {luma.min():.1f} / {luma.mean():.1f} / {luma.max():.1f}")

cols, tw, th = 7, 216, 384
rows = (len(want) + cols - 1) // cols
sheet = np.full((rows * (th + 26), cols * tw, 3), 18, np.uint8)
for j, k in enumerate(want):
    if k not in frames: continue
    r, c = divmod(j, cols)
    sheet[r * (th + 26) + 26: r * (th + 26) + 26 + th, c * tw:(c + 1) * tw] = cv2.resize(frames[k], (tw, th), interpolation=cv2.INTER_AREA)
    cv2.putText(sheet, f"f{k}  {k / OUT_FPS:.2f}s", (c * tw + 6, r * (th + 26) + 19), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
cv2.imwrite(SHEET, sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
print("contact sheet ->", SHEET)

# ---------------------------------------------------------------- audio: alignment + fidelity
dec = subprocess.run(["ffmpeg", "-v", "error", "-i", MP4, "-map", "0:a", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                     capture_output=True, check=True).stdout
fin = np.frombuffer(dec, np.float32).reshape(-1, 2).astype(np.float64)
mix, _ = sf.read("build/mix.wav", dtype="float64")
print(f"audio samples: final {len(fin)} ({len(fin) / SR:.4f}s)  mix {len(mix)} ({len(mix) / SR:.4f}s)")

a, b = fin[:SR * 12].mean(1), mix[:SR * 12].mean(1)
L = 2000
xc = [np.dot(a[L + k: len(a) - L + k], b[L: len(b) - L]) for k in range(-L, L + 1)]
lag = int(np.argmax(xc)) - L
print(f"A/V alignment: final audio vs timeline mix lag = {lag} samples ({lag / SR * 1000:.2f} ms)")

def snr(x, y):
    e = x - y
    return 10 * np.log10(np.sum(y ** 2) / max(np.sum(e ** 2), 1e-20))

m = min(len(fin), len(mix))
print(f"whole-file SNR vs mix (AAC only): {snr(fin[:m], mix[:m]):.1f} dB")
orig, _ = sf.read("work/orig_f32.wav", dtype="float64")
g = 10 ** (json.load(open("build/audio_info.json"))["master_gain_db"] / 20)
print(f"static master gain on the whole programme: {20 * np.log10(g):+.2f} dB (reference = original x gain)")
for s in SEGS:
    if not s["protected"]: continue
    o0, o1 = int(round(s["out_t0"] * SR)), int(round(s["out_t1"] * SR))
    s0 = int(round(s["src_in"] * SR))
    pad = int(0.035 * SR)                           # skip the 30 ms equal-power crossfades at the seams
    x = fin[o0 + pad: o1 - pad]
    y = orig[s0 + pad: s0 + pad + len(x)] * g
    lv = lambda z: 20 * np.log10(np.sqrt(np.mean(z ** 2)) + 1e-20)
    lsq = np.sum(x * y) / np.sum(y * y)
    print(f"  {s['name']:8s} out {s['out_t0']:6.3f}-{s['out_t1']:6.3f}  src {s['src_in']:6.3f}  "
          f"SNR vs original {snr(x, y):5.1f} dB  codec gain drift {20 * np.log10(lsq):+.3f} dB  level {lv(x):6.2f} / {lv(y):6.2f} dBFS")

lo = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", MP4, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
summ = lo[lo.rfind("Summary:"):]
print("loudness:", " | ".join(l.strip() for l in summ.splitlines() if any(k in l for k in ["I:", "LRA:", "Peak:"])))
