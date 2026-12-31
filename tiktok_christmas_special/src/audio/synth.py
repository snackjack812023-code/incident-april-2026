"""Small additive-synthesis instrument kit (48 kHz, numpy). Every function returns a mono float array."""
import numpy as np
from scipy import signal

SR = 48000
NOTE = {'C': 0, 'C#': 1, 'Db': 1, 'D': 2, 'D#': 3, 'Eb': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'A#': 10, 'Bb': 10, 'B': 11}


def n2m(s):
    return 12 * (int(s[-1]) + 1) + NOTE[s[:-1]]


def nf(s):
    """'A4' -> 440.0 ; numbers pass through as Hz"""
    if isinstance(s, (int, float)):
        return float(s)
    return 440.0 * 2 ** ((n2m(s) - 69) / 12)


def tvec(n):
    return np.arange(n) / SR


def ar_env(n, att, dur, rel, curve=2.0):
    """attack-sustain-release envelope; dur = time the key is held (s)"""
    t = tvec(n)
    a = np.clip(t / max(att, 1e-4), 0, 1) ** (1 / curve) if att > 0 else np.ones(n)
    r = np.clip(1 - (t - dur) / max(rel, 1e-4), 0, 1) ** curve
    return a * r


def _harm_sum(ph, weights):
    out = np.zeros_like(ph)
    for k, w in enumerate(weights, start=1):
        if w > 1e-5:
            out += w * np.sin(k * ph)
    return out


def _vib_freq(f, n, rng, depth=0.10, rate=5.3, delay=0.25):
    t = tvec(n)
    d = np.clip((t - delay) / 0.4, 0, 1) * depth
    return f * 2 ** (d * np.sin(2 * np.pi * (rate + rng.uniform(-0.4, 0.4)) * t + rng.uniform(0, 6.28)) / 12)


def strings(f, dur, att=0.25, rel=0.5, bright=3200, voices=4, det=8, vib=0.10, seed=0, scoop=0.0):
    f = nf(f); rng = np.random.default_rng(seed)
    n = int((dur + rel) * SR) + 1; out = np.zeros(n)
    for v in range(voices):
        cents = (v - (voices - 1) / 2) * det / max(1, (voices - 1) / 2) + rng.normal(0, 1.5)
        fv = f * 2 ** (cents / 1200)
        fi = _vib_freq(fv, n, rng, vib)
        if scoop:
            fi = fi * 2 ** (-scoop * np.exp(-tvec(n) / 0.05) / 12)
        ph = 2 * np.pi * np.cumsum(fi) / SR + rng.uniform(0, 6.28)
        K = int(min(48, 11000 / fv))
        k = np.arange(1, K + 1)
        w = (1 / k) / np.sqrt(1 + (k * fv / bright) ** 4)
        out += _harm_sum(ph, w)
    out /= voices
    return out * ar_env(n, att, dur, rel)


def brass(f, dur, att=0.05, rel=0.2, bright=2200, seed=0, voices=2, vib=0.06):
    f = nf(f); rng = np.random.default_rng(seed + 11)
    n = int((dur + rel) * SR) + 1; t = tvec(n); out = np.zeros(n)
    env = ar_env(n, att, dur, rel)
    fc = 500 + bright * (0.35 + 0.65 * np.clip(env * (1.15 - 0.35 * np.clip(t / 0.4, 0, 1)), 0, 1))
    for v in range(voices):
        fv = f * 2 ** ((v - (voices - 1) / 2) * 5 / 1200)
        fi = _vib_freq(fv, n, rng, vib, delay=0.35) * 2 ** (-0.35 * np.exp(-t / 0.035) / 12)
        ph = 2 * np.pi * np.cumsum(fi) / SR + rng.uniform(0, 6.28)
        K = int(min(36, 9000 / fv))
        for k in range(1, K + 1):
            w = (1 / k) / np.sqrt(1 + (k * fv / fc) ** 4)
            out += w * np.sin(k * ph)
    return out / voices * env


FORMANTS = {
    'a': [(800, 80, 1.0), (1150, 90, 0.50), (2900, 120, 0.22), (3900, 130, 0.10)],
    'o': [(450, 70, 1.0), (800, 80, 0.30), (2830, 100, 0.10), (3500, 120, 0.05)],
    'u': [(350, 60, 1.0), (600, 70, 0.10), (2700, 100, 0.03)],
}


def choir(f, dur, vowel='a', att=0.4, rel=0.7, voices=5, seed=0, breath=0.04):
    f = nf(f); rng = np.random.default_rng(seed + 23)
    n = int((dur + rel) * SR) + 1; out = np.zeros(n)
    fm = FORMANTS[vowel]
    for v in range(voices):
        fv = f * 2 ** (rng.normal(0, 7) / 1200)
        fi = _vib_freq(fv, n, rng, 0.18, rate=5.0, delay=0.15)
        ph = 2 * np.pi * np.cumsum(fi) / SR + rng.uniform(0, 6.28)
        K = int(min(40, 6000 / fv))
        w = []
        for k in range(1, K + 1):
            fk = k * fv
            g = sum(a / (1 + ((fk - F) / B) ** 2) for F, B, a in fm) + 0.02
            w.append(g / np.sqrt(k))
        out += _harm_sum(ph, np.array(w))
    out /= voices
    if breath:
        nz = rng.standard_normal(n)
        sos = signal.butter(2, [fm[0][0] * 0.8, fm[1][0] * 1.6], 'bandpass', fs=SR, output='sos')
        out += breath * signal.sosfilt(sos, nz)
    return out * ar_env(n, att, dur, rel)


def reed(f, dur, att=0.04, rel=0.15, kind='bassoon', seed=0):
    f = nf(f); rng = np.random.default_rng(seed + 5)
    n = int((dur + rel) * SR) + 1
    fi = _vib_freq(f, n, rng, 0.12, rate=4.8, delay=0.2)
    ph = 2 * np.pi * np.cumsum(fi) / SR
    K = int(min(30, 7000 / f))
    w = []
    for k in range(1, K + 1):
        fk = k * f
        if kind == 'clarinet':
            g = (1.0 if k % 2 else 0.12) / k
        else:
            g = (1 / k ** 0.7) * (1 / (1 + ((fk - 480) / 160) ** 2) + 0.5 / (1 + ((fk - 1150) / 260) ** 2) + 0.05)
        w.append(g)
    return _harm_sum(ph, np.array(w)) * ar_env(n, att, dur, rel)


def pizz(f, amp=1.0, dur=0.6, bright=1.0, seed=0):
    f = nf(f); rng = np.random.default_rng(seed + 31)
    n = int(dur * SR); t = tvec(n); out = np.zeros(n)
    K = int(min(28, 9000 / f))
    for k in range(1, K + 1):
        dec = 5.5 + 2.2 * k * f / 300 / bright
        out += (1 / k ** 1.15) * np.sin(2 * np.pi * k * f * t * (1 + 0.0004 * k * k) + rng.uniform(0, 6.28)) * np.exp(-t * dec)
    out *= np.clip(t / 0.002, 0, 1)
    nz = rng.standard_normal(n) * np.exp(-t / 0.006) * 0.25
    out += signal.sosfilt(signal.butter(2, min(4000, f * 6), fs=SR, output='sos'), nz)
    return amp * out


def harp(f, amp=1.0, dur=2.2, seed=0):
    f = nf(f); rng = np.random.default_rng(seed + 41)
    n = int(dur * SR); t = tvec(n); out = np.zeros(n)
    K = int(min(16, 7000 / f))
    for k in range(1, K + 1):
        out += (1 / k ** 1.6) * np.sin(2 * np.pi * k * f * t + rng.uniform(0, 6.28)) * np.exp(-t * (1.6 + 1.4 * k * f / 500))
    out *= np.clip(t / 0.003, 0, 1)
    return amp * out


def glock(f, amp=1.0, dur=1.8):
    f = nf(f); n = int(dur * SR); t = tvec(n)
    parts = [(1.0, 1.0, 2.0), (2.76, 0.30, 5.5), (5.40, 0.12, 10.0), (8.93, 0.05, 16.0)]
    out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in parts)
    out += 0.15 * np.sin(2 * np.pi * f * 11.3 * t) * np.exp(-t * 60)
    return amp * out * np.clip(t / 0.0008, 0, 1)


def celesta(f, amp=1.0, dur=1.4):
    f = nf(f); n = int(dur * SR); t = tvec(n)
    parts = [(1.0, 1.0, 2.6), (2.0, 0.28, 5.0), (3.0, 0.09, 8.0), (4.18, 0.05, 13.0)]
    out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in parts)
    return amp * out * np.clip(t / 0.001, 0, 1)


def chime(f, amp=1.0, dur=3.5):
    f = nf(f); n = int(dur * SR); t = tvec(n)
    parts = [(0.5, 0.15, 0.9), (1.0, 1.0, 1.1), (2.0, 0.45, 1.6), (3.01, 0.35, 2.1), (4.2, 0.22, 2.8), (5.43, 0.13, 3.6), (6.8, 0.07, 4.6)]
    out = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in parts)
    return amp * out * np.clip(t / 0.001, 0, 1)


def timpani(f, amp=1.0, dur=2.2, seed=0):
    f = nf(f); rng = np.random.default_rng(seed + 51)
    n = int(dur * SR); t = tvec(n)
    glide = 1 + 0.035 * np.exp(-t * 18)
    ph = 2 * np.pi * np.cumsum(f * glide) / SR
    modes = [(1.0, 1.0, 2.4), (1.50, 0.45, 3.4), (1.99, 0.30, 4.2), (2.44, 0.18, 5.2), (2.98, 0.08, 6.5)]
    out = sum(a * np.sin(r * ph) * np.exp(-t * d) for r, a, d in modes)
    nz = signal.sosfilt(signal.butter(2, 260, fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-t / 0.025) * 1.6
    return amp * (out + nz) * np.clip(t / 0.001, 0, 1)


def timp_roll(f, dur, a0=0.2, a1=1.0, rate=17.0, seed=0):
    n = int((dur + 2.0) * SR); out = np.zeros(n); rng = np.random.default_rng(seed + 61)
    k = 0; tt = 0.0
    while tt < dur:
        a = a0 + (a1 - a0) * (tt / dur) ** 1.5
        h = timpani(f, a * rng.uniform(0.75, 1.0), 2.0, seed=k)
        i = int(tt * SR); out[i:i + len(h)] += h[:n - i]
        tt += 1 / rate * rng.uniform(0.9, 1.1); k += 1
    return out * 0.55


def boom(amp=1.0, dur=1.6, f0=95, f1=32, seed=0):
    rng = np.random.default_rng(seed + 71); n = int(dur * SR); t = tvec(n)
    f = f1 + (f0 - f1) * np.exp(-t * 7)
    out = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.6)
    nz = signal.sosfilt(signal.butter(2, 180, fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-t * 9) * 2.0
    return amp * (out + nz) * np.clip(t / 0.002, 0, 1)


def cymbal(dur=3.0, amp=1.0, kind='crash', seed=0):
    rng = np.random.default_rng(seed + 81); n = int(dur * SR); t = tvec(n)
    nz = rng.standard_normal(n)
    hp = signal.sosfilt(signal.butter(2, 3200, 'highpass', fs=SR, output='sos'), nz)
    ring = np.zeros(n)
    for fr in rng.uniform(3500, 9000, 10):
        sos = signal.butter(2, [fr * 0.985, fr * 1.015], 'bandpass', fs=SR, output='sos')
        ring += signal.sosfilt(sos, nz)
    sig = hp * 0.6 + ring * 1.4
    if kind == 'crash':
        env = np.exp(-t * 1.4) * np.clip(t / 0.002, 0, 1)
    elif kind == 'swell':
        env = (t / dur) ** 2.2 * np.clip((dur - t) / 0.02, 0, 1)
    else:  # soft roll
        env = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.5
    return amp * sig * env / 3.0


def snare(amp=1.0, dur=0.35, seed=0, tone=190):
    rng = np.random.default_rng(seed + 91); n = int(dur * SR); t = tvec(n)
    nz = signal.sosfilt(signal.butter(2, [1500, 9000], 'bandpass', fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-t * 18)
    body = np.sin(2 * np.pi * tone * t) * np.exp(-t * 30) * 0.6
    return amp * (nz + body)


def tick(f=1900, amp=1.0, dur=0.08, seed=0):
    rng = np.random.default_rng(seed + 101); n = int(dur * SR); t = tvec(n)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 90) + 0.4 * np.sin(2 * np.pi * f * 2.31 * t) * np.exp(-t * 140)
    s += 0.5 * rng.standard_normal(n) * np.exp(-t * 900)
    return amp * s


_JINGLES = None


def jingle(amp=1.0, var=0):
    """one shake of a small sleigh-bell cluster"""
    global _JINGLES
    if _JINGLES is None:
        _JINGLES = []
        for v in range(8):
            rng = np.random.default_rng(300 + v); n = int(0.35 * SR); t = tvec(n); out = np.zeros(n)
            for b in range(9):
                f = rng.uniform(3200, 7800); off = int(rng.uniform(0, 0.018) * SR); d = rng.uniform(22, 55)
                tt = t[:n - off]
                out[off:] += rng.uniform(0.4, 1.0) * (np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(2 * np.pi * f * 1.48 * tt)) * np.exp(-tt * d)
            nz = signal.sosfilt(signal.butter(2, [4000, 11000], 'bandpass', fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-t * 40) * 0.6
            _JINGLES.append((out + nz) / 6)
    return amp * _JINGLES[var % len(_JINGLES)]


def noise_sweep(dur, f0, f1, amp=1.0, q=1.2, shape='rise-fall', seed=0, peak=0.6):
    """time-varying band-passed noise (whoosh)"""
    rng = np.random.default_rng(seed + 111); n = int(dur * SR); nz = rng.standard_normal(n)
    out = np.zeros(n); blk = 512; zi = None
    for i in range(0, n, blk):
        u = i / max(1, n - 1); fc = f0 * (f1 / f0) ** u
        bw = fc / q
        lo, hi = max(30, fc - bw / 2), min(SR / 2 - 100, fc + bw / 2)
        sos = signal.butter(2, [lo, hi], 'bandpass', fs=SR, output='sos')
        if zi is None:
            zi = signal.sosfilt_zi(sos) * 0
        seg, zi = signal.sosfilt(sos, nz[i:i + blk], zi=zi)
        out[i:i + blk] = seg
    t = np.linspace(0, 1, n)
    if shape == 'rise-fall':
        env = np.where(t < peak, (t / peak) ** 2, ((1 - t) / (1 - peak)) ** 1.5)
    elif shape == 'rise':
        env = t ** 2.5 * np.clip((1 - t) / 0.03, 0, 1)
    else:
        env = (1 - t) ** 2 * np.clip(t / 0.01, 0, 1)
    return amp * out * env * 2.0


def sine_glide(dur, f0, f1, amp=1.0, decay=0.0, harm=(1.0,), curve='exp'):
    n = int(dur * SR); t = tvec(n); u = t / dur
    f = f0 * (f1 / f0) ** u if curve == 'exp' else f0 + (f1 - f0) * u
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(a * np.sin((k + 1) * ph) for k, a in enumerate(harm))
    env = np.clip(t / 0.004, 0, 1) * np.clip((dur - t) / 0.02, 0, 1)
    if decay:
        env = env * np.exp(-t * decay)
    return amp * s * env


def pan2(x, pan):
    th = (pan + 1) * np.pi / 4
    return np.cos(th) * x, np.sin(th) * x


def make_ir(rt60=2.0, predelay=0.018, seed=1, hf_rt=0.45, er=True):
    rng = np.random.default_rng(seed); n = int(rt60 * 1.3 * SR); t = tvec(n)
    irs = []
    for ch in range(2):
        nz = rng.standard_normal(n)
        lo = signal.sosfilt(signal.butter(2, 2500, fs=SR, output='sos'), nz) * np.exp(-6.91 * t / rt60)
        hi = signal.sosfilt(signal.butter(2, 2500, 'highpass', fs=SR, output='sos'), nz) * np.exp(-6.91 * t / (rt60 * hf_rt))
        ir = (lo + 0.6 * hi) * np.clip(t / 0.03, 0, 1)
        pd = int(predelay * SR); ir = np.concatenate([np.zeros(pd), ir])[:n]
        if er:
            for d, a in [(0.011, 0.5), (0.019, 0.35), (0.027, 0.3), (0.041, 0.22), (0.053, 0.16)]:
                k = int((d + rng.uniform(-0.002, 0.002)) * SR); ir[k] += a * (1 if rng.random() > 0.5 else -1) * 3
        irs.append(ir / np.sqrt(np.sum(ir ** 2)))
    return np.array(irs)
