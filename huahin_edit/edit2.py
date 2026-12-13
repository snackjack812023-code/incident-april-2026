"""HUA HIN – A LITTLE ESCAPE  (v2, 60 s, footage 49cb08c2).
Reuses the edit.py engine (prep / time-remap / reframing / ambience) with a new EDL,
motion typography, vintage + sunrise grades and new transitions.
"""
import math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageFilter, ImageFont
import edit as E

E.SRC = "/root/.claude/uploads/b3f5dbb2-e6b7-56e6-86cc-159730f5e734/49cb08c2-lv_0_20261213095051.mp4"
E.TMP = os.path.join(E.WD, "tmp2")
os.makedirs(E.TMP, exist_ok=True)
E.TOTAL = 60.0
W, H, FPS = E.W, E.H, E.FPS
ease = E.ease

E.GRADES["vintage"] = ("hqdn3d=2.5:2:6:6,eq=contrast=1.03:saturation=0.8:gamma=1.02,"
                       "colorbalance=rs=0.06:gs=0.02:bs=-0.07:rm=0.05:gm=0.01:bm=-0.05:rh=0.03:bh=-0.05,"
                       "curves=all='0/0.08 0.25/0.24 0.75/0.74 1/0.93'")
E.GRADES["sunrise"] = ("eq=contrast=1.05:saturation=1.06:gamma=1.07:brightness=0.015,colorbalance=rs=0.03:bs=-0.03:rm=0.045:gm=-0.01:bm=-0.04:rh=0.06:gh=-0.025:bh=-0.04,"
                       "curves=all='0/0.02 0.3/0.28 0.7/0.72 1/0.98'")

S = dict  # shorthand
E.SHOTS[:] = [
    # 00-03.5 HOOK: hotel pool, fast push-in + title
    S(n="pool", slot=(0, 3.5), src=(0.03, 3.5), w=[1, 1], z=(1.28, 1.04), c=((.5, .56), (.5, .55)), g="pool", tin=None),
    # 03.5-11.5 ride: three beat-synced speed ramps (fast -> slow on each downbeat)
    S(n="bike1", slot=(3.5, 6), src=(3.65, 6.7), w=[1.7, 1.0, 0.65], z=(1.08, 1.12), c=((.5, .55), (.5, .55)), g="day", stab=True, tin=("zoomin", 0.4)),
    S(n="bike2", slot=(6, 9), src=(6.7, 9.4), w=[1.7, 1.0, 0.65], z=(1.1, 1.14), c=((.5, .55), (.5, .55)), g="day", stab=True, tin=None),
    S(n="bike3", slot=(9, 11.5), src=(9.4, 11.4), w=[1.5, 1.0, 0.7], z=(1.1, 1.18), c=((.5, .55), (.5, .52)), g="day", stab=True, tin=None),
    # 11.5-31.5 Khao Takiab: wide / close alternation
    S(n="kt_lamps", slot=(11.5, 15), src=(11.62, 15.45), w=[0.7, 1.0, 1.1], z=(1.18, 1.0), c=((.5, .55), (.5, .5)), g="day", tin=("zoomin", 0.6)),
    S(n="kt_swing_w", slot=(15, 18), src=(15.62, 18.8), w=[1, 1], z=(1.0, 1.07), c=((.5, .5), (.5, .52)), g="day", tin=None),
    S(n="kt_swing_c", slot=(18, 21), src=(18.8, 21.9), w=[1, 1], z=(1.6, 1.7), c=((.5, .66), (.5, .66)), g="day", tin=None),
    S(n="kt_swing_top", slot=(21, 24), src=(21.9, 24.9), w=[1, 1], z=(1.7, 1.6), c=((.5, .24), (.5, .3)), g="day", tin=None),
    S(n="kt_hill_w", slot=(24, 27.5), src=(25.05, 28.3), w=[1, 1], z=(1.12, 1.0), c=((.4, .5), (.55, .5)), g="day", tin=("fade", 0.6)),
    S(n="kt_hill_c", slot=(27.5, 31.5), src=(28.3, 31.35), w=[1, 1], z=(1.5, 1.58), c=((.56, .62), (.5, .62)), g="day", tin=None),
    # 31.5-36.5 horse: cinematic slow motion, warm
    S(n="horse", slot=(31.5, 36.5), src=(31.5, 35.1), w=[1.0, 0.7, 0.55, 0.55], z=(1.05, 1.15), c=((.5, .6), (.5, .62)), g="golden", stab=True, tin=("fade", 0.6)),
    # 36.5-43.5 night market: tight beat cuts, lights
    S(n="mk_w", slot=(36.5, 38.5), src=(36.85, 38.2), w=[1, 1], z=(1.04, 1.1), c=((.5, .55), (.5, .55)), g="night", stab=True, tin=("fadeblack", 0.6)),
    S(n="mk_c", slot=(38.5, 40), src=(38.2, 39.42), w=[1, 1], z=(1.55, 1.5), c=((.62, .62), (.55, .6)), g="night", stab=True, tin=None),
    S(n="mk_lights", slot=(40, 43.5), src=(43.65, 46.9), w=[1, 1], z=(1.0, 1.12), c=((.5, .5), (.5, .45)), g="neon", tin=None),
    # 43.5-48.5 railway station: vintage tone
    S(n="st_w", slot=(43.5, 46), src=(39.52, 41.6), w=[1, 1], z=(1.0, 1.1), c=((.5, .5), (.5, .48)), g="vintage", tin=("fade", 0.5)),
    S(n="st_c", slot=(46, 48.5), src=(41.6, 43.5), w=[1, 1], z=(1.65, 1.78), c=((.5, .47), (.5, .47)), g="vintage", tin=None),
    # 48.5-60 sunrise at the hotel: slow, calm
    S(n="sun_w", slot=(48.5, 53.5), src=(48.45, 52.7), w=[1, 1], z=(1.2, 1.12), c=((.42, .46), (.45, .45)), g="sunrise", interp="blend", tin=("warm", 1.0)),
    S(n="sun_c", slot=(53.5, 60), src=(52.7, 59.7), w=[1.7, 1.3, 0.6, 0.5], z=(1.55, 1.85), c=((.70, .43), (.75, .45)), g="sunrise", interp="blend", tin=("fade", 1.0)),
]
E.AMB_DB.update({"pool": -34, "bike1": -40, "bike2": -40, "bike3": -40, "kt_lamps": -26, "kt_swing_w": -26,
                 "kt_swing_c": -26, "kt_swing_top": -26, "kt_hill_w": -26, "kt_hill_c": -26, "horse": -29,
                 "mk_w": -28, "mk_c": -28, "mk_lights": -30, "st_w": -32, "st_c": -32, "sun_w": -33, "sun_c": -33})
GRAIN = {"st_w", "st_c"}

# ---------------- motion typography ----------------
FONT_L = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
FONT_XL = "/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf"
T = dict
TITLES = [
    T(text="HUA HIN, THAILAND", t0=0.10, t1=3.35, y=880, size=64, trk=(0.24, 0.38), font=FONT_L, band=True),
    T(text="A LITTLE ESCAPE", t0=0.75, t1=3.35, y=985, size=30, trk=(0.55, 0.72), font=FONT_L, rule=True, band=False),
    T(text="KHAO TAKIAB BEACH", t0=11.9, t1=15.0, y=1400, size=46, trk=(0.30, 0.42), font=FONT_L, band=True),
    T(text="HUA HIN BEACH", t0=31.9, t1=35.2, y=1400, size=46, trk=(0.30, 0.42), font=FONT_L, band=True),
    T(text="HUA HIN NIGHT MARKET", t0=36.8, t1=39.9, y=1400, size=46, trk=(0.30, 0.42), font=FONT_L, band=True),
    T(text="HUA HIN RAILWAY STATION", t0=43.8, t1=47.0, y=1400, size=44, trk=(0.28, 0.40), font=FONT_L, band=True),
    T(text="SUNRISE IN HUA HIN", t0=49.2, t1=52.8, y=1400, size=46, trk=(0.30, 0.42), font=FONT_L, band=True),
    T(text="UNTIL NEXT TIME.", t0=55.0, t1=59.55, y=900, size=58, trk=(0.30, 0.45), font=FONT_L, band=True),
    T(text="HUA HIN", t0=55.8, t1=59.55, y=1000, size=28, trk=(0.70, 0.85), font=FONT_L, rule=True, band=False),
]
MAXW = 860


class Title:
    def __init__(self, d):
        self.d = d
        size = d["size"]
        while True:  # auto-fit at the widest tracking
            font = ImageFont.truetype(d["font"], size)
            ws = [font.getlength(c) for c in d["text"]]
            if sum(ws) + size * d["trk"][1] * (len(ws) - 1) <= MAXW:
                break
            size -= 1
        self.size, self.ws = size, ws
        asc, desc = font.getmetrics()
        self.gh = asc + desc
        self.glyphs = []
        for c, wdt in zip(d["text"], ws):
            im = Image.new("L", (int(math.ceil(wdt)) + 4, self.gh + 4), 0)
            from PIL import ImageDraw
            ImageDraw.Draw(im).text((2, 2), c, font=font, fill=255)
            self.glyphs.append(np.asarray(im, np.float32) / 255)
        self.sh = self.gh + 120  # strip height

    def strip(self, t):
        d = self.d
        t0, t1 = d["t0"], d["t1"]
        dur = t1 - t0
        u = (t - t0) / dur
        trk = d["trk"][0] + (d["trk"][1] - d["trk"][0]) * (1 - (1 - u) ** 2)  # slow tracking "breath"
        sp = self.size * trk
        total = sum(self.ws) + sp * (len(self.ws) - 1)
        out = np.zeros((self.sh, W), np.float32)
        x = (W - total) / 2
        n = len(self.glyphs)
        stagger = min(0.045, 0.6 / n)
        fade_out = ease(min(1, max(0, (t1 - t) / 0.6)))
        base_y = 50
        for i, (g, wdt) in enumerate(zip(self.glyphs, self.ws)):
            ti = t - t0 - i * stagger
            a = ease(min(1, max(0, ti / 0.5))) * fade_out
            if a > 0:
                dy = int(round((1 - ease(min(1, max(0, ti / 0.7)))) * 26))
                xi = int(round(x)) - 2
                yi = base_y + dy
                h, w = g.shape
                x0, x1 = max(0, xi), min(W, xi + w)
                if x1 > x0:
                    reg = out[yi:yi + h, x0:x1]
                    np.maximum(reg, g[:, x0 - xi:x1 - xi] * a, out=reg)
            x += wdt + sp
        if d.get("rule"):  # hairline grows from centre
            p = ease(min(1, max(0, (t - t0 - 0.35) / 0.8))) * fade_out
            lw = 110 * p
            ly = base_y + self.gh + 22
            if lw > 1:
                out[ly:ly + 2, int(W / 2 - lw / 2):int(W / 2 + lw / 2)] = np.maximum(out[ly:ly + 2, int(W / 2 - lw / 2):int(W / 2 + lw / 2)], 0.8 * fade_out)
        return out, fade_out

    def composite(self, frame, t):
        d = self.d
        if not (d["t0"] <= t <= d["t1"]):
            return frame
        a_band = ease(min(1, (t - d["t0"]) / 0.6, (d["t1"] - t) / 0.6))
        yc = d["y"]
        if d.get("band"):
            yy = np.arange(H, dtype=np.float32)
            band = np.exp(-((yy - yc) / 120.0) ** 2) * 0.36 * a_band
            lo, hi = int(max(0, yc - 340)), int(min(H, yc + 340))
            frame[lo:hi] *= (1 - band[lo:hi])[:, None, None]
        st, _ = self.strip(t)
        y0 = int(yc - 50 - self.gh / 2)
        sh = np.asarray(Image.fromarray((st * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), np.float32) / 255 * 0.5
        reg = frame[y0:y0 + self.sh]
        reg *= (1 - sh[..., None])
        al = (st * 0.97)[..., None]
        frame[y0:y0 + self.sh] = reg * (1 - al) + np.array([252, 248, 240], np.float32) * al
        return frame


FINAL_FADE = (57.6, 60.0)


def stage2(out_path):
    titles = [Title(d) for d in TITLES]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) / math.sqrt(2)
    vign = (1 - 0.30 * np.clip((r - 0.45) / 0.55, 0, 1) ** 1.6)[..., None].astype(np.float32)
    vign_v = (1 - 0.48 * np.clip((r - 0.35) / 0.65, 0, 1) ** 1.4)[..., None].astype(np.float32)
    rng = np.random.default_rng(3)
    warm = np.array([255, 205, 160], np.float32)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-vf", "unsharp=5:5:0.45:5:5:0.0,noise=c0s=3:c0f=t",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "10", "-pix_fmt", "yuv420p", out_path],
                           stdin=subprocess.PIPE)
    SH = E.SHOTS
    readers = {}
    nfr = int(round(E.TOTAL * FPS))
    for f in range(nfr):
        t = (f + 0.5) / FPS
        active = [i for i in range(len(SH)) if E.render_window(i)[0] <= t < E.render_window(i)[1]]
        for i in list(readers):
            if i not in active:
                readers.pop(i).close()
        for i in active:
            if i not in readers:
                readers[i] = E.ShotReader(i)
        if len(active) == 1:
            frame = readers[active[0]].render(t)
            names = {SH[active[0]]["n"]}
        else:
            i_out, i_in = active[0], active[1]
            names = {SH[i_out]["n"], SH[i_in]["n"]}
            typ, dur = SH[i_in]["tin"]
            b0 = SH[i_in]["slot"][0] - dur / 2
            p = min(max((t - b0) / dur, 0), 1)
            k = ease(p)
            if typ == "zoomin":
                A = readers[i_out].render(t, 1 + 0.4 * k)
                B = readers[i_in].render(t, 1.2 - 0.2 * k)
                frame = A * (1 - k) + B * k
            elif typ == "fadeblack":
                if p < 0.5:
                    frame = readers[i_out].render(t) * (1 - ease(p * 2)); readers[i_in].get(t)
                else:
                    frame = readers[i_in].render(t) * ease((p - 0.5) * 2); readers[i_out].get(t)
            elif typ == "warm":  # dawn: dissolve through soft warm light
                frame = readers[i_out].render(t) * (1 - k) + readers[i_in].render(t) * k
                glow = 0.6 * math.sin(math.pi * p)
                frame = frame * (1 - glow) + warm * glow
            else:
                frame = readers[i_out].render(t) * (1 - k) + readers[i_in].render(t) * k
        if names & GRAIN:
            frame = frame * vign_v + rng.normal(0, 7, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1).astype(np.float32)
        else:
            frame = frame * vign
        if t >= FINAL_FADE[0]:
            kf = min(1, (t - FINAL_FADE[0]) / (FINAL_FADE[1] - FINAL_FADE[0]))
            frame = frame * (1 - ease(kf))
        for tt in titles:
            frame = tt.composite(frame, t)
        enc.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
        if f % 300 == 0:
            print(f"frame {f}/{nfr}", flush=True)
    enc.stdin.close()
    enc.wait()
    for r_ in readers.values():
        r_.close()


if __name__ == "__main__":
    step = sys.argv[1]
    if step == "check":
        for i, s in enumerate(E.SHOTS):
            a, b = E.render_window(i)
            print(f"{i:2d} {s['n']:13s} slot {s['slot']} speed {(s['src'][1]-s['src'][0])/(b-a):.2f} min {E.min_speed(i):.2f}")
    elif step == "prep":
        with ThreadPoolExecutor(4) as ex:
            for p in ex.map(E.prep, range(len(E.SHOTS))):
                print("prepped", p, flush=True)
    elif step == "video":
        stage2(sys.argv[2])
    elif step == "amb":
        E.stage3(sys.argv[2])
    elif step == "titletest":
        for d in TITLES:
            tt = Title(d)
            fr = np.full((H, W, 3), 90, np.float32)
            for k, tm in enumerate((d["t0"] + 0.25, d["t0"] + 1.5)):
                fr2 = tt.composite(fr.copy(), tm)
                Image.fromarray(fr2[d["y"] - 150:d["y"] + 150].astype(np.uint8)).save(f"tt_{d['text'][:6].strip()}_{k}.png")
