"""ครั้งแรกของโลกใบนี้ – comedy mock-documentary edit (20 s, 1080x1920, 30 fps)."""
import json, math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = "/root/.claude/uploads/b3f5dbb2-e6b7-56e6-86cc-159730f5e734/5f44e1e3-lv_0_20261214200120.mp4"
SW, SH, W, H, FPS, TOTAL = 720, 1280, 1080, 1920, 30, 20.0
FB = "fonts/Kanit-Bold.ttf"; FXB = "fonts/Kanit-ExtraBold.ttf"; FL = "fonts/Kanit-Light.ttf"


def load(args, n=None):
    p = subprocess.run(["ffmpeg", "-v", "error"] + args + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, SH, SW, 3)


print("decoding…", flush=True)
BASE = load(["-i", SRC, "-t", "19.5", "-vf", "hqdn3d=1.5:1.5:3:3"])                      # 30 fps
SLOW = load(["-ss", "0", "-t", "2.2", "-i", SRC, "-vf",
             "hqdn3d=1.5:1.5:3:3,minterpolate=fps=90:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"])  # 90 fps
print(len(BASE), len(SLOW), flush=True)

tr = json.load(open("track.json"))
tx = np.array([p[0] if p else np.nan for p in tr]); ty = np.array([p[1] if p else np.nan for p in tr])
for a in (tx, ty):
    m = np.isnan(a); a[m] = np.interp(np.flatnonzero(m), np.flatnonzero(~m), a[~m])
k = np.ones(15) / 15
tx = np.convolve(np.pad(tx, 7, mode="edge"), k, "valid"); ty = np.convolve(np.pad(ty, 7, mode="edge"), k, "valid")


def track(t):
    i = min(max(t * 30, 0), len(tx) - 1)
    return float(np.interp(i, np.arange(len(tx)), tx)), float(np.interp(i, np.arange(len(ty)), ty))


def src_img(t, slow=False):
    if slow:
        i = min(max(int(round(t * 90)), 0), len(SLOW) - 1); return SLOW[i]
    f = min(max(t * 30, 0), len(BASE) - 1.001); i = int(f); w = f - i
    a = BASE[i].astype(np.float32)
    return a if w < 0.05 else a * (1 - w) + BASE[i + 1].astype(np.float32) * w


def crop(img, z, cx, cy, dx=0, dy=0):
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)) if img.dtype != np.uint8 else Image.fromarray(img)
    bw = SW / z; bh = bw * 16 / 9
    x0 = min(max(cx * SW - bw / 2 + dx, 0), SW - bw); y0 = min(max(cy * SH - bh / 2 + dy, 0), SH - bh)
    return np.asarray(im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh)), np.float32)


def ease(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)


def ease_out(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3


# ---------------- grades ----------------
def grade(f, kind):
    Y = (f @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
    if kind == "epic":   # moody documentary: contrast, teal shadows, warm highlights, slightly desaturated
        f = Y + (f - Y) * 0.85
        f = (f - 128) * 1.18 + 118
        y = np.clip(Y / 255, 0, 1)
        f += (1 - y) * np.array([-10, 2, 12], np.float32) + y * np.array([10, 4, -8], np.float32)
    elif kind == "natural":
        f = Y + (f - Y) * 1.05
        f = (f - 128) * 1.04 + 130
    elif kind == "freeze":
        f = Y + (f - Y) * 0.55
        f = (f - 128) * 1.1 + 126 + np.array([6, 3, -4], np.float32)
    return f


yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
RR = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
VIG = (1 - 0.35 * np.clip((RR - 0.4) / 0.6, 0, 1) ** 1.5)[..., None]
VIG_F = (1 - 0.6 * np.clip((RR - 0.3) / 0.7, 0, 1) ** 1.3)[..., None]


# ---------------- text ----------------
def text_layer(txt, font, size, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), shadow=0.55, track=0):
    f = ImageFont.truetype(font, size)
    bb = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), txt, font=f, stroke_width=stroke, language="th")
    w, h = bb[2] - bb[0] + 80, bb[3] - bb[1] + 80
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((40 - bb[0], 40 - bb[1]), txt, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=stroke_fill + (255,), language="th")
    a = np.asarray(im, np.float32) / 255
    if shadow:
        sh = np.asarray(im.split()[3].filter(ImageFilter.GaussianBlur(10)), np.float32) / 255 * shadow
        alpha = a[..., 3] + sh * (1 - a[..., 3])
        rgb = a[..., :3] * a[..., 3:4] / np.maximum(alpha[..., None], 1e-6) * 255
        return np.dstack([rgb, alpha])
    return np.dstack([a[..., :3] * 255, a[..., 3]])


def paste(frame, layer, cx, cy, alpha=1.0, scale=1.0, rot=0.0):
    if alpha <= 0.003:
        return frame
    L = layer
    if scale != 1.0 or rot:
        im = Image.fromarray(np.dstack([L[..., :3], L[..., 3:] * 255]).astype(np.uint8), "RGBA")
        if scale != 1.0:
            im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
        if rot:
            im = im.rotate(rot, Image.BICUBIC, expand=True)
        a = np.asarray(im, np.float32); L = np.dstack([a[..., :3], a[..., 3] / 255])
    h, w = L.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return frame
    sub = L[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub[..., 3:4] * alpha
    frame[ya:yb, xa:xb] = frame[ya:yb, xa:xb] * (1 - al) + sub[..., :3] * al
    return frame


DOC = dict(font=FL, size=74, shadow=0.8)
CAP = {
    "c1a": text_layer("ครั้งแรก...", **DOC),
    "c1b": text_layer("ของโลกใบนี้", **DOC),
    "c2a": text_layer("ภารกิจดำดิ่ง...", **DOC),
    "c2b": text_layer("สู่ใต้ทะเลลึก", **DOC),
    "c3a": text_layer("การดำน้ำ...", **DOC),
    "c3b": text_layer("ในน้ำตื้น!", FXB, 128, stroke=9, shadow=0.6),
    "c4": text_layer("ขอดูอีกครั้ง", **DOC),
    "replay": text_layer("REPLAY", FB, 54, shadow=0.6),
    "c5a": text_layer("National Geographic", FB, 76, stroke=6, shadow=0.6),
    "c5b": text_layer("ยังต้องขอสัมภาษณ์", FXB, 104, stroke=8, shadow=0.6),
}


def doc_caption(frame, key, t, t0, t1, y=1470):
    """documentary caption: soft fade + 14 px rise, fade out."""
    if not (t0 <= t <= t1):
        return frame
    a = ease((t - t0) / 0.35) * ease((t1 - t) / 0.3)
    return paste(frame, CAP[key], W / 2, y + 14 * (1 - ease_out((t - t0) / 0.5)), a)


def pop_caption(frame, key, t, t0, t1, y, rot=-3.0):
    """meme pop: overshoot scale 0.4 -> 1.15 -> 1.0, slight tilt."""
    if not (t0 <= t <= t1):
        return frame
    u = (t - t0) / 0.28
    s = 0.4 + 0.75 * ease_out(u) if u < 1 else 1.15 - 0.15 * ease((t - t0 - 0.28) / 0.15)
    a = ease(u * 2) * ease((t1 - t) / 0.2)
    return paste(frame, CAP[key], W / 2, y, a, s, rot)


def letterbox(frame, amount):
    """cinematic bars (parody 'epic documentary' framing)."""
    b = int(250 * amount)
    if b > 0:
        frame[:b] = 0; frame[H - b:] = 0
    return frame


def triangles(frame, cx, cy, size, direction=-1, alpha=1.0, n=2, color=(255, 255, 255)):
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for i in range(n):
        ox = cx + direction * i * size * 0.9 - (n - 1) * direction * size * 0.45
        pts = [(ox - direction * size / 2, cy), (ox + direction * size / 2, cy - size / 2), (ox + direction * size / 2, cy + size / 2)]
        d.polygon(pts, fill=255)
    a = np.asarray(im, np.float32)[..., None] / 255 * alpha
    return frame * (1 - a) + np.array(color, np.float32) * a


def vhs(frame, t, strength):
    out = frame.copy()
    shift = int(6 * strength)
    if shift:
        out[..., 0] = np.roll(frame[..., 0], shift, 1); out[..., 2] = np.roll(frame[..., 2], -shift, 1)
    rng = np.random.default_rng(int(t * 1000))
    for _ in range(int(5 * strength)):
        y = rng.integers(0, H - 30); hgt = rng.integers(4, 22)
        out[y:y + hgt] = np.roll(out[y:y + hgt], rng.integers(-40, 40), 1) * 0.7 + 255 * 0.3 * rng.random()
    Y = out.mean(2, keepdims=True)
    return Y + (out - Y) * (1 - 0.4 * strength)


# ---------------- timeline ----------------
FREEZE_SRC = 16.9


def render(t):
    if t < 3.5:                                   # A: "epic ocean" (crop on open sea/horizon)
        u = t / 3.5
        st = 1.6 + t * 0.8
        px, py = track(st)
        z = 1.8 + 0.22 * ease(u)                  # slow push-in on the diver
        bh = SH / z
        cy = (0.765 * SH - bh / 2) / SH           # crop stops above the sand line: depth stays a secret
        fr = grade(crop(src_img(st), z, px + 0.02, cy), "epic") * VIG
        fr = letterbox(fr, 1.0)
        fr = doc_caption(fr, "c1a", t, 0.3, 3.45, 560)
        fr = doc_caption(fr, "c1b", t, 1.95, 3.45, 660)
    elif t < 7.5:                                 # B: slow-motion mystery close-up
        st = 0.25 + (t - 3.5) * 0.4
        px, py = track(st)
        z = 3.0 + 0.4 * ease((t - 3.5) / 4)
        fr = grade(crop(src_img(st, slow=True), z, px - 0.03, py - 0.005), "epic") * VIG * 0.92
        fr = letterbox(fr, 1.0)
        fr = doc_caption(fr, "c2a", t, 3.72, 7.45, 1380)
        fr = doc_caption(fr, "c2b", t, 5.66, 7.45, 1480)
    elif t < 7.8:                                 # record scratch: freeze the last mystery frame + micro-shake
        st = 1.85; px, py = track(st)
        sh = 8 * math.sin(t * 90)
        fr = grade(crop(src_img(st, slow=True), 3.4, px - 0.03, py - 0.005, sh, 0), "epic") * VIG * 0.92
        fr = letterbox(fr, 1.0 - ease((t - 7.6) / 0.2))
    elif t < 10.7:                                # C1: the reveal – wide, real time, music gone
        st = 6.0 + (t - 7.8)
        fr = grade(crop(src_img(st), 1.0, 0.5, 0.5), "natural")
        fr = doc_caption(fr, "c3a", t, 7.95, 10.7, 1330)
        fr = pop_caption(fr, "c3b", t, 9.42, 12.45, 1500)
    elif t < 12.5:                                # C2: dramatic crash zoom on the 'diver'
        st = 8.9 + (t - 10.7)
        px, py = track(st)
        acc = []
        for sub in (0.0, 0.33, 0.66):             # motion blur during the zoom
            ts = t + sub / FPS
            u = ease_out((ts - 10.7) / 0.18)
            z = 1.0 + 1.75 * u
            cx = 0.5 + (px - 0.5) * u; cy = 0.5 + (py - 0.5) * u
            amp = 22 * math.exp(-(ts - 10.7) * 9) if ts > 10.7 else 0
            acc.append(crop(src_img(st), z, cx, cy, amp * math.sin(ts * 75), amp * math.cos(ts * 61)))
        fr = grade(sum(acc) / 3, "natural")
        fr = pop_caption(fr, "c3b", t, 9.42, 12.45, 1500)
    elif t < 13.0:                                # D1: tape rewind
        u = (t - 12.5) / 0.5
        st = 10.7 - u * 3.0
        px, py = track(st)
        fr = vhs(grade(crop(src_img(st), 2.75 - 0.75 * u, px, py), "natural"), t, 1.0)
        fr = triangles(fr, W / 2, H / 2, 120, +1, 0.9)
        fr = doc_caption(fr, "c4", t, 12.52, 13.95, 1480)
    elif t < 16.0:                                # D2: instant replay – the 'sea monster' was him
        st = 0.15 + (t - 13.0) * 0.533
        px, py = track(st)
        fr = grade(crop(src_img(st, slow=True), 2.0 + 0.25 * ease((t - 13) / 3), px - 0.02, py), "natural")
        if t < 13.15:
            fr = vhs(fr, t, 1 - (t - 13) / 0.15)
        fr = doc_caption(fr, "c4", t, 12.52, 13.95, 1480)
        blink = 1.0 if int(t * 2) % 2 == 0 else 0.35
        ImageDraw  # noqa
        cy0 = 300
        fr = paste(fr, CAP["replay"], 230, cy0, 1.0)
        # red rec-dot
        d = ((xx[cy0 - 20:cy0 + 20, 70:110] - 90) ** 2 + (yy[cy0 - 20:cy0 + 20, 70:110] - cy0) ** 2) < 14 ** 2
        fr[cy0 - 20:cy0 + 20, 70:110][d] = fr[cy0 - 20:cy0 + 20, 70:110][d] * (1 - blink) + np.array([235, 40, 40]) * blink
        fr = triangles(fr, 395, cy0, 38, -1, 1.0, n=1)
    else:                                         # E: freeze frame + the verdict
        px, py = track(FREEZE_SRC)
        u = (t - 16.0) / 4.0
        fr = grade(crop(BASE[int(FREEZE_SRC * 30)], 2.05 + 0.25 * ease(u), px - 0.02, py - 0.03), "freeze") * VIG_F
        flash = max(0, 1 - (t - 16.0) / 0.12)
        fr = fr * (1 - flash) + 255 * flash
        fr = pop_caption(fr, "c5a", t, 16.15, 20.0, 1330, rot=0)
        fr = pop_caption(fr, "c5b", t, 17.7, 20.0, 1460, rot=-3)
        if t > 19.7:
            fr *= max(0, 1 - (t - 19.7) / 0.3)
    return fr


if __name__ == "__main__":
    out = sys.argv[1]
    if len(sys.argv) > 2:  # stills for QC
        for ts in sys.argv[2:]:
            Image.fromarray(np.clip(render(float(ts)), 0, 255).astype(np.uint8)).save(f"still_{ts}.png")
        sys.exit()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-vf", "unsharp=5:5:0.4:5:5:0", "-c:v", "libx264", "-preset", "medium", "-crf", "10", "-pix_fmt", "yuv420p", out],
                           stdin=subprocess.PIPE)
    n = int(TOTAL * FPS)
    for f in range(n):
        enc.stdin.write(np.clip(render((f + 0.5) / FPS), 0, 255).astype(np.uint8).tobytes())
        if f % 120 == 0:
            print("frame", f, flush=True)
    enc.stdin.close(); enc.wait()
