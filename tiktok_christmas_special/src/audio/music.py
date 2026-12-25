#!/usr/bin/env python3
"""Original cinematic Christmas orchestral score, synthesized to the edit (output seconds)."""
import numpy as np, sys
from scipy import signal
from synth import *
from loud import lufs, short_term

TOTAL = 58.10
N = int(TOTAL * SR) + SR


class Bus:
    def __init__(self):
        self.dry = np.zeros((2, N)); self.wet = np.zeros((2, N))


BUS = None


def put(x, t0, g=1.0, pan=0.0, rv=0.25):
    i = int(round(t0 * SR))
    if i >= N or i < 0:
        return
    x = x[:N - i] * g
    l, r = pan2(x, pan)
    BUS.dry[0, i:i + len(x)] += l; BUS.dry[1, i:i + len(x)] += r
    BUS.wet[0, i:i + len(x)] += l * rv; BUS.wet[1, i:i + len(x)] += r * rv


def chord(notes, t0, dur, fn, g, pan=0.0, rv=0.25, spread=0.0, **kw):
    for i, nn in enumerate(notes):
        p = pan + (i - (len(notes) - 1) / 2) * spread
        put(fn(nn, dur, seed=i * 7 + int(t0 * 10), **kw), t0, g, p, rv)


def octv(nn, k):
    return nn[:-1] + str(int(nn[-1]) + k)


# ---------------- A: CHAOS (0.30–8.75, D minor, 142 bpm) ----------------
def secA():
    t0, b = 0.30, (8.75 - 0.30) / 20
    put(boom(1.0, 2.0), t0 - 0.01, 0.55, 0, 0.15)
    put(cymbal(3.0, 1.0, 'crash', seed=1), t0, 0.33, 0.3, 0.3)
    put(timpani('D2', 1.0, 2.5), t0, 0.45, -0.1, 0.2)
    chord(['D3', 'F3', 'A3', 'D4'], t0, 0.55, brass, 0.12, pan=0.25, rv=0.3, spread=0.1, att=0.01, rel=0.35, bright=2600)
    chord(['D2', 'D3'], t0, 0.6, strings, 0.22, pan=0.1, rv=0.2, att=0.008, rel=0.3, bright=2500)
    OST = {'Dm': ['D5', 'A4', 'D5', 'F5', 'D5', 'A4', 'F5', 'A5'], 'Bb': ['Bb4', 'F4', 'Bb4', 'D5', 'Bb4', 'F4', 'D5', 'F5'],
           'Gm': ['G4', 'D4', 'G4', 'Bb4', 'G4', 'D4', 'Bb4', 'D5'], 'A': ['A4', 'E4', 'A4', 'C#5', 'A4', 'E4', 'C#5', 'E5']}
    ROOT = {'Dm': 'D', 'Bb': 'Bb', 'Gm': 'G', 'A': 'A'}
    BR = {'Dm': ['D4', 'F4', 'A4'], 'Bb': ['D4', 'F4', 'Bb4'], 'Gm': ['D4', 'G4', 'Bb4'], 'A': ['C#4', 'E4', 'A4']}
    TP = {'Dm': ('D2', 'A2'), 'Bb': ('F2', 'D2'), 'Gm': ('G2', 'D2'), 'A': ('A2', 'E2')}
    bars = ['Dm', 'Bb', 'Gm', 'A', 'Dm']
    for bi, ch in enumerate(bars):
        tb = t0 + bi * 4 * b
        for k in range(8):
            cc = 'A' if (bi == 4 and k >= 4) else ch
            nn = OST[cc][k]; acc = 1.0 if k % 2 == 0 else 0.72; tk = tb + k * b / 2
            put(strings(nn, 0.10, att=0.005, rel=0.08, bright=4500, voices=3, vib=0, seed=k + bi * 8), tk, 0.15 * acc, -0.3, 0.16)
            if bi >= 2:
                put(glock(nn, 1.0, 0.8), tk, 0.045 * acc, -0.45, 0.22)
            if k in (0, 2, 3, 5, 6):
                for o in ('2', '3'):
                    put(strings(ROOT[cc] + o, b / 2 * 0.8, att=0.006, rel=0.07, bright=2000, voices=3, vib=0, seed=k), tk, 0.17 if k in (0, 3, 6) else 0.12, 0.15, 0.12)
            if k in (0, 5):
                chord(BR[cc], tk, b * 0.6, brass, 0.075, pan=0.3, rv=0.25, spread=0.08, att=0.01, rel=0.12, bright=2400)
            put(jingle(1.0, k + bi), tk, 0.2 if k % 2 == 0 else 0.12, 0.45 if k % 2 else 0.35, 0.15)
        tp = TP[ch]
        put(timpani(tp[0], 1.0, 1.8, seed=bi), tb, 0.30, -0.1, 0.2)
        if bi < 4:
            put(timpani(tp[1], 1.0, 1.8, seed=bi + 9), tb + 2 * b, 0.22, -0.1, 0.2)
            put(snare(1.0, 0.3, seed=bi), tb + b, 0.06, 0.05, 0.2); put(snare(1.0, 0.3, seed=bi + 3), tb + 3 * b, 0.06, 0.05, 0.2)
    tb5 = t0 + 16 * b
    put(timp_roll('A2', 2 * b, 0.25, 1.0), tb5 + 2 * b, 0.33, -0.1, 0.2)
    chord(['A3', 'C#4', 'E4', 'A4'], tb5 + 2 * b, 2 * b, strings, 0.07, pan=-0.1, rv=0.25, spread=0.15, att=2 * b, rel=0.01, bright=3500)
    put(cymbal(2 * b, 1.0, 'swell', seed=5), tb5 + 2 * b, 0.2, 0.3, 0.2)


# ---------------- B: comedy zoom hits ----------------
def secB():
    for tt, nn, g in [(8.92, 'D', 0.8), (9.22, 'C#', 1.0)]:
        chord([nn + '2', nn + '3'], tt, 0.22, brass, 0.13 * g, pan=0.2, rv=0.3, att=0.006, rel=0.25, bright=1800)
        chord([nn + '2', nn + '3'], tt, 0.25, strings, 0.16 * g, pan=-0.1, rv=0.3, att=0.005, rel=0.3, bright=1800)
        put(timpani(nn + '2', 1.0, 1.5), tt, 0.35 * g, -0.1, 0.25)


# ---------------- C: the sigh (9.5–12.65) ----------------
def secC():
    chord(['D3', 'F3', 'A3'], 9.62, 1.25, strings, 0.045, rv=0.35, spread=0.3, att=0.4, rel=0.5, bright=1600)
    chord(['D3', 'G3', 'Bb3'], 10.9, 0.95, strings, 0.045, rv=0.35, spread=0.3, att=0.3, rel=0.5, bright=1600)
    chord(['C#3', 'E3', 'A3'], 11.85, 0.85, strings, 0.045, rv=0.35, spread=0.3, att=0.3, rel=0.6, bright=1600)
    for tt, nn, d in [(10.62, 'A3', 0.36), (11.0, 'G3', 0.36), (11.38, 'F3', 0.42), (11.82, 'E3', 0.7)]:
        put(reed(nn, d, kind='bassoon'), tt, 0.07, 0.15, 0.3)
    put(pizz('D2', 1.0, 0.8), 9.62, 0.10, 0.1, 0.2); put(pizz('G1', 1.0, 0.8), 10.9, 0.09, 0.1, 0.2); put(pizz('A1', 1.0, 0.8), 11.85, 0.09, 0.1, 0.2)


# ---------------- D: THE REAL PROBLEM (12.65–23.40, D minor, ~112 bpm) ----------------
def secD():
    t0, b = 12.65, (23.40 - 12.65) / 20
    bars = [('D2', ['D3', 'F3', 'A3', 'D4']), ('C2', ['C3', 'F3', 'A3', 'D4']), ('Bb1', ['Bb2', 'F3', 'Bb3', 'D4']), ('A1', ['A2', 'E3', 'A3', 'C#4']), ('D2', ['D3', 'F3', 'A3', 'D4'])]
    FIFTH = {'D2': 'A2', 'C2': 'G2', 'Bb1': 'F2', 'A1': 'E2'}
    k = 0; tt = t0
    while tt < 23.39:
        put(tick(1900 if k % 2 == 0 else 1450, 1.0), tt, 0.05 if k % 2 == 0 else 0.035, -0.2, 0.1)
        tt += b / 2; k += 1
    for bi, (bass, pad) in enumerate(bars):
        tb = t0 + bi * 4 * b
        chord(pad, tb, 4 * b - 0.05, strings, [0.035, 0.04, 0.05, 0.06, 0.07][bi], rv=0.3, spread=0.25, att=0.5, rel=0.4, bright=2200 + 400 * bi)
        step = b if bi < 2 else b / 2
        for j in range(int(round(4 * b / step))):
            nn = FIFTH[bass] if j % 4 == 2 else bass
            put(pizz(nn, 1.0, 0.5), tb + j * step, 0.13 if j % 2 == 0 else 0.10, 0.1, 0.15)
        if bi >= 2:
            for j in range(16):
                nn = ('A4' if bi != 3 else 'C#5') if j % 4 == 2 else ('D5' if bi != 3 else 'E5')
                put(strings(nn, 0.07, att=0.004, rel=0.05, bright=4500, voices=3, vib=0, seed=j), tb + j * b / 4, (0.07 if j % 4 == 0 else 0.045) * (1 + 0.25 * (bi - 2)), -0.3, 0.15)
            put(boom(0.6, 0.8, 70, 40), tb, 0.25, 0, 0.1); put(boom(0.6, 0.8, 70, 40), tb + 2 * b, 0.2, 0, 0.1)
        if bi == 3:
            chord(['A3', 'C#4', 'E4'], tb, 4 * b, brass, 0.045, pan=0.3, rv=0.3, spread=0.1, att=0.6, rel=0.3, bright=1600)
        if bi == 4:
            for j, nn in enumerate(['D5', 'Eb5', 'E5', 'F5']):
                put(strings(nn, b - 0.02, att=0.05, rel=0.08, bright=4000, voices=4, vib=0.05, seed=j), tb + j * b, 0.07 + 0.015 * j, -0.25, 0.2)
            for j in range(16):
                put(snare(1.0, 0.2, seed=j), tb + j * b / 4, 0.03 + 0.05 * j / 15, 0.05, 0.15)
            put(cymbal(4 * b, 1.0, 'swell', seed=7), tb, 0.25, 0.3, 0.2)
            chord(['A3', 'C#4', 'E4', 'G4'], tb + 2 * b, 2 * b, brass, 0.04, pan=0.3, rv=0.3, att=1.0, rel=0.05, bright=2000)


# ---------------- E: mystery (23.40–26.42) ----------------
def secE():
    chord(['D2', 'A2'], 23.45, 2.9, strings, 0.07, rv=0.4, spread=0.3, att=0.8, rel=0.3, bright=900)
    chord(['D4', 'F#4', 'A4', 'E5'], 23.92, 2.4, choir, 0.07, rv=0.5, spread=0.4, vowel='u', att=1.2, rel=0.3)
    rng = np.random.default_rng(5); tt = 23.95
    lyd = ['D5', 'E5', 'F#5', 'G#5', 'A5', 'B5', 'C#6', 'D6']
    while tt < 26.3:
        put(celesta(lyd[rng.integers(0, 8)], 1.0, 1.4), tt, 0.05, rng.uniform(-0.6, 0.6), 0.45)
        tt += rng.uniform(0.16, 0.3)
    chord(['A3', 'C#4', 'E4', 'A4'], 25.40, 1.0, strings, 0.045, rv=0.35, spread=0.3, att=1.0, rel=0.05, bright=2400)
    put(cymbal(1.02, 1.0, 'swell', seed=9), 25.40, 0.15, 0.25, 0.3)
    put(timp_roll('A2', 1.0, 0.1, 0.8), 25.42, 0.18, -0.1, 0.2)


# ---------------- F: THE CHRISTMAS MIRACLE reveal (26.42–27.72) ----------------
def secF():
    t = 26.42
    put(boom(1.0, 2.0), t - 0.01, 0.5, 0, 0.2)
    put(cymbal(3.5, 1.0, 'crash', seed=11), t, 0.35, 0.3, 0.35)
    put(timpani('D2', 1.0, 2.5), t, 0.45, -0.1, 0.25)
    chord(['D3', 'F#3', 'A3', 'D4', 'F#4'], t, 1.25, brass, 0.09, pan=0.25, rv=0.35, spread=0.1, att=0.02, rel=0.6, bright=2800)
    chord(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4', 'F#4', 'A4', 'D5'], t, 1.25, strings, 0.06, rv=0.35, spread=0.12, att=0.02, rel=0.7, bright=4000)
    chord(['D4', 'F#4', 'A4', 'D5'], t, 1.3, choir, 0.13, rv=0.45, spread=0.35, vowel='a', att=0.05, rel=0.8)
    scale = ['D4', 'E4', 'F#4', 'G4', 'A4', 'B4', 'C#5', 'D5', 'E5', 'F#5', 'G5', 'A5', 'B5', 'C#6', 'D6']
    for i, nn in enumerate(scale):
        put(harp(nn, 1.0, 2.0), t + i * 0.03, 0.06, -0.3 + 0.04 * i, 0.4)
    put(chime('D5', 1.0, 3.5), t + 0.02, 0.10, 0.4, 0.45); put(chime('A5', 1.0, 3.5), t + 0.33, 0.08, -0.4, 0.45)
    for i, nn in enumerate(['D5', 'F#5', 'A5', 'D6', 'F#6', 'A6']):
        put(glock(nn, 1.0, 1.6), 26.75 + i * 0.12, 0.06, 0.4 - 0.15 * i, 0.4)


# ---------------- G: SYSTEM TRANSFORMATION groove (27.72–37.85, D major) ----------------
def secG():
    t0, b = 27.72, (37.85 - 27.72) / 20
    BARS = [('D2', 'A2', ['F#3', 'A3', 'D4'], ['D3', 'F#3', 'A3', 'D4']),
            ('B1', 'F#2', ['F#3', 'B3', 'D4'], ['B2', 'F#3', 'B3', 'D4']),
            ('G1', 'D2', ['G3', 'B3', 'D4'], ['G2', 'D3', 'G3', 'B3']),
            ('A1', 'E2', ['E3', 'A3', 'C#4'], ['A2', 'E3', 'A3', 'C#4'])]
    MEL = [[('F#5', 1), ('A5', .5), ('B5', .5), ('A5', 1), ('F#5', 1)],
           [('D5', 1), ('E5', .5), ('F#5', .5), ('D5', 1), ('B4', 1)],
           [('G5', 1), ('F#5', .5), ('E5', .5), ('D5', 1), ('B4', 1)]]
    for bi in range(5):
        tb = t0 + bi * 4 * b
        halves = [(BARS[bi], 0, 4)] if bi < 4 else [(BARS[2], 0, 2), (BARS[3], 2, 2)]
        for (r, f5, pz, pad), off, ln in halves:
            ts = tb + off * b
            chord(pad, ts, ln * b - 0.05, strings, 0.03, rv=0.3, spread=0.3, att=0.25, rel=0.4, bright=2500)
            put(pizz(r, 1.0, 0.6), ts, 0.14, 0.1, 0.15)
            if ln == 4:
                put(pizz(f5, 1.0, 0.6), ts + 2 * b, 0.12, 0.1, 0.15); put(pizz(r, 1.0, 0.4), ts + 3.5 * b, 0.08, 0.1, 0.15)
            else:
                put(pizz(f5, 1.0, 0.5), ts + b, 0.10, 0.1, 0.15)
            for j in range(ln):
                if (off + j) % 2 == 1:
                    for q, nn in enumerate(pz):
                        put(pizz(nn, 1.0, 0.4, bright=1.3), ts + j * b, 0.05, -0.15 + 0.15 * q, 0.2)
        for j in range(8):
            put(jingle(1.0, j + 3 * bi), tb + j * b / 2, 0.13 if j in (2, 6) else 0.07, 0.4 if j % 2 else -0.4, 0.15)
        if bi < 3:
            tt = tb
            for nn, d in MEL[bi]:
                put(glock(nn, 1.0, 1.6), tt, 0.07, -0.35, 0.3); tt += d * b
    for i, nn in enumerate(['A3', 'B3', 'C#4', 'D4', 'E4', 'F#4', 'G4', 'A4', 'B4', 'C#5', 'D5']):
        put(harp(nn, 1.0, 1.5), 37.85 - 0.33 + i * 0.03, 0.05, -0.3 + 0.05 * i, 0.35)


# ---------------- H: CHRISTMAS SAVED (37.85–39.0) ----------------
def secH():
    t = 37.85
    put(cymbal(3.0, 1.0, 'crash', seed=13), t, 0.3, 0.3, 0.35)
    put(timpani('D2', 1.0, 2.0), t, 0.4, -0.1, 0.25); put(boom(0.8, 1.5), t, 0.3, 0, 0.2)
    chord(['D3', 'F#3', 'A3', 'D4'], t, 0.35, brass, 0.10, pan=0.25, rv=0.3, spread=0.1, att=0.01, rel=0.2, bright=3000)
    chord(['D3', 'A3', 'D4', 'F#4', 'A4'], t, 0.35, strings, 0.07, rv=0.3, spread=0.2, att=0.01, rel=0.25, bright=4000)
    for i, nn in enumerate(['A4', 'D5', 'F#5']):
        put(brass(nn, 0.12, att=0.01, rel=0.08, bright=3200), t + 0.30 + i * 0.12, 0.09, 0.25, 0.3)
    chord(['D5', 'F#5', 'A5'], t + 0.66, 0.55, brass, 0.07, pan=0.25, rv=0.35, spread=0.1, att=0.02, rel=0.4, bright=3000)
    chord(['D4', 'F#4', 'A4', 'D5'], t + 0.66, 0.6, strings, 0.05, rv=0.35, spread=0.25, att=0.05, rel=0.5)
    for i in range(6):
        put(jingle(1.0, i), t + 0.66 + i * 0.09, 0.16, 0.3, 0.2)
    put(glock('D6', 1.0, 1.8), t + 0.66, 0.08, -0.35, 0.35)


# ---------------- I: flight + giveaway (39.0–45.35) ----------------
def secI():
    for t, d, bs, pad in [(39.0, 1.0, 'D2', ['D3', 'F#3', 'A3', 'D4']), (40.0, 0.75, 'B1', ['B2', 'F#3', 'B3', 'D4']), (40.75, 0.70, 'G1', ['G2', 'D3', 'G3', 'B3']), (41.45, 0.29, 'A1', ['A2', 'E3', 'A3', 'C#4'])]:
        chord(pad, t, d - 0.03, strings, 0.035, rv=0.35, spread=0.3, att=0.15, rel=0.4, bright=3000)
        put(pizz(bs, 1.0, 0.7), t, 0.12, 0.1, 0.2)
    ARP = {'D': ['D3', 'A3', 'D4', 'F#4', 'A4', 'F#4', 'D4', 'A3'], 'Bm': ['B2', 'F#3', 'B3', 'D4', 'F#4', 'D4', 'B3', 'F#3'], 'G': ['G2', 'D3', 'G3', 'B3', 'D4', 'B3', 'G3', 'D3'], 'A': ['A2', 'E3', 'A3', 'C#4']}
    tt = 39.0; i = 0
    while tt < 41.44:
        nm = 'D' if tt < 40.0 else 'Bm' if tt < 40.75 else 'G' if tt < 41.45 else 'A'
        arr = ARP[nm]; put(harp(arr[i % len(arr)], 1.0, 1.6), tt, 0.055, -0.25 + 0.1 * (i % 4), 0.35)
        tt += 0.125; i += 1
    for t, nn, d in [(39.0, 'A4', 0.45), (39.5, 'D5', 0.95), (40.5, 'F#5', 0.45), (41.0, 'E5', 0.42)]:
        put(strings(nn, d, att=0.08, rel=0.25, bright=4200, voices=5, vib=0.12, seed=int(t * 10)), t, 0.075, -0.2, 0.4)
        put(strings(octv(nn, -1), d, att=0.08, rel=0.25, bright=3000, voices=4, vib=0.1, seed=int(t * 10) + 1), t, 0.04, 0.2, 0.4)
    tt = 39.0; j = 0
    while tt < 45.3:
        put(jingle(1.0, j), tt, 0.14 if j % 2 == 0 else 0.09, 0.35 if j % 2 else -0.35, 0.15); tt += 0.25; j += 1
    put(cymbal(0.30, 1.0, 'swell', seed=15), 41.45, 0.2, 0.3, 0.2)
    t = 41.74
    put(cymbal(2.0, 1.0, 'crash', seed=17), t - 0.06, 0.14, 0.3, 0.3); put(timpani('D2', 1.0, 2.0), t - 0.06, 0.30, -0.1, 0.25); put(boom(0.8, 1.5), t - 0.06, 0.22, 0, 0.2)
    chord(['D3', 'F#3', 'A3', 'D4'], t - 0.06, 0.22, brass, 0.06, pan=0.25, rv=0.35, spread=0.1, att=0.01, rel=0.2, bright=2200)
    chord(['D3', 'A3', 'D4', 'F#4'], t - 0.06, 0.3, strings, 0.045, rv=0.35, spread=0.2, att=0.01, rel=0.3, bright=2600)
    for t, d, pad, arp in [(42.55, 0.85, ['G2', 'D3', 'G3', 'B3'], ['G4', 'B4', 'D5', 'G5']), (43.40, 0.80, ['F#2', 'D3', 'F#3', 'A3'], ['F#4', 'A4', 'D5', 'F#5']),
                           (44.20, 0.60, ['E2', 'B2', 'E3', 'G3', 'D4'], ['E4', 'G4', 'B4', 'D5']), (44.80, 0.55, ['A2', 'E3', 'G3', 'C#4'], ['A4', 'C#5', 'E5', 'G5'])]:
        chord(pad, t, d, strings, 0.04, rv=0.4, spread=0.3, att=0.2, rel=0.5, bright=3200)
        put(pizz(pad[0], 1.0, 0.8), t, 0.12, 0.1, 0.2)
        k = 0; tt = t
        while tt < t + d - 0.01:
            put(celesta(arp[k % 4], 1.0, 1.2), tt, 0.055, 0.35 - 0.12 * (k % 4), 0.4); tt += 0.125; k += 1
    chord(['D4', 'F#4', 'A4'], 42.55, 2.7, choir, 0.07, rv=0.5, spread=0.4, vowel='a', att=0.8, rel=0.6)
    put(chime('D6', 1.0, 3.0), 43.40, 0.08, 0.3, 0.45); put(chime('A5', 1.0, 3.0), 43.42, 0.06, -0.3, 0.45)
    put(cymbal(0.55, 1.0, 'swell', seed=19), 44.80, 0.18, 0.3, 0.25)


# ---------------- J: New Year (45.35–49.10) ----------------
PADS = {'D': ['D3', 'F#3', 'A3', 'D4'], 'G': ['G2', 'D3', 'G3', 'B3'], 'A': ['A2', 'E3', 'A3', 'C#4'], 'Bm': ['B2', 'F#3', 'B3', 'D4']}
BASS = {'D': ('D2', 'A2'), 'G': ('G1', 'D2'), 'A': ('A1', 'E2'), 'Bm': ('B1', 'F#2')}


def secJ():
    for t, d, c in [(45.35, 1.0, 'D'), (46.35, 1.0, 'G'), (47.35, 0.45, 'A'), (47.80, 0.55, 'D'), (48.35, 0.5, 'G'), (48.85, 0.25, 'A')]:
        chord(PADS[c], t, d - 0.03, strings, 0.035, rv=0.35, spread=0.3, att=0.08, rel=0.35, bright=3200)
        put(pizz(BASS[c][0], 1.0, 0.6), t, 0.13, 0.1, 0.2)
        tt = t + 0.25
        while tt < t + d - 0.05:
            for q, nn in enumerate(PADS[c][1:]):
                put(pizz(nn, 1.0, 0.35, bright=1.3), tt, 0.04, -0.15 + 0.15 * q, 0.2)
            tt += 0.5
    for t in (45.65, 46.20):
        chord(['D4', 'F#4', 'A4'], t, 0.18, brass, 0.035, pan=0.25, rv=0.35, spread=0.1, att=0.01, rel=0.15, bright=2400)
    for t in (45.90, 46.45):
        chord(['D4', 'G4', 'B4'], t, 0.18, brass, 0.03, pan=0.25, rv=0.35, spread=0.1, att=0.01, rel=0.15, bright=3000)
    tt = 45.35; j = 0
    while tt < 49.05:
        put(jingle(1.0, j), tt, 0.12 if j % 2 == 0 else 0.07, 0.35 if j % 2 else -0.35, 0.15); tt += 0.25; j += 1
    put(cymbal(2.5, 1.0, 'crash', seed=21), 47.80, 0.12, 0.3, 0.35); put(timpani('D2', 1.0, 2.0), 47.80, 0.24, -0.1, 0.25)
    chord(['D4', 'F#4', 'A4', 'D5'], 47.80, 0.5, brass, 0.04, pan=0.25, rv=0.35, spread=0.1, att=0.01, rel=0.3, bright=3200)
    for i, nn in enumerate(['D5', 'F#5', 'A5', 'D6']):
        put(glock(nn, 1.0, 1.5), 47.80 + i * 0.08, 0.07, -0.3, 0.35)
    for t, nn in [(45.35, 'F#5'), (45.6, 'A5'), (45.85, 'D6'), (46.35, 'B5'), (46.6, 'G5'), (46.85, 'D5'), (47.35, 'C#5'), (47.5, 'E5')]:
        put(glock(nn, 1.0, 1.4), t, 0.06, -0.35, 0.3)


# ---------------- K: CTA (49.10–53.80) ----------------
def secK():
    d = 1.175
    for t, c in [(49.10, 'D'), (50.275, 'Bm'), (51.45, 'G'), (52.625, 'A')]:
        chord(PADS[c], t, d - 0.03, strings, 0.03, rv=0.35, spread=0.3, att=0.12, rel=0.35, bright=2800)
        put(pizz(BASS[c][0], 1.0, 0.6), t, 0.12, 0.1, 0.2); put(pizz(BASS[c][1], 1.0, 0.5), t + d / 2, 0.09, 0.1, 0.2)
        for k in range(4):
            put(jingle(1.0, k), t + k * d / 4, 0.07 if k % 2 == 0 else 0.045, 0.35 if k % 2 else -0.35, 0.15)


# ---------------- L: ending card (53.80–58.10) ----------------
def secL():
    seq = [(53.80, 1.10, ['D2', 'A2', 'D3', 'F#3', 'A3', 'D4'], 'D2'), (54.90, 0.65, ['D2', 'B2', 'D3', 'G3', 'B3', 'D4'], 'D2'),
           (55.55, 0.40, ['E2', 'B2', 'D3', 'G3', 'B3'], 'E2'), (55.95, 0.40, ['A2', 'D3', 'E3', 'G3', 'D4'], 'A1'), (56.35, 0.35, ['A2', 'E3', 'G3', 'C#4'], 'A1')]
    for t, d, pad, bs in seq:
        chord(pad, t, d - 0.02, strings, 0.035, rv=0.4, spread=0.25, att=0.2, rel=0.5, bright=2800)
        put(pizz(bs, 1.0, 0.9), t, 0.10, 0.1, 0.25)
    chord(['D4', 'F#4', 'A4'], 53.80, 2.7, choir, 0.06, rv=0.5, spread=0.4, vowel='o', att=0.8, rel=0.5)
    tt = 53.80; i = 0; arp = ['D3', 'A3', 'D4', 'F#4', 'A4', 'F#4', 'D4', 'A3']
    while tt < 56.6:
        put(harp(arp[i % 8], 1.0, 1.4), tt, 0.04, -0.25 + 0.1 * (i % 4), 0.4); tt += 0.2; i += 1
    for t, nn in [(53.80, 'F#5'), (54.35, 'E5'), (54.62, 'D5'), (54.90, 'B5'), (55.55, 'G5'), (55.95, 'E5'), (56.35, 'C#5')]:
        put(glock(nn, 1.0, 1.8), t, 0.045, -0.3, 0.4)
    t = 56.70
    chord(['D2', 'A2', 'D3', 'F#3', 'A3', 'D4', 'F#4', 'A4', 'D5'], t, 1.0, strings, 0.05, rv=0.45, spread=0.12, att=0.08, rel=0.4, bright=3500)
    chord(['D4', 'F#4', 'A4', 'D5'], t, 1.0, choir, 0.08, rv=0.5, spread=0.4, vowel='a', att=0.1, rel=0.4)
    chord(['D3', 'F#3', 'A3', 'D4'], t, 0.9, brass, 0.05, pan=0.25, rv=0.4, spread=0.1, att=0.05, rel=0.4, bright=2400)
    put(timpani('D2', 1.0, 1.3), t, 0.25, -0.1, 0.25)
    for i, nn in enumerate(['D4', 'F#4', 'A4', 'D5', 'F#5', 'A5', 'D6']):
        put(harp(nn, 1.0, 1.3), t + i * 0.04, 0.05, -0.3 + 0.08 * i, 0.4)
    put(chime('D6', 1.0, 1.4), t + 0.1, 0.07, 0.3, 0.45)
    for i in range(4):
        put(jingle(1.0, i), t + i * 0.1, 0.12, 0.3, 0.2)


def render(bus, ir):
    out = bus.dry.copy()
    for c in range(2):
        out[c] += signal.fftconvolve(bus.wet[c], ir[c])[:N]
    return out


def gate(n, t_cut, fade, t_on=None):
    t = np.arange(n) / SR
    g = np.clip((t_cut - t) / fade, 0, 1)
    return g


if __name__ == '__main__':
    IR = make_ir(2.1, seed=3)
    global_parts = {}
    BUS = Bus(); secA(); A = render(BUS, IR) * gate(N, 8.75, 0.03)
    BUS = Bus(); secD(); D = render(BUS, IR) * gate(N, 23.40, 0.10)
    BUS = Bus()
    for f in (secB, secC, secE, secF, secG, secH, secI, secJ, secK, secL):
        f()
    M = render(BUS, IR)
    mus = A + D + M
    t = np.arange(N) / SR
    mus *= np.clip((58.0 - t) / 0.9, 0, 1) ** 1.5   # final fade by the end of the picture
    mus = mus[:, :int(TOTAL * SR)]
    L = lufs(mus); g = 10 ** ((-20 - L) / 20); mus *= g
    print('music LUFS before norm %.1f, peak after %.2f' % (L, np.abs(mus).max()))
    for a, b, nm in [(0.3, 8.75, 'A chaos'), (9.5, 12.6, 'C sigh'), (12.65, 23.4, 'D problem'), (23.4, 26.4, 'E mystery'), (26.4, 27.7, 'F reveal'), (27.7, 37.85, 'G groove'), (37.85, 39, 'H saved'), (39, 45.35, 'I flight'), (45.35, 49.1, 'J newyear'), (49.1, 53.8, 'K cta'), (53.8, 58, 'L ending')]:
        print('%-10s %.1f LUFS' % (nm, short_term(mus, a, b)))
    np.save('music.npy', mus.astype(np.float32))
    import wave
    pcm = (np.clip(mus.T, -1, 1) * 32767).astype(np.int16)
    with wave.open('music.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
