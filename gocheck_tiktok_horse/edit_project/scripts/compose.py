"""Clip 2 compositor: graded source frames -> 1080x1920 with dynamic camera (camera.py) + mic magnifier inset
-> overlay (motion graphics / subtitles) -> lossless master (.mkv) or preview JPEGs."""
import sys, json, math, subprocess, time, numpy as np, cv2
sys.path.insert(0, "scripts")
from timeline import SEGS, TOTAL_FRAMES, OUT_FPS, SRC_FPS, out_to_src
from grade import Grader
from camera import affine

# the phone saved the selfie MIRRORED (logo on the mic reads backwards) -> hflip on decode fixes the product branding
SRC = "/root/.claude/uploads/c392ecdc-0f6d-5e2a-84d5-553067c91d94/4ed709a0-lv_0_20261212180710.mp4"
OUT = sys.argv[1] if len(sys.argv) > 1 else "build/master_lossless.mkv"
FR = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 and "," not in sys.argv[2] else (0, TOTAL_FRAMES)
FRAMES = [int(x) for x in sys.argv[2].split(",") if x] if len(sys.argv) > 2 and "," in sys.argv[2] else list(range(*FR))
MODE = sys.argv[4] if len(sys.argv) > 4 else "encode"          # encode | preview | bg (no overlay)
W, H, SW, SH = 1080, 1920, 720, 1280
EV = json.load(open("build/events.json"))
MAG = {int(k): v for k, v in json.load(open("build/mag.json")).items()}
cv2.setNumThreads(4)

# ---------------------------------------------------------------- decode + grade source
t0 = time.time()
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-an", "-vf",
                      "scale=in_color_matrix=bt709:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int,hflip,format=rgb24",
                      "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
src = np.frombuffer(raw, np.uint8).reshape(-1, SH, SW, 3)
NSRC = len(src)
grader = Grader("H")
def src_index(t):
    s, st = out_to_src(t); return min(NSRC - 1, int(math.floor(st * SRC_FPS + 1e-6)))
needed = {src_index(i / OUT_FPS) for i in FRAMES}
graded = {k: (grader(src[k]) * 255 + 0.5).astype(np.uint8) for k in sorted(needed)}
print(f"decoded {NSRC} frames, graded {len(graded)} in {time.time() - t0:.1f}s", flush=True)

# ---------------------------------------------------------------- finishing
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIGN = (1 - 0.14 * np.clip(r, 0, 1) ** 2.4)[..., None].astype(np.float32)
CUT_FRAMES = {s["out_f0"] for s in SEGS}

def render_base(i):
    t = i / OUT_FPS
    k = src_index(t); fr = graded[k]
    M, z = affine(t, EV)
    Mp, _ = affine(t - 0.5 / OUT_FPS, EV); Mn, _ = affine(t + 0.5 / OUT_FPS, EV)
    motion = np.abs(Mn - Mp).max()                      # px of virtual-camera motion across one frame
    if motion > 1.2 and i not in CUT_FRAMES:            # shutter blur for fast camera moves (180-degree shutter)
        n = int(min(7, 2 + motion // 2))
        acc = np.zeros((H, W, 3), np.float32)
        for j in range(n):
            Mj, _ = affine(t + (j / (n - 1) - 0.5) * 0.5 / OUT_FPS, EV)
            acc += cv2.warpAffine(fr, Mj, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT_101)
        img = acc / n
    else:
        img = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    blur = cv2.GaussianBlur(img, (0, 0), 1.15)
    img = (img + 0.45 * (img - blur)) * VIGN            # gentle unsharp after the 1.5x upscale + soft vignette
    if i in MAG: img = inset(img, MAG[i])
    return img

def inset(img, m):
    """circular magnifier: a zoomed view of the same graded frame, centred on the tracked mic"""
    R, Z = m["r"], m["z"]
    if R < 2: return img
    cx, cy = m["cx"], m["cy"]; fr = graded[m["k"]]
    x0, x1 = max(0, int(cx - R - 3)), min(W, int(cx + R + 4)); y0, y1 = max(0, int(cy - R - 3)), min(H, int(cy + R + 4))
    A = np.float32([[Z, 0, cx - Z * m["mx"] - x0], [0, Z, cy - Z * m["my"] - y0]])
    patch = cv2.warpAffine(fr, A, (x1 - x0, y1 - y0), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101).astype(np.float32)
    patch = patch + 0.55 * (patch - cv2.GaussianBlur(patch, (0, 0), 1.8))
    py_, px_ = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    a = np.clip(R - np.sqrt((px_ - cx) ** 2 + (py_ - cy) ** 2) + 0.5, 0, 1)[..., None]
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + patch * a
    return img

def overlay(i, img):
    ov = cv2.imread(f"build/overlay/ov_{i:05d}.png", cv2.IMREAD_UNCHANGED)
    a = ov[..., 3:4].astype(np.float32) / 255.0
    return img * (1 - a) + ov[..., 2::-1].astype(np.float32) * a

# ---------------------------------------------------------------- output
if MODE in ("preview", "bg"):
    for i in FRAMES:
        img = render_base(i)
        if MODE == "preview": img = overlay(i, img)
        cv2.imwrite(f"{OUT}_{i:05d}.jpg", cv2.cvtColor(np.clip(img + 0.5, 0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
    sys.exit(0)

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
