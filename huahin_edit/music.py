"""Original chill / cinematic travel score, synthesised from scratch (royalty-free).
120 BPM (beat = 0.5 s, bar = 2 s) so every edit point on the 0.5 s grid is on-beat.
Output: 48 kHz stereo WAV, exactly 106 s.
"""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
DUR = 106.0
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


# ---------------- arrangement ----------------
END_MUSIC = 104.0  # last chord rings out to 106

# Pads: whole song, chord per bar
for bar_t in np.arange(0, END_MUSIC, 2.0):
    c = CHORDS[chord_at(bar_t)]
    for i, m in enumerate(c[1:]):
        add("pad", bar_t, pad_note(m, 2.6), pan=(-0.5 + i * 0.33))

# Keys: chord stabs on beat 1 and the "and" of 2 (gentle syncopation)
for bar_t in np.arange(0, END_MUSIC, 2.0):
    c = CHORDS[chord_at(bar_t)]
    v = 0.7 if bar_t < 8 else 1.0
    for off, dur, vv in ((0.0, 1.2, 1.0), (0.75, 1.2, 0.6)):
        for m in c[1:]:
            add("keys", bar_t + off, keys_note(m, dur, v * vv), pan=0.1)

# Arp plucks: 8ths from 8s onward (lighter during 30-45)
ARP = [0, 2, 3, 4, 3, 2, 1, 2]
for t0 in np.arange(8.0, 100.0, 0.25):
    c = CHORDS[chord_at(t0)]
    k = int(round(t0 / 0.25)) % 8
    m = c[1:][ARP[k] % 4] + 12
    vel = 1.0 if k % 2 == 0 else 0.6
    if 36 <= t0 < 45:
        vel *= 0.7
    if t0 >= 58:
        vel *= 1.1
    add("keys", t0, pluck(m, 0.6, vel), pan=(-0.45 if k % 2 else 0.45))

# Bass from 8s
for bar_t in np.arange(8.0, 100.0, 2.0):
    r = ROOTS[chord_at(bar_t)]
    add("bass", bar_t, bass_note(r, 0.95))
    add("bass", bar_t + 1.25, bass_note(r + 12 if bar_t >= 58 else r, 0.45))
    add("bass", bar_t + 1.5, bass_note(r, 0.45))

# Drums: half-time groove 8-100 (kick 1 + "and of 2", rim on 3), shaker 16ths
kick_times = []
for bar_t in np.arange(8.0, 100.0, 2.0):
    kt = [bar_t, bar_t + 1.25] if bar_t >= 45 else [bar_t]
    if bar_t >= 58:
        kt.append(bar_t + 0.75)
    for k in kt:
        add("drums", k, kick())
        kick_times.append(k)
    add("drums", bar_t + 1.0, rim(), pan=0.05)
    for j in range(8 if bar_t < 30 else 16 if bar_t >= 45 else 8):
        step = 2.0 / (8 if bar_t < 30 or 30 <= bar_t < 45 else 16)
        v = 1.0 if j % 2 == 0 else 0.55
        add("drums", bar_t + j * step, shaker(v), pan=0.35)
    if bar_t >= 58:
        add("drums", bar_t + 0.5, openhat(), pan=-0.3)
        add("drums", bar_t + 1.5, openhat(), pan=-0.3)
# intro tick on the pool (0-8): soft shaker only on 4ths after 3s
for t0 in np.arange(3.0, 8.0, 0.5):
    add("drums", t0, shaker(0.7), pan=0.3)

# Lead bell melody in the station section (58-98), D major pentatonic motif
MOTIF = [  # (beat offset within 16-beat phrase, midi, beats)
    (0, 78, 2), (2, 76, 1), (3, 74, 1), (5, 71, 1), (6, 69, 2),
    (8, 71, 2), (10, 74, 2), (12, 76, 3),
]
MOTIF2 = [(0, 78, 2), (2, 81, 2), (4, 78, 1), (5, 76, 1), (6, 74, 2),
          (8, 76, 2), (10, 74, 1), (11, 71, 1), (12, 74, 4)]
for i, ph in enumerate(np.arange(58.0, 98.0, 8.0)):
    mot = MOTIF if i % 2 == 0 else MOTIF2
    for b, m, d in mot:
        add("lead", ph + b * BEAT, bell(m, max(1.2, d * BEAT + 0.6), 0.9), pan=-0.15)
# sparse bell accents in day section
for t0, m in ((14.5, 78), (19.0, 76), (23.0, 74), (30.0, 81), (36.0, 74), (45.0, 76), (51.0, 78)):
    add("lead", t0, bell(m, 1.6, 0.7), pan=0.25)

# FX: risers into big moments, whooshes on transitions, impacts on drops
add("fx", 5.0, riser(3.0, 0.09))
add("fx", 54.0, riser(4.0, 0.11))
add("fx", 8.0, impact())
add("fx", 58.0, impact())
for tb in (3.0, 23.0, 30.0, 36.0, 45.0, 71.0, 83.0, 99.0):
    add("fx", tb - 0.4, whoosh(0.8, 0.05))

# Final ring-out chord 100-106
for m in CHORDS[0]:
    add("keys", 100.0, keys_note(m + 12 if m < 55 else m, 6.0, 0.8), pan=0.0)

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

outL = dry_L + 0.55 * wetL
outR = dry_R + 0.55 * wetR

# intro filter: low-pass the first 8 s (opens up on the beach reveal)
def lp_sweep(x):
    y = x.copy()
    ch = int(0.05 * SR)
    zi = None
    end = int(8.0 * SR)
    for i in range(0, end, ch):
        p = i / end
        fc = 900 + 9000 * p ** 3
        b, a = signal.butter(2, fc / (SR / 2))
        if zi is None:
            zi = signal.lfilter_zi(b, a) * x[0]
        y[i : i + ch], zi = signal.lfilter(b, a, x[i : i + ch], zi=zi)
    return y

outL = lp_sweep(outL)
outR = lp_sweep(outR)

# master fade-in / fade-out
tt = np.arange(N) / SR
master = np.clip(tt / 1.2, 0, 1) * np.where(tt > 101.5, np.clip(1 - (tt - 101.5) / 4.5, 0, 1) ** 1.5, 1)
outL *= master
outR *= master
st = np.stack([outL, outR], 1)
st = np.tanh(st / np.max(np.abs(st)) * 1.2) / np.tanh(1.2) * 0.89
wavfile.write(sys.argv[1], SR, st.astype(np.float32))
print("ok", st.shape)
