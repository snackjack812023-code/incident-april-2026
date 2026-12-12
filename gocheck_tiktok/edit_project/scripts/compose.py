"""Compose final video: graded source frames -> 1080x1920 with dynamic camera -> overlay -> x264 (+ audio)."""
import sys, json, math, subprocess, time, numpy as np, cv2
sys.path.insert(0, "scripts")
from timeline import SEGS, TOTAL_FRAMES, OUT_FPS, SRC_FPS, out_to_src, seg
from grade import Grader

# the phone saved the selfie MIRRORED (logo on the mic reads backwards) -> hflip on decode fixes the product branding
SRC = "/root/.claude/uploads/c392ecdc-0f6d-5e2a-84d5-553067c91d94/c22e0512-lv_0_20261212160935.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 else "build/final.mp4"
FR = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, TOTAL_FRAMES)
PREVIEW = len(sys.argv) > 4 and sys.argv[4] == "preview"
W, H, SW, SH = 1080, 1920, 720, 1280
EV = json.load(open("build/events.json"))
cv2.setNumThreads(4)

# ---------------------------------------------------------------- decode + grade source
t0 = time.time()
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-an", "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int,hflip,format=rgb24",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
src = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
NSRC = len(src)
grader = Grader("B")
needed = set()
for i in range(*FR):
    s, st = out_to_src(i / OUT_FPS); needed.add(min(NSRC - 1, int(math.floor(st * SRC_FPS + 1e-6))))
graded = {k: (grader(src[k]) * 255 + 0.5).astype(np.uint8) for k in sorted(needed)}
print(f"decoded {NSRC} frames, graded {len(graded)} in {time.time() - t0:.1f}s", flush=True)

# ---------------------------------------------------------------- camera
clamp = lambda x, a=0.0, b=1.0: min(b, max(a, x))
prog = lambda t, a, b: clamp((t - a) / (b - a))
eoc = lambda p: 1 - (1 - p) ** 3
eic = lambda p: p ** 3
eios = lambda p: -(math.cos(math.pi * p) - 1) / 2
lerp = lambda a, b, p: a + (b - a) * p
def bump(t, t0, up=0.12, hold=0.55, down=0.35):
    if t < t0: return 0.0
    if t < t0 + up: return eoc((t - t0) / up)
    if t < t0 + up + hold: return 1.0
    return 1 - eios(prog(t, t0 + up + hold, t0 + up + hold + down))

T_H2, T_TEST, T_CMP = seg("hook2")["out_t0"], seg("test")["out_t0"], seg("cmpOff1")["out_t0"]
T_C1, T_C2, T_C3, T_END = seg("close1")["out_t0"], seg("close2")["out_t0"], seg("close3")["out_t0"], seg("close3")["out_t1"]
NC, Q0 = EV["ncSwitch"], EV["question"][0]
FACE = (540.0, 840.0)

def cam(t):
    """returns zoom, anchor(x,y) in output px, shake amplitude (px)"""
    ax, ay = FACE; shake = 0.0
    if t < T_H2:                                   # hook 1: slam reveal + slow push
        z = lerp(1.22, 1.045, eoc(prog(t, -0.05, 0.42))) + 0.055 * eios(prog(t, 0.42, T_H2))
        shake = 9 * (1 - prog(t, 0.0, 0.32))
    elif t < T_TEST:                               # hook 2: jump-cut punch then push
        z = lerp(1.18, 1.11, eoc(prog(t, T_H2, T_H2 + 0.24))) + 0.05 * prog(t, T_H2 + 0.24, T_TEST)
        shake = 4 * (1 - prog(t, T_H2, T_H2 + 0.18))
    elif t < T_CMP:                                # protected test section (visual only)
        if t < NC:
            z = lerp(1.16, 1.035, eoc(prog(t, T_TEST, T_TEST + 0.45))) + 0.035 * prog(t, T_TEST + 0.45, NC - 0.15)
            z += 0.10 * eic(prog(t, NC - 0.14, NC))                       # punch into the switch
            z += 0.05 * bump(t, EV["slip1"])
        else:
            z = lerp(1.17, 1.05, eoc(prog(t, NC, NC + 0.55))) + 0.035 * prog(t, NC + 0.55, Q0)
            z += 0.05 * bump(t, EV["slip2"])
            z += 0.11 * eios(prog(t, Q0, Q0 + 0.55))                      # push in on "เป็นยังไงกันบ้างครับ"
            shake = 5 * (1 - prog(t, NC, NC + 0.2)) if t < NC + 0.2 else 0
    elif t < T_C1:                                 # comparison montage: snap-in per clip
        c = [c for c in EV["cmpClips"] if c[0] - 1e-6 <= t][-1]
        z = lerp(1.14, 1.04, eoc(prog(t, c[0], c[0] + 0.22))) + 0.025 * prog(t, c[0] + 0.22, c[1])
        shake = 6 * (1 - prog(t, c[0], c[0] + 0.16))
    elif t < T_C2:                                 # closing 1
        z = lerp(1.10, 1.025, eoc(prog(t, T_C1, T_C1 + 0.4))) + 0.045 * prog(t, T_C1 + 0.4, T_C2)
    elif t < T_C3:                                 # closing 2: "ผมแนะนำตัวนี้" -> push toward the mic
        ax, ay = 580.0, 1430.0                     # mic position after the horizontal flip
        z = lerp(1.04, 1.17, eoc(prog(t, T_C2, T_C2 + 0.38))) + 0.02 * prog(t, T_C2 + 0.38, T_C3)
    else:                                          # closing 3 + CTA hold
        z = lerp(1.12, 1.035, eoc(prog(t, T_C3, T_C3 + 0.5))) + 0.05 * eios(prog(t, T_C3 + 0.5, T_END))
    return z, ax, ay, shake

def shake_xy(t, amp):
    return (amp * (math.sin(2 * math.pi * 13.0 * t + 0.3) * 0.7 + math.sin(2 * math.pi * 21.0 * t + 1.7) * 0.3),
            amp * (math.sin(2 * math.pi * 11.0 * t + 2.1) * 0.7 + math.sin(2 * math.pi * 17.0 * t + 0.4) * 0.3))

BASE = W / SW   # 1.5
def affine(t):
    z, ax, ay, amp = cam(t)
    amp = min(amp, max(0.0, (z - 1.0) * 540 * 0.85))
    dx, dy = shake_xy(t, amp)
    s = BASE * z
    return np.array([[s, 0, ax - z * ax + dx], [0, s, ay - z * ay + dy]], np.float32), z

# ---------------------------------------------------------------- finishing
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIGN = (1 - 0.16 * np.clip(r, 0, 1) ** 2.4)[..., None].astype(np.float32)

def render_base(i):
    t = i / OUT_FPS
    s, st = out_to_src(t)
    k = min(NSRC - 1, int(math.floor(st * SRC_FPS + 1e-6)))
    fr = graded[k]
    M, z = affine(t)
    Mp, _ = affine(t - 0.5 / OUT_FPS); Mn, _ = affine(t + 0.5 / OUT_FPS)
    motion = np.abs(Mn - Mp).max()                      # px of motion across one frame (approx)
    if motion > 1.2 and i not in CUT_FRAMES:            # shutter blur for fast camera moves
        n = int(min(7, 2 + motion // 2))
        acc = np.zeros((H, W, 3), np.float32)
        for j in range(n):
            tj = t + (j / (n - 1) - 0.5) * 0.5 / OUT_FPS
            Mj, _ = affine(tj)
            acc += cv2.warpAffine(fr, Mj, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        img = acc / n
    else:
        img = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    blur = cv2.GaussianBlur(img, (0, 0), 1.15)
    img = img + 0.42 * (img - blur)                     # gentle unsharp after the 1.5x upscale
    return img * VIGN

CUT_FRAMES = {s["out_f0"] for s in SEGS}

def overlay(i, img):
    ov = cv2.imread(f"build/overlay/ov_{i:05d}.png", cv2.IMREAD_UNCHANGED)
    a = ov[..., 3:4].astype(np.float32) / 255.0
    rgb = ov[..., 2::-1].astype(np.float32)
    return img * (1 - a) + rgb * a

# ---------------------------------------------------------------- encode
if PREVIEW:
    for i in range(*FR):
        out = np.clip(overlay(i, render_base(i)), 0, 255).astype(np.uint8)
        cv2.imwrite(f"{OUT}_{i:05d}.jpg", cv2.cvtColor(out, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    sys.exit(0)

dur = (FR[1] - FR[0]) / OUT_FPS
cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(OUT_FPS), "-i", "-",
       "-ss", f"{FR[0] / OUT_FPS:.6f}", "-t", f"{dur:.6f}", "-i", "build/mix.wav",
       "-map", "0:v", "-map", "1:a",
       "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
       "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-maxrate", "28M", "-bufsize", "40M", "-profile:v", "high", "-level:v", "4.2",
       "-g", "60", "-keyint_min", "30", "-bf", "2", "-x264-params", "aq-mode=3:deblock=-1,-1",
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
       "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2",
       "-movflags", "+faststart", "-metadata", "title=Gocheck mic test – sea wind & waves", "-t", f"{dur:.6f}", OUT]
if OUT.endswith(".mkv"):   # lossless master (video only) for the 2-pass delivery encode
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-framerate", str(OUT_FPS), "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p",
           "-c:v", "libx264", "-preset", "veryfast", "-qp", "0",
           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", OUT]
enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
t1 = time.time()
for i in range(*FR):
    out = np.clip(overlay(i, render_base(i)) + 0.5, 0, 255).astype(np.uint8)
    enc.stdin.write(out.tobytes())
    if (i - FR[0]) % 100 == 0: print(f"frame {i}/{FR[1]}  {(time.time() - t1) / max(1, i - FR[0] + 1) * 1000:.0f} ms/frame", flush=True)
enc.stdin.close(); enc.wait()
print("encode done", enc.returncode, f"{time.time() - t1:.1f}s")
