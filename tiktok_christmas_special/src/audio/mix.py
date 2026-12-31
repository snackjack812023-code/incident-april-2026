#!/usr/bin/env python3
"""Voice chain + ducked music + SFX -> master at -14 LUFS / -1.5 dBTP; prints speech-vs-bed QC."""
import numpy as np, json, wave, sys
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from loud import lufs, short_term, true_peak_db, SR

TOTAL = 58.0
n = int(round(TOTAL * SR))
t = np.arange(n) / SR
vo = np.load('../vo/vo48.npy').astype(np.float64); vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
mus = np.load('music.npy').astype(np.float64)[:, :n]
sfx = np.load('sfx.npy').astype(np.float64)[:, :n]
parts = json.load(open('../vo/parts.json'))['parts']


def sos(kind, f, order=2):
    return signal.butter(order, f, kind, fs=SR, output='sos')


# ---- voice: HPF, gentle RMS compression, presence lift ----
vo = signal.sosfilt(sos('highpass', 75), vo)
env = np.sqrt(signal.lfilter([1 - np.exp(-1 / (0.012 * SR))], [1, -np.exp(-1 / (0.012 * SR))], vo ** 2) + 1e-12)
thr = 10 ** (-24 / 20) * 0.5 / 0.5
over = np.maximum(env / thr, 1.0)
gr_db = -20 * np.log10(over) * (1 - 1 / 2.2)
gr_db = uniform_filter1d(gr_db, int(0.02 * SR))
vo = vo * 10 ** (gr_db / 20)
b, a = signal.iirpeak(3200, 1.2, fs=SR)
vo = vo + 0.18 * signal.lfilter(b, a, vo)
for p in parts:
    if p['id'] in ('N15', 'S1', 'E3a'):
        i0, i1 = int((p['t0'] - 0.02) * SR), int((p['t1'] + 0.02) * SR); vo[i0:i1] *= 10 ** ((2.5 if p['id'] == 'E3a' else 2.0) / 20)
V = np.vstack([vo, vo])
V *= 10 ** ((-15.0 - lufs(V)) / 20)

# ---- speech mask -> ducking envelope ----
mask = np.zeros(n)
for p in parts:
    mask[max(0, int((p['t0'] - 0.05) * SR)):int((p['t1'] + 0.12) * SR)] = 1
duck = np.clip(uniform_filter1d(mask, int(0.16 * SR)), 0, 1)

# ---- music: section balance automation (dB) ----
knots = [(0.0, -1.0), (0.55, -2.5), (8.7, -2.5), (8.72, -3.5), (9.4, -3.5), (9.6, 0.0), (12.6, 0.0), (12.7, 0.0), (21.0, 0.5), (23.35, -0.5), (23.45, 0.0), (26.35, 0.0), (26.4, -5.0), (27.6, -4.0), (27.75, 3.5), (37.8, 3.5),
         (37.85, 0.0), (38.95, 0.0), (39.0, 0.8), (49.05, 0.8), (49.1, 4.5), (53.75, 4.5), (53.8, 1.8), (58.0, 1.8)]
auto = np.interp(t, [k[0] for k in knots], [k[1] for k in knots])
MUS_GAIN_DB = 1.0
DUCK_DB = 10.5
g_m = 10 ** ((auto + MUS_GAIN_DB - DUCK_DB * duck) / 20)
# extra mid-band dip (1–5 kHz) under speech for clarity
mid = signal.sosfilt(sos('bandpass', [1000, 5000]), mus, axis=1)
M = mus * g_m - mid * g_m * (1 - 10 ** (-3.5 * duck / 20))

# ---- sfx ----
SFX_GAIN_DB = 2.0
S = sfx * 10 ** ((SFX_GAIN_DB - 7.0 * duck) / 20)

mix = V + M + S
mix = signal.sosfilt(sos('highpass', 28), mix, axis=1)


def limiter(x, ceil_db=-1.5, hold=0.008):
    c = 10 ** (ceil_db / 20)
    up = signal.resample_poly(x, 4, 1, axis=1)
    pk = np.max(np.abs(up), axis=0)
    pk = pk[:x.shape[1] * 4].reshape(-1, 4).max(axis=1)
    req = 20 * np.log10(np.maximum(pk / c, 1.0))
    L = int(hold * SR)
    held = maximum_filter1d(req, size=2 * L + 1)
    sm = uniform_filter1d(held, size=L + 1)
    return x * 10 ** (-sm / 20), float(req.max())


for it in range(3):
    Lm = lufs(mix); mix *= 10 ** ((-14.0 - Lm) / 20)
    mix, maxred = limiter(mix)
fl = lufs(mix); tp = true_peak_db(mix)
print('MASTER  integrated %.2f LUFS   true peak %.2f dBTP   max limiter reduction %.1f dB' % (fl, tp, maxred))

# ---- QC: speech vs bed per line ----
Vf = V * 10 ** ((-14.0 - Lm) / 20)
bed = (M + S) * 10 ** ((-14.0 - Lm) / 20)
worst = 99; rows = []
for p in parts:
    a, b = p['t0'], p['t1']
    i0, i1 = int(a * SR), int(b * SR)
    if i1 - i0 < int(0.45 * SR):
        pad = (int(0.45 * SR) - (i1 - i0)) // 2 + 1; i0 -= pad; i1 += pad
    lv = lufs(Vf[:, i0:i1]); lb = lufs(bed[:, i0:i1])
    k = 10 ** ((-14.0 - Lm) / 20); lmu = lufs(M[:, i0:i1] * k); lsf = lufs(S[:, i0:i1] * k)
    rows.append((p['id'], lv, lb, lv - lb, lmu, lsf)); worst = min(worst, lv - lb)
for r in rows:
    print('%-4s voice %6.1f  bed %6.1f  diff %5.1f LU   (music %6.1f  sfx %6.1f)' % r)
print('WORST speech-to-bed %.1f LU' % worst)
json.dump({'lufs': fl, 'tp': tp, 'rows': rows, 'worst': worst}, open('qc_audio.json', 'w'), indent=1)

d = (np.random.default_rng(1).random(mix.shape) - np.random.default_rng(2).random(mix.shape)) / 32768
pcm = (np.clip(mix + d, -1, 1) * 32767).astype(np.int16).T
with wave.open('mix.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
