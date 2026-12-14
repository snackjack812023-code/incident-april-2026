"""Original epic-documentary score + comedy SFX for 'ครั้งแรกของโลกใบนี้' (all synthesised, royalty-free).
Writes music_sfx.wav (48 kHz stereo, 20 s)."""
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
DUR = 20.0
N = int(SR * DUR)
rng = np.random.default_rng(11)
L = np.zeros(N); R = np.zeros(N)
SEND = np.zeros(N)


def m2f(m): return 440 * 2 ** ((m - 69) / 12)


def place(t, x, gain=1.0, pan=0.0, rev=0.3):
    i = int(t * SR); x = x[: max(0, N - i)] * gain
    l = np.cos((pan + 1) * np.pi / 4) * 1.414; r = np.sin((pan + 1) * np.pi / 4) * 1.414
    L[i:i + len(x)] += x * l; R[i:i + len(x)] += x * r; SEND[i:i + len(x)] += x * rev


def tvec(d): return np.arange(int(d * SR)) / SR


def lp(x, fc, o=2): b, a = signal.butter(o, fc / (SR / 2)); return signal.lfilter(b, a, x)


def bp(x, lo, hi, o=2): b, a = signal.butter(o, [lo / (SR / 2), hi / (SR / 2)], "band"); return signal.lfilter(b, a, x)


def adsr(n, a, r):
    t = np.arange(n) / SR; e = np.minimum(1, t / max(a, 1e-3)); rel = n / SR - r
    return e * np.clip(1 - (t - rel) / max(r, 1e-3), 0, 1)


def saw_ens(m, d, det=(-0.12, 0, 0.1), fc=1800):
    t = tvec(d); s = sum(signal.sawtooth(2 * np.pi * m2f(m) * 2 ** (dt / 12) * t + rng.uniform(0, 6)) for dt in det)
    return lp(s, fc)


# ---------- EPIC (0 - 7.5) ----------
# braam at 0: brass-like stack with opening filter
def braam(d=3.2, root=38):
    t = tvec(d); s = np.zeros_like(t)
    for m in (root, root + 7, root + 12, root + 15):
        s += signal.sawtooth(2 * np.pi * m2f(m) * t) + signal.sawtooth(2 * np.pi * m2f(m) * 1.004 * t)
    out = np.zeros_like(s); ch = int(0.02 * SR); zi = None
    for i in range(0, len(s), ch):
        p = i / len(s); fc = 200 + 1600 * np.sin(np.pi * min(1, p * 1.6)) ** 0.7
        b, a = signal.butter(2, fc / (SR / 2))
        if zi is None: zi = np.zeros(max(len(a), len(b)) - 1)
        out[i:i + ch], zi = signal.lfilter(b, a, s[i:i + ch], zi=zi)
    return np.tanh(out * 0.9) * adsr(len(t), 0.03, 1.4) * 0.22


def timpani(m=38, g=1.0):
    t = tvec(1.4)
    s = np.sin(2 * np.pi * np.cumsum(m2f(m) * (1 + 0.6 * np.exp(-t * 30))) / SR) * np.exp(-t * 3.2)
    s += bp(rng.normal(0, 1, len(t)), 80, 600) * np.exp(-t * 25) * 0.5
    return s * 0.35 * g


def choir(ms, d, g=1.0):
    t = tvec(d); s = np.zeros_like(t)
    for m in ms:
        s += saw_ens(m, d, fc=5000)
    v = sum(bp(s, f * 0.85, f * 1.15) * w for f, w in ((700, 1.0), (1150, 0.6), (2600, 0.25)))  # "aah" formants
    return v * adsr(len(t), 0.6, 0.8) * 0.06 * g


def strings(ms, d, trem=0.0, g=1.0):
    t = tvec(d); s = sum(saw_ens(m, d, fc=2200) for m in ms)
    if trem: s *= 0.6 + 0.4 * np.sin(2 * np.pi * trem * t) ** 2
    return s * adsr(len(t), 0.25, 0.4) * 0.035 * g


place(0.0, braam(), 1.0, 0, 0.5)
place(0.0, timpani(38, 1.2), 1, -0.1, 0.4)
# Dm - Bb - Gm - A progression, epic choir & strings
prog = [(0.0, [50, 57, 62, 65]), (1.75, [46, 53, 58, 62]), (3.5, [43, 50, 55, 58]), (5.5, [45, 52, 57, 61])]
for i, (t0, ch) in enumerate(prog):
    d = (prog[i + 1][0] if i + 1 < len(prog) else 7.5) - t0 + 0.4
    place(t0, choir(ch, d, 1.0 + 0.25 * i), 1, 0, 0.6)
    place(t0, strings([c - 12 for c in ch] + ch, d, trem=(12 if t0 >= 3.5 else 0), g=1 + 0.3 * i), 1, 0.05, 0.4)
    place(t0, np.sin(2 * np.pi * m2f(ch[0] - 24) * tvec(d)) * adsr(int(d * SR), 0.1, 0.3) * 0.2, 1, 0, 0)
for tt in (1.75, 3.5):
    place(tt, timpani(38 if tt < 3 else 43), 1, -0.1, 0.4)
# heartbeat 3.5-7.5 accelerating + riser
hb = 3.6
step = 0.85
while hb < 7.3:
    for k, gg in ((0, 1.0), (0.17, 0.7)):
        t = tvec(0.35)
        place(hb + k, np.sin(2 * np.pi * np.cumsum(55 + 30 * np.exp(-t * 40)) / SR) * np.exp(-t * 14) * 0.5 * gg, 1, 0, 0.1)
    hb += step; step = max(0.42, step * 0.86)


def riser(d, peak):
    t = tvec(d); nz = rng.normal(0, 1, len(t)); out = np.zeros_like(nz); ch = int(0.02 * SR); zi = None
    for i in range(0, len(nz), ch):
        p = i / len(nz); b, a = signal.butter(2, (300 + 9000 * p ** 2) / (SR / 2))
        if zi is None: zi = np.zeros(2)
        out[i:i + ch], zi = signal.lfilter(b, a, nz[i:i + ch], zi=zi)
    tone = signal.sawtooth(2 * np.pi * np.cumsum(110 * 2 ** (3 * t / d)) / SR) * 0.15
    return (out + lp(tone, 3000)) * (t / d) ** 2.2 * peak


place(5.0, riser(2.5, 0.25), 1, 0, 0.3)
# hard stop of everything epic at 7.5 (record scratch)
CUT = int(7.5 * SR)
L[CUT:] = 0; R[CUT:] = 0; SEND[CUT:] = 0


# ---------- COMEDY SFX ----------
def scratch():
    """record scratch: noisy tone with fast back-and-forth pitch (platter motion)."""
    t = tvec(0.42)
    motion = np.concatenate([np.linspace(1, -1.6, int(0.16 * SR)), np.linspace(-1.6, 0.8, int(0.14 * SR)), np.linspace(0.8, 0, len(t) - int(0.30 * SR))])
    f = 900 + 1400 * motion
    ph = 2 * np.pi * np.cumsum(np.abs(f)) / SR
    nz = rng.normal(0, 1, len(t))
    s = np.sign(np.sin(ph)) * 0.25 + bp(nz, 1200, 6000) * 0.8
    s = s * (0.4 + 0.6 * np.abs(motion) / 1.6) * adsr(len(t), 0.003, 0.05)
    return bp(s, 300, 7000) * 0.6


def boom():
    """deep cinematic 'boom' for the crash zoom."""
    t = tvec(2.2)
    s = np.sin(2 * np.pi * np.cumsum(42 + 70 * np.exp(-t * 9)) / SR)
    s = np.tanh(3.0 * s) * np.exp(-t * 2.0)
    s += bp(rng.normal(0, 1, len(t)), 60, 400) * np.exp(-t * 18) * 0.4
    return s * 0.42


def whoosh(d=0.35, g=0.3):
    t = tvec(d); nz = rng.normal(0, 1, len(t))
    return bp(nz, 400, 4000) * np.sin(np.pi * t / d) ** 2 * g


def rewind(d=0.5):
    """tape rewind: rapid descending chirps."""
    t = tvec(d); f = 2400 * (1 - 0.6 * (t % 0.0625) / 0.0625) * (1.2 - 0.4 * t / d)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + bp(rng.normal(0, 1, len(t)), 2000, 8000) * 0.2
    return s * adsr(len(t), 0.01, 0.05) * 0.5


def trombone(m, d, wah=True, vib=False):
    t = tvec(d); f = m2f(m) * np.ones_like(t) * (1 + (0.012 * np.sin(2 * np.pi * 6 * t) * np.clip((t - 0.3) / 0.3, 0, 1) if vib else 0))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 12))
    if wah:  # mute opening -> "wah"
        out = np.zeros_like(s); ch = int(0.01 * SR); zi = None
        for i in range(0, len(s), ch):
            p = i / len(s); b, a = signal.butter(2, (350 + 1800 * np.sin(np.pi * min(1, p * 1.3)) ** 0.8) / (SR / 2))
            if zi is None: zi = np.zeros(2)
            out[i:i + ch], zi = signal.lfilter(b, a, s[i:i + ch], zi=zi)
        s = out
    return s * adsr(len(t), 0.04, 0.12) * 0.16


def shutter():
    t = tvec(0.12); nz = rng.normal(0, 1, len(t))
    a = bp(nz, 1500, 9000) * np.exp(-t * 80)
    b2 = np.zeros_like(a); i = int(0.055 * SR); b2[i:] = bp(nz[: len(a) - i], 1500, 9000) * np.exp(-t[: len(a) - i] * 70)
    return (a + b2) * 0.5


place(7.5, scratch(), 1, 0, 0.05)
place(10.62, whoosh(0.12, 0.25), 1, 0, 0.1)
place(10.7, boom(), 1, 0, 0.35)
place(12.48, rewind(0.55), 1, 0, 0.1)
# sad trombone during the replay: wah - wah - wah - waaaah
for t0, m, d, vb in ((13.25, 58, 0.55, False), (13.9, 57, 0.55, False), (14.55, 56, 0.55, False), (15.2, 55, 0.95, True)):
    place(t0, trombone(m, d, vib=vb), 1, 0.1, 0.25)
# freeze frame: shutter + epic choir callback (deadpan seriousness returns)
place(16.0, shutter(), 1, 0, 0.1)
place(16.0, braam(3.5, 38) * 0.6, 1, 0, 0.6)
place(16.0, choir([50, 57, 62, 65], 4.0, 0.9), 1, 0, 0.6)
place(16.0, timpani(38, 0.9), 1, 0, 0.4)

# reverb
irn = int(2.6 * SR); t = np.arange(irn) / SR
ir = rng.normal(0, 1, (irn, 2)) * np.exp(-t / 0.7)[:, None]
ir = lp(ir.T, 6000).T
ir /= np.sqrt((ir ** 2).sum(0))
wl = signal.fftconvolve(SEND, ir[:, 0])[:N]; wr = signal.fftconvolve(SEND, ir[:, 1])[:N]
outL = L + 0.6 * wl; outR = R + 0.6 * wr
# the reverb tail must also be cut by the scratch
tt = np.arange(N) / SR
gate = np.where((tt >= 7.5) & (tt < 7.92), 0.0, 1.0)
k0, k1 = int(7.5 * SR), int(7.92 * SR)
outL[k0:k1] = L[k0:k1]; outR[k0:k1] = R[k0:k1]  # dry scratch only
fade = np.where(tt > 19.4, np.clip(1 - (tt - 19.4) / 0.6, 0, 1), 1)
st = np.stack([outL * fade, outR * fade], 1)
st = st / np.abs(st).max() * 0.89
wavfile.write("music_sfx.wav", SR, st.astype(np.float32))
print("ok")
