"""Modern production instruments (vectorized): drums, sub bass, pluck, e-piano, saw pad, risers."""
import numpy as np
from scipy import signal
from synth import SR, nf, tvec, noise_sweep, sine_glide

R = np.random.default_rng(2027)


def _env(n, att, rel_start, rel):
    t = tvec(n)
    a = np.clip(t / max(att, 1e-4), 0, 1)
    r = np.clip(1 - (t - rel_start) / max(rel, 1e-4), 0, 1)
    return a * r


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, min(f, SR * 0.45), fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x)


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, min(hi, SR * 0.45)], 'bandpass', fs=SR, output='sos'), x)


def kick(amp=1.0, dur=0.42, f0=150, f1=44, click=0.35, seed=0):
    n = int(dur * SR); t = tvec(n)
    f = f1 + (f0 - f1) * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.16)
    rng = np.random.default_rng(seed)
    ck = hp(rng.standard_normal(n), 2500) * np.exp(-t / 0.004) * click
    y = np.tanh(1.6 * (body + ck)) / np.tanh(1.6)
    return amp * y


def clap(amp=1.0, seed=0, dur=0.32):
    n = int(dur * SR); t = tvec(n); rng = np.random.default_rng(seed + 11)
    nz = bp(rng.standard_normal(n), 900, 4200)
    env = np.zeros(n)
    for k, d in enumerate([0.0, 0.009, 0.018, 0.026]):
        tt = t - d; env += (tt >= 0) * np.exp(-np.maximum(tt, 0) / (0.006 if k < 3 else 0.11))
    return amp * nz * env * 0.6


def hat(amp=1.0, open_=False, seed=0):
    dur = 0.32 if open_ else 0.06; n = int(dur * SR); t = tvec(n); rng = np.random.default_rng(seed + 5)
    nz = hp(rng.standard_normal(n), 7200, 3)
    return amp * nz * np.exp(-t / (0.09 if open_ else 0.014)) * 0.5


def shaker(amp=1.0, seed=0):
    n = int(0.09 * SR); t = tvec(n); rng = np.random.default_rng(seed + 9)
    nz = bp(rng.standard_normal(n), 5000, 12000)
    return amp * nz * np.clip(t / 0.012, 0, 1) * np.exp(-t / 0.03) * 0.45


def snare(amp=1.0, seed=0, dur=0.25):
    n = int(dur * SR); t = tvec(n); rng = np.random.default_rng(seed + 3)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05)
    nz = bp(rng.standard_normal(n), 1200, 9000) * np.exp(-t / 0.07)
    return amp * (0.5 * tone + 0.7 * nz)


def sub(note, dur, amp=1.0, att=0.01, rel=0.08, drive=1.3):
    f = nf(note) if isinstance(note, str) else note
    n = int((dur + rel) * SR); t = tvec(n)
    y = np.sin(2 * np.pi * f * t) + 0.22 * np.sin(4 * np.pi * f * t + 0.3)
    y = np.tanh(drive * y) / np.tanh(drive)
    return amp * y * _env(n, att, dur, rel)


def pluck(note, dur=0.45, amp=1.0, bright=1.0, seed=0, harm=14):
    f = nf(note) if isinstance(note, str) else note
    n = int(dur * SR); t = tvec(n); y = np.zeros(n)
    rng = np.random.default_rng(seed)
    for k in range(1, harm + 1):
        if f * k > 15000:
            break
        dk = 3.5 + 1.6 * k / bright
        y += (1.0 / k) * np.sin(2 * np.pi * f * k * t + rng.uniform(0, 0.3)) * np.exp(-t * dk)
    y *= np.clip(t / 0.002, 0, 1) * np.clip((dur - t) / 0.03, 0, 1)
    return amp * y * 0.6


def epiano(note, dur=1.2, amp=1.0, index=2.2, seed=0):
    f = nf(note) if isinstance(note, str) else note
    n = int(dur * SR); t = tvec(n)
    I = index * np.exp(-t / 0.35) + 0.25
    y = np.sin(2 * np.pi * f * t + I * np.sin(2 * np.pi * f * t))
    y += 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.25)          # tine
    env = np.clip(t / 0.003, 0, 1) * np.exp(-t / (0.9 + 200 / f)) * np.clip((dur - t) / 0.08, 0, 1)
    return amp * y * env * 0.5


def spad(note, dur, amp=1.0, att=0.35, rel=0.6, voices=5, det=11.0, cutoff=2200, seed=0):
    f = nf(note) if isinstance(note, str) else note
    n = int((dur + rel) * SR); t = tvec(n); rng = np.random.default_rng(seed)
    y = np.zeros(n)
    for v in range(voices):
        c = (v - (voices - 1) / 2) / max(1, (voices - 1) / 2) * det
        fv = f * 2 ** (c / 1200)
        y += signal.sawtooth(2 * np.pi * fv * t + rng.uniform(0, 2 * np.pi))
    y = lp(y / voices, cutoff, 2)
    return amp * y * _env(n, att, dur, rel)


def rev_swell(dur, amp=1.0, seed=0, lo=2500):
    """reversed cymbal-like swell that ends at its last sample"""
    n = int(dur * SR); t = tvec(n); rng = np.random.default_rng(seed + 21)
    nz = hp(rng.standard_normal(n), lo, 2)
    env = (t / dur) ** 2.2
    return amp * nz * env * 0.5


def riser(dur, amp=1.0, seed=0):
    a = noise_sweep(dur, 400, 7000, amp=1.0, q=1.5, shape='rise', seed=seed)
    b = sine_glide(dur, 220, 880, amp=0.35, harm=(1.0, 0.3))
    n = min(len(a), len(b)); env = (tvec(n) / dur) ** 1.8
    return amp * (a[:n] + b[:n] * env)


def impact(amp=1.0, seed=0):
    n = int(2.2 * SR); t = tvec(n); rng = np.random.default_rng(seed + 31)
    f = 30 + 70 * np.exp(-t / 0.08); body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.5)
    nz = lp(rng.standard_normal(n), 3500) * np.exp(-t / 0.18) * 0.35
    return amp * np.tanh(1.4 * (body + nz))
