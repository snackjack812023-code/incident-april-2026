"""HUA HIN – A LITTLE ESCAPE : edit decision list + render.
Stage 1 (prep): per-shot ffmpeg -> trim, stabilise, denoise, grade, motion-interpolate (intermediate files).
Stage 2 (render): Python time-remap (speed ramps), reframing/Ken-Burns at 1080x1920, transitions,
                  titles, vignette -> master video.
Stage 3 (audio): ambience from the real footage, time-stretched per shot, + score.
Source file is only ever read.
"""
import json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = "/root/.claude/uploads/b3f5dbb2-e6b7-56e6-86cc-159730f5e734/946ae315-lv_0_20261212204704.mp4"
WD = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(WD, "tmp")
os.makedirs(TMP, exist_ok=True)
W, H, FPS, TOTAL = 1080, 1920, 30, 106.0
SW, SH = 480, 852

GRADES = {
    "pool": "eq=contrast=1.05:saturation=1.0:gamma=1.0,colorbalance=rm=0.02:bm=-0.02:rh=0.03:bh=-0.03,"
            "curves=all='0/0.025 0.3/0.285 0.7/0.72 1/0.985'",
    "day": "eq=contrast=1.06:saturation=1.1,colorbalance=rs=0.015:bs=-0.025:rm=0.03:gm=0.005:bm=-0.025:rh=0.025:bh=-0.03,"
           "curves=all='0/0.03 0.3/0.28 0.7/0.73 1/0.98'",
    "golden": "eq=contrast=1.07:saturation=1.08,colorbalance=rs=0.03:bs=-0.03:rm=0.05:gm=0.01:bm=-0.04:rh=0.04:bh=-0.04,"
              "curves=all='0/0.03 0.3/0.28 0.7/0.73 1/0.98'",
    "night": "hqdn3d=2.5:2:6:6,eq=contrast=1.07:saturation=1.1,colorbalance=rs=-0.02:gs=0.0:bs=0.04:rh=0.045:gh=0.01:bh=-0.03,"
             "curves=all='0/0.01 0.15/0.12 0.6/0.62 1/0.97'",
    "neon": "hqdn3d=2.5:2:6:6,eq=contrast=1.05:saturation=0.98,colorbalance=rs=-0.02:bs=0.03:rh=0.02:bh=-0.01,"
            "curves=all='0/0.01 0.15/0.12 0.6/0.61 1/0.96'",
}

# ---------------- EDL ----------------
# slot = [start,end) on the timeline; src = [in,out) in the source; w = relative speed curve;
# z/c = reframing zoom & centre (start -> end); tin = transition into this shot (type, dur)
SHOTS = [
    # 00-03 hotel pool
    dict(n="pool", slot=(0, 3), src=(0.05, 2.9), w=[1, 1], z=(1.0, 1.09), c=((.5, .55), (.5, .55)), g="pool", tin=None),
    # 03-08 motorbike ride (speed ramp: fast -> slow), avoids the finger smear at 6.7-7.3 s
    dict(n="bike", slot=(3, 8), src=(3.05, 6.62), w=[1.4, 1.2, 0.85, 0.75], z=(1.06, 1.12), c=((.5, .55), (.5, .55)), g="day", stab=True, tin=("zoomin", 0.5)),
    # 08-30 Khao Takiab
    dict(n="kt_lamps", slot=(8, 14.5), src=(8.05, 14.95), w=[0.7, 1.0, 1.2], z=(1.12, 1.0), c=((.5, .6), (.5, .5)), g="day", tin=("fade", 0.8)),
    dict(n="kt_swing_w", slot=(14.5, 19), src=(15.05, 19.75), w=[1, 1], z=(1.0, 1.08), c=((.5, .5), (.5, .52)), g="day", tin=None),
    dict(n="kt_swing_c", slot=(19, 23), src=(19.75, 24.4), w=[1, 1], z=(1.3, 1.38), c=((.5, .66), (.5, .66)), g="day", tin=None),
    dict(n="kt_hill", slot=(23, 30), src=(24.5, 30.82), w=[1, 1], z=(1.15, 1.05), c=((.42, .5), (.55, .5)), g="day", tin=("fade", 0.6)),
    # 30-36 horse riding, Hua Hin beach (slow motion ramp)
    dict(n="horse", slot=(30, 36), src=(30.95, 35.2), w=[1.0, 0.75, 0.55, 0.55], z=(1.05, 1.15), c=((.5, .6), (.5, .62)), g="golden", stab=True, tin=("fade", 0.6)),
    # 36-45 fishing pier market (speed ramp slow-fast-slow)
    dict(n="pier", slot=(36, 45), src=(36.35, 45.72), w=[0.7, 0.75, 1.5, 1.4, 0.8, 0.7], z=(1.08, 1.12), c=((.5, .55), (.5, .55)), g="night", stab=True, tin=("fadeblack", 1.0)),
    # 45-58 Hua Hin night market (slow motion, two framings)
    dict(n="market_w", slot=(45, 51), src=(45.85, 48.3), w=[1, 1], z=(1.04, 1.1), c=((.5, .55), (.5, .55)), g="night", stab=True, tin=("fade", 0.5)),
    dict(n="market_c", slot=(51, 58), src=(48.3, 51.2), w=[1, 1], z=(1.35, 1.28), c=((.42, .62), (.45, .6)), g="night", stab=True, tin=None),
    # 58-106 Hua Hin railway station (alternating angles)
    dict(n="st_sign_w", slot=(58, 63), src=(51.35, 53.6), w=[1, 1], z=(1.0, 1.1), c=((.5, .5), (.5, .48)), g="night", tin=("fade", 0.8)),
    dict(n="st_lights_w", slot=(63, 67), src=(58.25, 60.4), w=[1, 1], z=(1.0, 1.06), c=((.5, .5), (.5, .5)), g="neon", tin=None),
    dict(n="st_sign_c", slot=(67, 71), src=(53.6, 55.6), w=[1, 1], z=(1.6, 1.7), c=((.5, .45), (.5, .45)), g="night", tin=None),
    dict(n="st_lights_top", slot=(71, 75), src=(60.4, 62.0), w=[1, 1], z=(1.5, 1.55), c=((.5, .3), (.5, .36)), g="neon", tin=("fade", 0.5)),
    dict(n="st_traffic", slot=(75, 79), src=(62.0, 64.1), w=[1, 1], z=(1.6, 1.6), c=((.4, .76), (.6, .76)), g="neon", tin=None),
    dict(n="st_sign_low", slot=(79, 83), src=(55.6, 58.0), w=[1, 1], z=(1.4, 1.3), c=((.5, .62), (.5, .55)), g="night", tin=None),
    dict(n="st_lights_pan", slot=(83, 87), src=(64.1, 66.6), w=[1, 1], z=(1.35, 1.35), c=((.36, .5), (.64, .5)), g="neon", tin=("fade", 0.5)),
    dict(n="st_sign_pull", slot=(87, 91), src=(51.4, 54.0), w=[1, 1], z=(1.3, 1.0), c=((.5, .45), (.5, .5)), g="night", tin=None),
    dict(n="st_lights_r", slot=(91, 95), src=(58.3, 60.5), w=[1, 1], z=(1.5, 1.45), c=((.68, .55), (.66, .5)), g="neon", tin=None),
    dict(n="st_sign_en", slot=(95, 99), src=(56.0, 58.0), w=[1, 1], z=(1.85, 1.95), c=((.5, .5), (.5, .5)), g="night", tin=None),
    dict(n="st_final", slot=(99, 106), src=(62.0, 66.6), w=[1, 1], z=(1.12, 1.0), c=((.5, .5), (.5, .5)), g="neon", tin=("fade", 0.8)),
]

TITLES = [  # text, start, end, y, size, tracking
    ("HUA HIN, THAILAND", 0.35, 2.75, 1400, 58, 0.42),
    ("KHAO TAKIAB BEACH", 8.6, 12.2, 1400, 48, 0.42),
    ("HUA HIN BEACH", 30.5, 34.0, 1400, 48, 0.42),
    ("HUA HIN FISHING PIER", 36.8, 40.4, 1400, 48, 0.42),
    ("HUA HIN NIGHT MARKET", 45.5, 49.0, 1400, 48, 0.42),
    ("HUA HIN RAILWAY STATION", 58.6, 62.4, 1400, 46, 0.40),
    ("UNTIL NEXT TIME.", 100.6, 105.2, 940, 56, 0.45),
]
FINAL_FADE = (102.6, 106.0)


def handles(i):
    """(pre, post) handle seconds of shot i."""
    pre = SHOTS[i]["tin"][1] / 2 if SHOTS[i]["tin"] else 0.0
    post = SHOTS[i + 1]["tin"][1] / 2 if i + 1 < len(SHOTS) and SHOTS[i + 1]["tin"] else 0.0
    return pre, post


def render_window(i):
    s = SHOTS[i]
    pre, post = handles(i)
    return s["slot"][0] - pre, s["slot"][1] + post


def min_speed(i):
    s = SHOTS[i]
    a, b = render_window(i)
    w = np.array(s["w"], float)
    return (s["src"][1] - s["src"][0]) / (b - a) * w.min() / w.mean()


def interp_fps(i):
    ms = min_speed(i)
    return 96 if ms < 0.62 else 72 if ms < 0.95 else 48


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(cmd), r.stderr[-3000:], file=sys.stderr)
        raise SystemExit(1)


# ---------------- stage 1 ----------------
def prep(i):
    s = SHOTS[i]
    out = os.path.join(TMP, f"{i:02d}_{s['n']}.mkv")
    if os.path.exists(out):
        return out
    a, b = s["src"]
    ss, dur = max(0, a - 0.1), (b - a) + 0.2
    chain = []
    if s.get("stab"):
        trf = os.path.join(TMP, f"{i:02d}.trf")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", SRC,
             "-vf", f"vidstabdetect=shakiness=6:accuracy=15:result={trf}", "-f", "null", "-"])
        chain.append(f"vidstabtransform=input={trf}:smoothing=18:optzoom=1:interpol=bicubic")
    chain.append(GRADES[s["g"]])
    if s.get("interp") == "blend":  # static shots / small bright subjects: avoid block artifacts
        chain.append(f"framerate=fps={interp_fps(i)}")
    else:
        chain.append(f"minterpolate=fps={interp_fps(i)}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=fdiff")
    chain.append(f"scale={SW}:{SH}")
    run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ss:.3f}", "-t", f"{dur:.3f}", "-i", SRC, "-an",
         "-vf", ",".join(chain), "-c:v", "libx264", "-preset", "veryfast", "-crf", "8", "-pix_fmt", "yuv444p", out])
    return out


# ---------------- stage 2 ----------------
def smooth_interp(keys, u):
    """smoothstep-interpolate list of keys evenly spread on [0,1]."""
    if len(keys) == 1:
        return keys[0]
    x = u * (len(keys) - 1)
    k = min(int(x), len(keys) - 2)
    f = x - k
    f = f * f * (3 - 2 * f)
    return keys[k] * (1 - f) + keys[k + 1] * f


def ease(u):
    return u * u * (3 - 2 * u)


class ShotReader:
    def __init__(self, i):
        self.i = i
        s = SHOTS[i]
        self.s = s
        self.path = os.path.join(TMP, f"{i:02d}_{s['n']}.mkv")
        self.fi = interp_fps(i)
        self.offset = s["src"][0] - max(0, s["src"][0] - 0.1)  # seconds into intermediate where src[0] lies
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", self.path, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                     stdout=subprocess.PIPE, bufsize=SW * SH * 3 * 4)
        self.idx = -1
        self.frame = None
        # time remap table: output time -> source time
        a, b = render_window(i)
        self.a, self.b = a, b
        n = 2000
        u = np.linspace(0, 1, n)
        w = np.array([smooth_interp(s["w"], x) for x in u])
        cum = np.concatenate([[0], np.cumsum((w[1:] + w[:-1]) / 2)])
        cum /= cum[-1]
        self.u, self.cum = u, cum
        self.nframes_avail = None

    def src_time(self, t):
        u = (t - self.a) / (self.b - self.a)
        u = min(max(u, 0), 1)
        p = np.interp(u, self.u, self.cum)
        return self.s["src"][0] + p * (self.s["src"][1] - self.s["src"][0])

    def get(self, t):
        st = self.src_time(t)
        want = int(round((st - self.s["src"][0] + self.offset) * self.fi))
        while self.idx < want:
            buf = self.proc.stdout.read(SW * SH * 3)
            if len(buf) < SW * SH * 3:
                break  # end of file: hold last frame
            self.frame = buf
            self.idx += 1
        img = Image.frombuffer("RGB", (SW, SH), self.frame, "raw", "RGB", 0, 1)
        return img

    def framing(self, t, extra_zoom=1.0):
        u = ease(min(max((t - self.a) / (self.b - self.a), 0), 1))
        z0, z1 = self.s["z"]
        (cx0, cy0), (cx1, cy1) = self.s["c"]
        z = (z0 + (z1 - z0) * u) * extra_zoom
        cx = cx0 + (cx1 - cx0) * u
        cy = cy0 + (cy1 - cy0) * u
        return z, cx, cy

    def render(self, t, extra_zoom=1.0):
        img = self.get(t)
        z, cx, cy = self.framing(t, extra_zoom)
        bw = min(SW, SH * 9 / 16) / z
        bh = bw * 16 / 9
        x0 = min(max(cx * SW - bw / 2, 0), SW - bw)
        y0 = min(max(cy * SH - bh / 2, 0), SH - bh)
        out = img.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + bw, y0 + bh))
        return np.asarray(out, dtype=np.float32)

    def close(self):
        self.proc.stdout.close()
        self.proc.kill()


def make_title(text, size, tracking):
    while True:  # auto-fit inside an 840 px safe width
        font = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Light.otf", size)
        sp = size * tracking
        widths = [font.getlength(ch) for ch in text]
        tw = sum(widths) + sp * (len(text) - 1)
        if tw <= 840:
            break
        size -= 1
    pad = 80
    cw, ch = int(tw + 2 * pad), int(size * 2.6 + 2 * pad)
    txt = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(txt)
    x = pad
    ty = pad + int(size * 0.35)
    for c, wd in zip(text, widths):
        d.text((x, ty), c, font=font, fill=255)
        x += wd + sp
    # hairline rule under the text
    lw = int(min(tw * 0.28, 150))
    ly = ty + int(size * 1.55)
    d.rectangle([cw / 2 - lw / 2, ly, cw / 2 + lw / 2, ly + 1], fill=210)
    shadow = txt.filter(ImageFilter.GaussianBlur(10))
    rgba = np.zeros((ch, cw, 4), np.float32)
    a_txt = np.asarray(txt, np.float32) / 255 * 0.96
    a_sh = np.asarray(shadow, np.float32) / 255 * 0.45
    alpha = a_txt + a_sh * (1 - a_txt)
    col = np.where(alpha[..., None] > 0, (a_txt[..., None] * np.array([252, 248, 240])) / np.maximum(alpha[..., None], 1e-6), 0)
    rgba[..., :3] = col
    rgba[..., 3] = alpha
    return rgba


def composite_title(frame, title, t):
    text, t0, t1, yc, size, trk, rgba = title
    if not (t0 <= t <= t1):
        return frame
    fi, fo = 0.8, 0.7
    a = min(1, (t - t0) / fi, (t1 - t) / fo)
    a = ease(max(0, a))
    drift = (1 - ease(min(1, (t - t0) / 1.2))) * 18
    # soft feathered shade band for legibility over busy night footage
    yy = np.arange(H, dtype=np.float32)
    band = np.exp(-((yy - yc) / 115.0) ** 2) * 0.38 * a
    y_lo, y_hi = int(max(0, yc - 330)), int(min(H, yc + 330))
    frame[y_lo:y_hi] *= (1 - band[y_lo:y_hi])[:, None, None]
    h, w = rgba.shape[:2]
    x0 = (W - w) // 2
    y0 = int(yc - h / 2 + drift)
    reg = frame[y0:y0 + h, x0:x0 + w]
    al = rgba[..., 3:4] * a
    frame[y0:y0 + h, x0:x0 + w] = reg * (1 - al) + rgba[..., :3] * al
    return frame


def stage2(out_path):
    titles = [(*tt, make_title(tt[0], tt[4], tt[5])) for tt in TITLES]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    vign = (1 - 0.32 * np.clip((r - 0.45) / 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)

    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-vf", "unsharp=5:5:0.45:5:5:0.0",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "10", "-pix_fmt", "yuv420p", out_path],
                           stdin=subprocess.PIPE)
    readers = {}
    nfr = int(round(TOTAL * FPS))
    log = []
    for f in range(nfr):
        t = (f + 0.5) / FPS
        active = [i for i in range(len(SHOTS)) if render_window(i)[0] <= t < render_window(i)[1]]
        for i in list(readers):
            if i not in active:
                readers.pop(i).close()
        for i in active:
            if i not in readers:
                readers[i] = ShotReader(i)
        if len(active) == 1:
            frame = readers[active[0]].render(t)
        else:
            i_out, i_in = active[0], active[1]
            typ, dur = SHOTS[i_in]["tin"]
            b0 = SHOTS[i_in]["slot"][0] - dur / 2
            p = min(max((t - b0) / dur, 0), 1)
            if typ == "zoomin":
                A = readers[i_out].render(t, 1 + 0.35 * ease(p))
                B = readers[i_in].render(t, 1.18 - 0.18 * ease(p))
                k = ease(p)
                frame = A * (1 - k) + B * k
            elif typ == "fadeblack":
                if p < 0.5:
                    frame = readers[i_out].render(t) * (1 - ease(p * 2))
                    readers[i_in].get(t)  # keep reader in sync
                else:
                    frame = readers[i_in].render(t) * ease((p - 0.5) * 2)
                    readers[i_out].get(t)
            else:  # fade / dissolve
                k = ease(p)
                frame = readers[i_out].render(t) * (1 - k) + readers[i_in].render(t) * k
        frame = frame * vign
        for tt in titles:
            frame = composite_title(frame, tt, t)
        if FINAL_FADE[0] <= t:
            k = min(1, (t - FINAL_FADE[0]) / (FINAL_FADE[1] - FINAL_FADE[0]))
            # keep the closing title readable a little longer than the picture
            frame = frame * (1 - ease(k)) ** 1.0
            for tt in titles:
                if tt[0].startswith("UNTIL"):
                    frame = composite_title(frame, tt, t)
        enc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
        if f % 150 == 0:
            print(f"frame {f}/{nfr}", flush=True)
        log.append((f, t, active))
    enc.stdin.close()
    enc.wait()
    for r_ in readers.values():
        r_.close()


# ---------------- stage 3: ambience ----------------
AMB_DB = {"pool": -36, "bike": -40, "kt_lamps": -29, "kt_swing_w": -29, "kt_swing_c": -29, "kt_hill": -29,
          "horse": -31, "pier": -30, "market_w": -30, "market_c": -30}  # target RMS dBFS; station default -31


def atempo_chain(r):
    parts = []
    while r < 0.5:
        parts.append("atempo=0.5")
        r /= 0.5
    while r > 2:
        parts.append("atempo=2")
        r /= 2
    parts.append(f"atempo={r:.5f}")
    return ",".join(parts)


def stage3(out_wav):
    SR = 48000
    n = int(TOTAL * SR)
    amb = np.zeros((n, 2), np.float32)
    for i, s in enumerate(SHOTS):
        a, b = render_window(i)
        a = max(a, 0)
        b = min(b, TOTAL)
        L = s["src"][1] - s["src"][0]
        ratio = L / (b - a)
        hp = 220 if s["n"] == "bike" else 90
        p = os.path.join(TMP, f"amb_{i:02d}.f32")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['src'][0]:.3f}", "-t", f"{L:.3f}", "-i", SRC, "-vn",
             "-af", f"{atempo_chain(ratio)},highpass=f={hp},lowpass=f=9000,aresample=48000",
             "-ac", "2", "-f", "f32le", p])
        x = np.fromfile(p, np.float32).reshape(-1, 2)
        need = int((b - a) * SR)
        x = x[:need] if len(x) >= need else np.pad(x, ((0, need - len(x)), (0, 0)))
        fade = int(0.35 * SR)
        e = np.ones(need, np.float32)
        e[:fade] = np.linspace(0, 1, fade)
        e[-fade:] = np.minimum(e[-fade:], np.linspace(1, 0, fade))
        rms = np.sqrt(np.mean(x ** 2)) + 1e-9
        g = 10 ** (AMB_DB.get(s["n"], -31) / 20) / rms
        i0 = int(a * SR)
        amb[i0:i0 + need] += x * e[:, None] * g
    np.asarray(amb, np.float32).tofile(out_wav)


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "prep":
        with ThreadPoolExecutor(4) as ex:
            for p in ex.map(prep, range(len(SHOTS))):
                print("prepped", p, flush=True)
    elif step == "video":
        stage2(sys.argv[2])
    elif step == "amb":
        stage3(sys.argv[2])
    elif step == "check":
        tot = 0
        for i, s in enumerate(SHOTS):
            a, b = render_window(i)
            print(f"{i:2d} {s['n']:14s} slot {s['slot']} win ({a:.2f},{b:.2f}) avg speed {(s['src'][1]-s['src'][0])/(b-a):.2f} min {min_speed(i):.2f} fi {interp_fps(i)}")
