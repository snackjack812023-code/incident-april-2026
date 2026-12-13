"""Original chill / cinematic travel score, synthesised from scratch (royalty-free).
120 BPM (beat = 0.5 s, bar = 2 s) so every edit point on the 0.5 s grid is on-beat.
Output: 48 kHz stereo WAV, exactly 106 s.
"""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
DUR = 60.0
N = int(SR * DUR)
BEAT = 0.5
rng = np.random.default_rng(7)

L = np.zeros(N, np.float32)
R = np.zeros(N, np.float32)
busL = {k: np.zeros(N, np.float32) for k in ("pad", "keys", "bass", "drums", "lead", "fx")}
busR = {k: np.zeros(N, np.float32) for k in busL}


def m2f(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(bus, start, sig, pan=0.0, gain=1.0):
    i = int(start * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    lg = np.cos((pan + 1) * np.pi / 4)
    rg = np.sin((pan + 1) * np.pi / 4)
    busL[bus][i : i + len(sig)] += sig * lg * 1.414
    busR[bus][i : i + len(sig)] += sig * rg * 1.414


def env(n, a, d, s, r, total):
    """ADSR envelope in seconds; total = note length incl release."""
    t = np.arange(n) / SR
    e = np.ones(n)
    e = np.where(t < a, t / max(a, 1e-4), e)
    dd = (t >= a) & (t < a + d)
    e = np.where(dd, 1 - (1 - s) * (t - a) / max(d, 1e-4), e)
    e = np.where(t >= a + d, s, e)
    rel = total - r
    e = np.where(t >= rel, e * np.clip(1 - (t - rel) / max(r, 1e-4), 0, 1), e)
    return e


# ---------------- harmony ----------------
CHORDS = [  # Dmaj9, Bm9, Gmaj9, Asus(add9)
    [50, 57, 61, 64, 66],
    [47, 54, 57, 61, 62],
    [43, 50, 54, 57, 59],
    [45, 52, 55, 59, 62],
]
ROOTS = [38, 35, 31, 33]


def chord_at(t):
    return int(t // 2.0) % 4


# ---------------- instruments ----------------
def pad_note(m, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = m2f(m)
    s = np.zeros(n)
    for det in (-0.09, 0.0, 0.11):
        ff = f * 2 ** (det / 12)
        s += signal.sawtooth(2 * np.pi * ff * t + rng.uniform(0, 6))
    b, a = signal.butter(2, 1400 / (SR / 2))
    s = signal.lfilter(b, a, s)
    return (s * env(n, 0.9, 0.5, 0.8, 1.2, dur) * 0.06).astype(np.float32)


def keys_note(m, dur, vel=1.0):
    """Soft electric-piano tone."""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = m2f(m)
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6)
    s += 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 12)
    s *= 1 + 0.08 * np.sin(2 * np.pi * 4.5 * t)  # tremolo
    e = np.exp(-t * 1.6) * env(n, 0.005, 0.0, 1.0, 0.25, dur)
    return (s * e * 0.12 * vel).astype(np.float32)


def pluck(m, dur=0.6, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = m2f(m)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 14)
    s += 0.2 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 25)
    e = np.exp(-t * 7) * env(n, 0.003, 0, 1, 0.05, dur)
    return (s * e * 0.07 * vel).astype(np.float32)


def bell(m, dur=1.4, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = m2f(m)
    s = np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 5))
    e = np.exp(-t * 2.6) * env(n, 0.01, 0, 1, 0.2, dur)
    return (s * e * 0.075 * vel).astype(np.float32)


def bass_note(m, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = m2f(m)
    s = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    s = np.tanh(s * 1.3)
    return (s * env(n, 0.01, 0.2, 0.75, 0.12, dur) * 0.16).astype(np.float32)


def kick():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    ph = 2 * np.pi * np.cumsum(46 + 90 * np.exp(-t * 32)) / SR
    s = np.sin(ph) * np.exp(-t * 7)
    s[: int(0.003 * SR)] += rng.normal(0, 0.3, int(0.003 * SR))
    return (s * 0.42).astype(np.float32)


def rim():
    n = int(0.3 * SR)
    t = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    b, a = signal.butter(2, [900 / (SR / 2), 5000 / (SR / 2)], "band")
    s = signal.lfilter(b, a, nz) * np.exp(-t * 22) + 0.4 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 30)
    return (s * 0.16).astype(np.float32)


def shaker(vel):
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    b, a = signal.butter(2, 6500 / (SR / 2), "high")
    s = signal.lfilter(b, a, nz) * np.exp(-t * 55) * np.minimum(1, t / 0.006)
    return (s * 0.035 * vel).astype(np.float32)


def openhat():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    b, a = signal.butter(2, 8000 / (SR / 2), "high")
    return (signal.lfilter(b, a, nz) * np.exp(-t * 9) * 0.03).astype(np.float32)


def riser(dur, peak=0.12):
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    out = np.zeros(n)
    # time-varying band: process in chunks with rising cutoff
    ch = int(0.05 * SR)
    zi = None
    for i in range(0, n, ch):
        p = i / n
        fc = 400 + 7000 * p ** 2
        b, a = signal.butter(2, min(fc, 20000) / (SR / 2))
        if zi is None:
            zi = signal.lfilter_zi(b, a) * 0
        seg, zi = signal.lfilter(b, a, nz[i : i + ch], zi=zi)
        out[i : i + ch] = seg
    e = (t / dur) ** 2.2
    return (out * e * peak).astype(np.float32)


def whoosh(dur=0.8, peak=0.08):
    n = int(dur * SR)
    t = np.arange(n) / SR
    nz = rng.normal(0, 1, n)
    b, a = signal.butter(2, [300 / (SR / 2), 3500 / (SR / 2)], "band")
    s = signal.lfilter(b, a, nz)
    e = np.sin(np.pi * t / dur) ** 2
    return (s * e * peak).astype(np.float32)


def impact():
    n = int(2.5 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * np.cumsum(38 + 30 * np.exp(-t * 8)) / SR) * np.exp(-t * 2.2)
    return (s * 0.28).astype(np.float32)



# ---------------- arrangement (v2: 60 s, mood follows each location) ----------------
# 0-3.5 hook | 3.5-11.5 ride | 11.5-31.5 Khao Takiab | 31.5-36.5 horse | 36.5-43.5 market
# 43.5-48.5 station (vintage filter) | 48.5-60 sunrise (drums out, decrescendo)
END_MUSIC = 58.0
kick_times = []

def kk(t, g=1.0):
    add("drums", t, kick() * g); kick_times.append(t)

# pads whole piece
for bar_t in np.arange(0, END_MUSIC, 2.0):
    c = CHORDS[chord_at(bar_t)]
    for i, m in enumerate(c[1:]):
        add("pad", bar_t, pad_note(m, 2.6), pan=(-0.5 + i * 0.33), gain=(1.15 if bar_t >= 48 else 1.0))
# keys stabs (sparser at sunrise)
for bar_t in np.arange(0, END_MUSIC, 2.0):
    c = CHORDS[chord_at(bar_t)]
    offs = ((0.0, 1.4, 1.0),) if (31.5 <= bar_t < 36.5 or bar_t >= 48) else ((0.0, 1.2, 1.0), (0.75, 1.2, 0.55))
    for off, dur, vv in offs:
        for m in c[1:]:
            add("keys", bar_t + off, keys_note(m, dur, vv), pan=0.1)
# arp plucks: ride, beach, market (not on horse / station / sunrise-end)
ARP = [0, 2, 3, 4, 3, 2, 1, 2]
for t0 in np.arange(3.5, 52.0, 0.25):
    if 31.5 <= t0 < 36.5:
        continue
    c = CHORDS[chord_at(t0)]
    k = int(round(t0 / 0.25)) % 8
    vel = (1.0 if k % 2 == 0 else 0.6) * (0.75 if 11.5 <= t0 < 31.5 else 1.0) * (max(0, 1 - (t0 - 48.5) / 3.5) if t0 >= 48.5 else 1)
    add("keys", t0, pluck(c[1:][ARP[k] % 4] + 12, 0.6, vel), pan=(-0.45 if k % 2 else 0.45))
# bass
for bar_t in np.arange(3.5 - 1.5, 48.0, 2.0):
    bar_t = max(bar_t, 3.5)
    r = ROOTS[chord_at(bar_t)]
    if 3.5 <= bar_t < 11.5 or 36.5 <= bar_t < 43.5:  # driving 8ths
        for j in range(4):
            add("bass", bar_t + j * 0.5, bass_note(r if j % 2 == 0 else r + 12, 0.42), gain=0.9)
    elif not (31.5 <= bar_t < 36.5):
        add("bass", bar_t, bass_note(r, 0.95)); add("bass", bar_t + 1.5, bass_note(r, 0.45))
# drums
for b in np.arange(3.5, 48.5, 0.5):        # b = every beat
    beat = int(round((b) / 0.5)) % 4
    if 3.5 <= b < 11.5 or 36.5 <= b < 43.5:   # energetic: kick 1&3, rim 2&4, 16th shaker
        if beat in (0, 2): kk(b)
        if beat in (1, 3): add("drums", b, rim(), pan=0.05)
        for j in range(2):
            add("drums", b + j * 0.25, shaker(1.0 if j == 0 else 0.6), pan=0.35)
        if beat == 3 and 36.5 <= b: add("drums", b + 0.25, openhat(), pan=-0.3)
    elif 11.5 <= b < 31.5 or 43.5 <= b < 48.5:  # relaxed half-time
        if beat == 0: kk(b, 0.85)
        if beat == 2: add("drums", b, rim() * 0.8, pan=0.05)
        add("drums", b, shaker(0.7), pan=0.35)
    elif 31.5 <= b < 36.5:                      # horse: only a soft shaker pulse
        add("drums", b, shaker(0.45), pan=0.3)
# bells / melody
MOT = [(0, 78, 2), (2, 76, 1), (3, 74, 1), (4, 71, 2), (6, 69, 2)]
for b, m, d in MOT:                          # hook motif
    add("lead", 0.0 + b * BEAT * 0.5 if False else b * 0.5 * 0.85, bell(m, 1.6, 0.8), pan=-0.1)
for t0, m in ((11.5, 81), (15.0, 78), (18.0, 76), (21.0, 74), (24.0, 78), (27.5, 76)):
    add("lead", t0, bell(m, 1.8, 0.7), pan=0.25)
for b, m, d in [(0, 74, 2), (2, 76, 2), (4, 78, 3), (7, 81, 3)]:   # horse: slow melody
    add("lead", 31.5 + b * 0.5, bell(m, 2.2, 0.85), pan=-0.15)
for i, (b, m) in enumerate([(0, 78), (2, 76), (4, 74), (8, 71), (12, 69), (16, 74)]):  # sunrise
    add("lead", 48.5 + b * 0.5, bell(m, 2.6, 0.8 - i * 0.07), pan=-0.1)
# FX
add("fx", 0.0, impact() * 0.8)
add("fx", 9.5, riser(2.0, 0.08)); add("fx", 11.5, impact() * 0.7)
add("fx", 34.5, riser(2.0, 0.07)); add("fx", 36.5, impact() * 0.6)
for tb in (3.5, 24.0, 31.5, 43.5, 48.5, 53.5):
    add("fx", tb - 0.4, whoosh(0.8, 0.045))
for m in CHORDS[0]:
    add("keys", 56.0, keys_note(m + 12 if m < 55 else m, 4.0, 0.7), pan=0.0)

# ---------------- mix ----------------
# sidechain ducking on pads/bass/keys from kicks
duck = np.ones(N, np.float32)
dl = int(0.35 * SR)
shape = 1 - 0.35 * np.exp(-np.arange(dl) / SR * 9)
for k in kick_times:
    i = int(k * SR)
    j = min(N, i + dl)
    duck[i:j] = np.minimum(duck[i:j], shape[: j - i])

gains = {"pad": 0.85, "keys": 0.8, "bass": 1.0, "drums": 0.9, "lead": 0.85, "fx": 1.0}
dry_L = np.zeros(N, np.float32)
dry_R = np.zeros(N, np.float32)
send_L = np.zeros(N, np.float32)
send_R = np.zeros(N, np.float32)
sends = {"pad": 0.5, "keys": 0.35, "bass": 0.0, "drums": 0.12, "lead": 0.55, "fx": 0.4}
for k in busL:
    gl = busL[k] * gains[k]
    gr = busR[k] * gains[k]
    if k in ("pad", "keys", "bass"):
        gl = gl * duck
        gr = gr * duck
    dry_L += gl
    dry_R += gr
    send_L += gl * sends[k]
    send_R += gr * sends[k]

# reverb: decorrelated exponential noise IR
irn = int(3.0 * SR)
t = np.arange(irn) / SR
irL = rng.normal(0, 1, irn) * np.exp(-t / 0.75)
irR = rng.normal(0, 1, irn) * np.exp(-t / 0.75)
b, a = signal.butter(1, 6000 / (SR / 2))
irL = signal.lfilter(b, a, irL)
irR = signal.lfilter(b, a, irR)
pre = int(0.025 * SR)
irL = np.concatenate([np.zeros(pre), irL]) / np.sqrt(np.sum(irL ** 2))
irR = np.concatenate([np.zeros(pre), irR]) / np.sqrt(np.sum(irR ** 2))
wetL = signal.fftconvolve(send_L, irL)[:N]
wetR = signal.fftconvolve(send_R, irR)[:N]


outR = dry_R + 0.55 * wetR

outL = dry_L + 0.55 * wetL
outR = dry_R + 0.55 * wetR
tt = np.arange(N) / SR
# station: vintage "old radio" band-limit, crossfaded in/out
b, a = signal.butter(2, [350 / (SR / 2), 3200 / (SR / 2)], "band")
vL = signal.lfilter(b, a, outL) * 1.6; vR = signal.lfilter(b, a, outR) * 1.6
k = np.clip((tt - 43.3) / 0.4, 0, 1) * np.clip((48.7 - tt) / 0.4, 0, 1)
outL = outL * (1 - k) + vL * k; outR = outR * (1 - k) + vR * k
# sunrise decrescendo + final fade
master = np.clip(tt / 0.03, 0, 1)
master *= np.where(tt > 48.5, 1 - 0.35 * np.clip((tt - 48.5) / 6.5, 0, 1), 1)
master *= np.where(tt > 55.5, np.clip(1 - (tt - 55.5) / 4.5, 0, 1) ** 1.6, 1)
outL *= master; outR *= master
st = np.stack([outL, outR], 1)
st = np.tanh(st / np.max(np.abs(st)) * 1.2) / np.tanh(1.2) * 0.89
wavfile.write(sys.argv[1], SR, st.astype(np.float32))
print("ok", st.shape)
