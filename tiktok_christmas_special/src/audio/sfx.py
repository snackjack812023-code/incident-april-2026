#!/usr/bin/env python3
"""Synthesized sound effects placed on the edit (output seconds)."""
import numpy as np
from scipy import signal
from synth import *

TOTAL = 58.10
N = int(TOTAL * SR) + SR
out = np.zeros((2, N)); wet = np.zeros((2, N))
R = np.random.default_rng(77)


def put(x, t0, g=1.0, pan=0.0, rv=0.12):
    i = int(round(t0 * SR))
    if i >= N or i < 0:
        return
    x = x[:N - i] * g
    l, r = pan2(x, pan)
    out[0, i:i + len(x)] += l; out[1, i:i + len(x)] += r
    wet[0, i:i + len(x)] += l * rv; wet[1, i:i + len(x)] += r * rv


def bp(x, lo, hi, order=2):
    return signal.sosfilt(signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, fs=SR, output='sos'), x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x)


def nz(dur):
    return R.standard_normal(int(dur * SR))


# ---------- generators ----------
def alarm(dur):
    n = int(dur * SR); t = tvec(n)
    f = np.where((t % 0.7) < 0.35, 660.0, 880.0)
    f = signal.lfilter([0.02], [1, -0.98], f) / (0.02 / (1 - 0.98)) * 1.0
    f[:200] = 660
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k for k in (1, 3, 5, 7, 9))
    s *= 0.75 + 0.25 * np.sin(2 * np.pi * 7 * t)
    return lp(s, 2600) * np.clip(t / 0.02, 0, 1)


def notif(f0=1320.0, amp=1.0):
    a = sine_glide(0.22, f0 * 0.98, f0, 1.0, decay=16, harm=(1.0, 0.18))
    b = sine_glide(0.32, f0 * 1.335 * 0.98, f0 * 1.335, 1.0, decay=12, harm=(1.0, 0.15))
    o = np.zeros(int(0.42 * SR)); o[:len(a)] += a; i = int(0.075 * SR); o[i:i + len(b)] += b
    return amp * o


def ringback(dur):
    n = int(dur * SR); t = tvec(n)
    gate = ((t % 0.6) < 0.38).astype(float)
    gate = lp(gate, 60)
    s = np.sin(2 * np.pi * 425 * t) + 0.3 * np.sin(2 * np.pi * 850 * t)
    return s * gate


def scratch():
    n = int(0.32 * SR); t = tvec(n); u = t / t[-1]
    f = 180 + 900 * np.abs(np.sin(np.pi * u * 2.2)) * (1 - u * 0.6)
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 14))
    s = 0.5 * saw + noise_sweep(0.32, 500, 2600, 0.8, q=1.0, shape='rise-fall', seed=3)[:n]
    return lp(s, 5000) * np.clip((0.32 - t) / 0.05, 0, 1)


def pop(f0=450, f1=1300, dur=0.09, amp=1.0):
    s = sine_glide(dur, f0, f1, 1.0, decay=30, harm=(1.0, 0.25))
    c = hp(nz(0.006), 2000) * 0.3
    s[:len(c)] += c
    return amp * s


def bloop(f0=280, f1=900):
    return sine_glide(0.14, f0, f1, 1.0, decay=14, harm=(1.0, 0.3))


def whoop(up=True):
    return sine_glide(0.22, 380 if up else 900, 900 if up else 380, 1.0, decay=6, harm=(1.0, 0.35, 0.1))


def stamp():
    th = sine_glide(0.22, 140, 55, 1.0, decay=14)
    sl = bp(nz(0.08), 700, 3200) * np.exp(-tvec(int(0.08 * SR)) * 45) * 0.9
    o = np.zeros(len(th)); o += th; o[:len(sl)] += sl
    return o


def whip():
    return noise_sweep(0.13, 1500, 7000, 1.0, q=1.5, shape='rise-fall', seed=int(R.integers(0, 999)), peak=0.75)


def punch():
    th = sine_glide(0.25, 110, 45, 1.0, decay=12)
    nn = lp(nz(0.05), 900) * np.exp(-tvec(int(0.05 * SR)) * 50)
    th[:len(nn)] += nn * 0.8
    return th


def pat():
    return bp(nz(0.07), 300, 1600) * np.exp(-tvec(int(0.07 * SR)) * 55)


def paper(dur):
    n = int(dur * SR); x = bp(nz(dur), 1800, 8000)
    am = np.abs(lp(R.standard_normal(n), 30)) * 4 + 0.15 * (R.random(n) < 0.002) * 6
    env = np.sin(np.pi * np.clip(tvec(n) / dur, 0, 1)) ** 0.6
    return x * am * env * 0.8


def footstep(seed=0):
    n = int(0.16 * SR); t = tvec(n)
    s = np.sin(2 * np.pi * 85 * t) * np.exp(-t * 32) + bp(nz(0.16), 180, 900) * np.exp(-t * 45) * 0.7
    return s


def powerdown():
    n = int(0.9 * SR); t = tvec(n)
    f = 380 * (40 / 380) ** (t / 0.9)
    s = sum(np.sin(k * 2 * np.pi * np.cumsum(f) / SR) / k for k in (1, 2, 3))
    s *= np.clip((0.9 - t) / 0.4, 0, 1)
    c = hp(nz(0.01), 1500) * 0.6
    s[:len(c)] += c
    return s


def clunk():
    n = int(0.7 * SR); t = tvec(n)
    s = np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14) * 0.9
    s += bp(nz(0.7), 1500, 6000) * np.exp(-t * 60) * 0.8
    s += 0.25 * np.sin(2 * np.pi * 2150 * t) * np.exp(-t * 18)
    return s


def hum(dur):
    n = int(dur * SR); t = tvec(n)
    s = sum(np.sin(2 * np.pi * 60 * k * t) / k for k in (1, 2, 3, 4)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t))
    return s * np.clip(t / 0.05, 0, 1) * np.clip((dur - t) / 0.3, 0, 1)


def shimmer(dur, dens=35, lo=2500, hi=7500, seed=0):
    r = np.random.default_rng(seed + 500); n = int((dur + 0.5) * SR); o = np.zeros(n)
    k = int(dur * dens)
    for _ in range(k):
        t0 = r.uniform(0, dur); f = r.uniform(lo, hi); m = int(0.25 * SR); tt = tvec(m)
        p = np.sin(2 * np.pi * f * tt) * np.exp(-tt * r.uniform(18, 40)) * r.uniform(0.3, 1.0)
        i = int(t0 * SR); o[i:i + m] += p[:n - i]
    sw = hp(r.standard_normal(n), 6000) * 0.08 * np.sin(np.pi * np.clip(tvec(n) / (dur + 0.5), 0, 1))
    return (o + sw) / 4


def slurp():
    n = int(0.42 * SR); t = tvec(n)
    x = noise_sweep(0.42, 600, 2400, 1.0, q=3.0, shape='rise-fall', seed=9, peak=0.5)[:n]
    am = 0.55 + 0.45 * np.sin(2 * np.pi * 23 * t + 3 * np.sin(2 * np.pi * 3 * t))
    return x * am


def applause(dur, dens=40, seed=0):
    r = np.random.default_rng(seed + 900); n = int((dur + 0.3) * SR); o = np.zeros(n)
    for _ in range(int(dur * dens)):
        t0 = r.uniform(0, dur); m = int(0.05 * SR); tt = tvec(m)
        c = r.uniform(900, 2600)
        cl = bp(r.standard_normal(m), c * 0.6, c * 1.6) * np.exp(-tt * r.uniform(70, 130)) * r.uniform(0.4, 1.0)
        i = int(t0 * SR); o[i:i + m] += cl[:n - i]
    env = np.clip(tvec(n) / 0.15, 0, 1) * np.clip((dur + 0.3 - tvec(n)) / 0.6, 0, 1)
    return o * env * 0.6


def party_horn():
    n = int(0.55 * SR); t = tvec(n)
    f = 430 * (1 + 0.08 * np.exp(-t * 15)) * (1 + 0.012 * np.sin(2 * np.pi * 9 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 16))
    return bp(s, 600, 3200) * np.clip(t / 0.02, 0, 1) * np.clip((0.55 - t) / 0.08, 0, 1)


def popper():
    n = int(0.7 * SR); t = tvec(n)
    crack = hp(nz(0.7), 3000) * np.exp(-t * 140) * 1.6
    fl = bp(nz(0.7), 3000, 9000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t + np.sin(2 * np.pi * 3 * t) * 3))) * np.exp(-t * 4) * 0.25
    return crack + fl


def fw_launch():
    s = sine_glide(0.35, 900, 2600, 0.5, harm=(1.0,))
    s += noise_sweep(0.35, 1500, 5000, 0.3, shape='rise', seed=int(R.integers(0, 999)))[:len(s)]
    return s


def fw_boom(seed=0):
    r = np.random.default_rng(seed + 700); n = int(1.8 * SR); t = tvec(n)
    b = lp(r.standard_normal(n), 220) * np.exp(-t * 3.2) * 3 + np.sin(2 * np.pi * 50 * t) * np.exp(-t * 4) * 0.8
    cr = np.zeros(n)
    for _ in range(140):
        t0 = 0.15 + r.exponential(0.35)
        if t0 > 1.6:
            continue
        m = int(0.004 * SR); i = int(t0 * SR)
        cr[i:i + m] += r.standard_normal(m) * r.uniform(0.2, 1.0) * np.exp(-t0 * 1.5)
    return b * np.clip(t / 0.004, 0, 1) + hp(cr, 2000) * 0.9


def flip():
    return noise_sweep(0.14, 1200, 6000, 0.9, q=1.2, shape='rise-fall', seed=int(R.integers(0, 999)))


def keyclick():
    n = int(0.04 * SR); t = tvec(n)
    return hp(nz(0.04), 1500) * np.exp(-t * 220) * 0.8 + np.sin(2 * np.pi * 3200 * t) * np.exp(-t * 160) * 0.3


def thud():
    n = int(0.4 * SR); t = tvec(n)
    return np.sin(2 * np.pi * 95 * t) * np.exp(-t * 16) + bp(nz(0.4), 200, 1200) * np.exp(-t * 30) * 0.6


def fall_whistle(dur):
    return sine_glide(dur, 1500, 380, 1.0, harm=(1.0, 0.1)) * 0.8


def wind(dur, seed=0):
    r = np.random.default_rng(seed + 1100); n = int(dur * SR); t = tvec(n)
    x = lp(r.standard_normal(n), 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t + r.uniform(0, 6)))
    x += bp(r.standard_normal(n), 500, 1800) * 0.25 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.21 * t))
    return x * np.clip(t / 0.3, 0, 1) * np.clip((dur - t) / 0.4, 0, 1)


def factory(dur, seed=0):
    r = np.random.default_rng(seed + 1300); n = int(dur * SR); t = tvec(n)
    h = sum(np.sin(2 * np.pi * 55 * k * t + r.uniform(0, 6)) / k ** 1.3 for k in range(1, 6)) * 0.25
    x = lp(r.standard_normal(n), 400) * 0.5
    o = (h + x) * np.clip(t / 0.3, 0, 1) * np.clip((dur - t) / 0.3, 0, 1)
    for k in range(int(dur * 2.5)):   # distant clanks
        t0 = r.uniform(0, dur - 0.3); i = int(t0 * SR); m = int(0.25 * SR); tt = tvec(m)
        o[i:i + m] += np.sin(2 * np.pi * r.uniform(700, 1600) * tt) * np.exp(-tt * 25) * 0.12
    return o


def run_patter(dur, rate=10, seed=0):
    r = np.random.default_rng(seed + 1500); n = int((dur + 0.2) * SR); o = np.zeros(n)
    tt = 0.0
    while tt < dur:
        s = footstep() * r.uniform(0.4, 1.0); i = int(tt * SR); o[i:i + len(s)] += s[:n - i]; tt += 1 / rate * r.uniform(0.8, 1.2)
    return o * 0.6


def tada_sparkle():
    o = np.zeros(int(1.2 * SR))
    for i, f in enumerate([2093, 2637, 3136, 4186]):
        s = glock(f, 1.0, 1.0); j = int(i * 0.05 * SR); o[j:j + len(s)] += s[:len(o) - j]
    return o * 0.5


def snort(dur=0.42, f0=120, seed=0):
    """original cartoon reindeer snort: nasal blow with lip flutter + a short low grunt"""
    rng = np.random.default_rng(700 + seed)
    n = int(dur * SR); t = tvec(n)
    env = np.minimum(t / 0.012, 1) * np.exp(-t * 7.5)
    flutter = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * (26 + 6 * rng.random()) * t))
    br = rng.standard_normal(n)
    blow = (0.7 * bp(br, 450, 1100) + 0.45 * bp(br, 1500, 2600) + 0.15 * hp(br, 3000)) * env * flutter
    m = int(0.18 * SR); tg = t[:m]
    ph = 2 * np.pi * np.cumsum(f0 * (1 - 0.18 * tg / 0.18)) / SR
    saw = sum(np.sin(k * ph) / k for k in range(1, 9))
    out = blow.copy(); out[:m] += 0.5 * lp(saw, 900) * np.minimum(tg / 0.01, 1) * np.exp(-tg * 14)
    return out / (np.abs(out).max() + 1e-9)


# ---------- cue sheet ----------
def cues():
    put(wind(1.5, 1), 0.0, 0.30, 0, 0.1)
    put(noise_sweep(1.32, 180, 2600, 1.0, q=0.9, shape='rise', seed=1), 0.0, 0.17, 0, 0.1)
    a = alarm(3.95); t = tvec(len(a))
    auto = np.interp(t + 0.05, [0, 0.52, 0.62, 2.3, 3.9, 4.0], [1, 1, 0.28, 0.28, 0, 0])
    put(a * auto, 0.05, 0.20, 0, 0.15)
    put(hp(nz(0.05), 2500) * np.exp(-tvec(int(0.05 * SR)) * 60) + punch()[:int(0.05 * SR)], 0.30, 0.35, 0, 0.2)
    put(noise_sweep(0.28, 3500, 500, 1.0, shape='fall', seed=2), 1.24, 0.18, 0, 0.1)
    put(run_patter(1.0, 11, 1), 1.30, 0.16, -0.2, 0.1)
    put(factory(7.5, 1), 1.30, 0.10, 0, 0.1)
    put(notif(1320), 4.00, 0.22, -0.25, 0.1)
    put(paper(0.25), 5.55, 0.12, 0.2, 0.1)
    put(whoop(True), 6.25, 0.10, 0.1, 0.15)
    for k, tt in enumerate([7.30, 7.42, 7.54]):
        put(bloop(300 + 60 * k, 850 + 120 * k), tt, 0.07, -0.3 + 0.3 * k, 0.15)
    put(whoop(True), 7.75, 0.11, 0, 0.15)
    put(scratch(), 8.72, 0.32, 0, 0.1)
    for tt, gg in [(8.92, 0.22), (9.22, 0.30)]:
        put(whip(), tt - 0.10, gg, 0, 0.1); put(punch(), tt, gg, 0, 0.15)
    put(pat(), 9.60, 0.22, 0, 0.1)
    put(paper(0.45), 12.70, 0.12, 0.25, 0.1)
    for tt, f in [(12.90, 1320), (13.50, 1480), (14.10, 1250), (14.90, 1400)]:
        put(notif(f), tt, 0.16, 0.3 if f > 1300 else -0.3, 0.1)
    tt = 13.0
    while tt < 14.4:
        put(keyclick(), tt, 0.035, -0.1, 0.05); tt += 0.13
    put(ringback(0.85), 14.85, 0.06, -0.15, 0.1)
    put(sine_glide(0.25, 700, 2200, 1.0, decay=6) + shimmer(0.25, 40, seed=3)[:int(0.25 * SR)], 15.88, 0.14, 0.2, 0.2)
    put(stamp(), 17.36, 0.22, 0, 0.15)
    put(fall_whistle(0.70), 17.42, 0.08, 0.25, 0.15); put(thud(), 18.14, 0.28, 0.25, 0.15)
    put(stamp(), 18.48, 0.28, 0, 0.15)
    for k, tt in enumerate([18.70, 18.85, 19.00]):
        put(bloop(320 + 50 * k, 900 + 100 * k), tt, 0.11, -0.4 + 0.4 * k, 0.15)
    put(paper(1.5), 19.88, 0.14, 0.1, 0.1)
    for k in range(4):
        put(pop(420 + 60 * k, 1250 + 100 * k), 19.95 + k * 0.18, 0.12, -0.3 + 0.2 * k, 0.12)
    put(pop(500, 1500, 0.11), 20.00, 0.22, 0, 0.15); put(stamp(), 20.75, 0.28, 0, 0.15)
    tt = 21.45
    while tt < 23.38:
        put(tick(2600, 1.0), tt, 0.035, 0.35, 0.05); tt += 1 / 14
    for i in range(8):
        put(notif(1150 + 70 * ((i * 3) % 8)), 21.50 + i * 0.2, 0.09, -0.4 + 0.11 * i, 0.1)
    put(stamp(), 21.60, 0.22, 0, 0.15)
    put(thud(), 22.85, 0.22, 0, 0.15)
    put(powerdown(), 23.40, 0.16, 0, 0.2)
    put(clunk(), 23.92, 0.20, 0, 0.3); put(hum(2.45), 23.95, 0.018, 0, 0.1)
    put(shimmer(0.9, 30, seed=4), 23.95, 0.07, 0.1, 0.3)
    put(noise_sweep(0.45, 400, 1500, 1.0, shape='rise-fall', seed=5), 24.30, 0.07, -0.2, 0.1)
    for k, tt in enumerate([25.70, 25.93, 26.16]):
        put(footstep(), tt, 0.25, -0.1 + 0.1 * k, 0.15)
    put(noise_sweep(0.5, 300, 6000, 1.0, q=0.8, shape='rise', seed=6), 25.95, 0.12, 0, 0.2)
    put(pop(250, 900, 0.12), 26.42, 0.16, 0, 0.2); put(shimmer(1.3, 45, seed=7), 26.42, 0.15, 0, 0.3)
    put(hp(nz(0.4), 4000) * np.exp(-tvec(int(0.4 * SR)) * 9), 26.75, 0.07, 0.2, 0.3)
    put(noise_sweep(0.35, 600, 3500, 1.0, shape='rise-fall', seed=8), 27.70, 0.18, 0, 0.1)
    for tt in [27.80, 28.90, 29.35, 30.35, 30.55]:
        put(pop(600, 1500, 0.08), tt, 0.13, 0, 0.12)
    for k in range(5):
        put(tick(2200, 1.0), 27.95 + k * 0.12, 0.06, 0.1, 0.05)
    put(noise_sweep(0.45, 5000, 400, 1.0, q=1.0, shape='rise', seed=9), 31.40, 0.14, 0, 0.15)
    for i, nn in enumerate(['D5', 'F#5', 'A5', 'B5', 'D6']):
        put(glock(nn, 1.0, 1.2), 31.62 + i * 0.166, 0.065, -0.2 + 0.1 * i, 0.25)
    put(factory(1.7, 2), 32.62, 0.05, 0, 0.1)
    put(slurp(), 33.04, 0.18, -0.2, 0.1)
    put(popper(), 37.90, 0.28, -0.3, 0.2); put(popper(), 37.98, 0.24, 0.3, 0.2)
    put(party_horn(), 37.95, 0.10, -0.4, 0.15); put(party_horn(), 38.12, 0.09, 0.4, 0.15)
    put(applause(1.35, 50, 1), 37.90, 0.24, 0, 0.2)
    put(pop(700, 1800, 0.12), 38.15, 0.16, 0, 0.2)
    put(noise_sweep(1.4, 300, 2200, 1.0, q=0.8, shape='rise-fall', seed=10, peak=0.55), 39.00, 0.22, 0.4, 0.15)
    put(wind(2.6, 2), 39.00, 0.14, 0, 0.1)
    for k in range(9):
        for j in range(3):
            put(jingle(1.0, k + j), 39.05 + k * 0.27 + j * 0.06, 0.05, 0.3, 0.1)
    put(snort(0.42, 118, 0), 39.62, 0.16, 0.35, 0.15)   # reindeer, in the gap after N13
    put(wind(1.1, 3), 40.40, 0.20, 0, 0.1)
    put(noise_sweep(0.3, 800, 4000, 1.0, shape='rise', seed=11), 41.45, 0.26, 0.3, 0.15)
    put(popper(), 41.70, 0.14, 0, 0.2); put(tada_sparkle(), 41.76, 0.07, 0.2, 0.3)
    put(noise_sweep(0.6, 300, 4000, 1.0, q=0.8, shape='rise', seed=12), 42.50, 0.18, 0, 0.2); put(shimmer(0.9, 35, seed=13), 42.55, 0.14, 0, 0.3)
    for k, t0 in enumerate([45.30, 45.55, 45.85, 46.10]):
        put(fw_launch(), t0, 0.05, -0.3 + 0.2 * k, 0.15); put(fw_boom(k), t0 + 0.35, 0.08 if k else 0.13, -0.4 + 0.27 * k, 0.3)
    put(wind(1.3, 4), 45.35, 0.08, 0, 0.1)
    put(flip(), 47.40, 0.14, -0.3, 0.1)
    put(popper(), 47.80, 0.12, 0.2, 0.2); put(applause(1.0, 40, 2), 47.82, 0.09, 0, 0.2)
    put(pop(650, 1700, 0.1), 49.30, 0.14, 0.2, 0.15); put(pop(500, 1300, 0.1), 49.36, 0.12, 0, 0.15)
    put(pop(400, 1200, 0.12), 51.20, 0.18, 0, 0.15)
    chars = 17
    for i in range(chars):
        put(keyclick(), 51.50 + 1.4 * i / chars, 0.09, 0, 0.05)
    put(noise_sweep(0.25, 800, 5000, 1.0, shape='rise', seed=14), 53.02, 0.16, 0, 0.1); put(notif(1560), 53.10, 0.16, 0, 0.15)
    put(popper(), 53.15, 0.13, 0.3, 0.2)
    for tt in [53.95, 54.30, 54.90, 55.60]:
        put(shimmer(0.4, 25, seed=int(tt * 10)), tt, 0.08, 0.2, 0.35)
    put(jingle(1.0, 5), 56.47, 0.05, 0.45, 0.15); put(jingle(0.8, 6), 56.55, 0.04, 0.45, 0.15)   # reindeer bells on the end card


if __name__ == '__main__':
    cues()
    ir = make_ir(1.2, seed=9)
    mix = out.copy()
    for c in range(2):
        mix[c] += signal.fftconvolve(wet[c], ir[c])[:N]
    mix = mix[:, :int(TOTAL * SR)]
    print('sfx peak %.2f' % np.abs(mix).max())
    np.save('sfx.npy', mix.astype(np.float32))
