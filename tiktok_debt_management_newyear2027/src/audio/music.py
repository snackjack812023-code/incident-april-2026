#!/usr/bin/env python3
"""Original premium-fintech / New Year score, synthesized to the edit (output seconds).
Grid: 117.65 bpm (beat 0.51 s), bar lines land exactly on the reveal (15.75 s) and the 2027 burst (36.15 s)."""
import numpy as np, wave
from scipy import signal
from synth import SR, nf, strings, glock, celesta, chime, boom, cymbal, timp_roll, pan2, make_ir
from modern import *
from loud import lufs, short_term

TOTAL = 53.18
N = int(TOTAL * SR) + SR
BEAT, BAR, T0 = 0.51, 2.04, 15.75
bar = lambda k: T0 + k * BAR


class Bus:
    def __init__(self):
        self.dry = np.zeros((2, N)); self.wet = np.zeros((2, N))

    def put(self, x, t0, g=1.0, pan=0.0, rv=0.2):
        i = int(round(t0 * SR))
        if i >= N:
            return
        if i < 0:
            x = x[-i:]; i = 0
        x = x[:N - i] * g
        l, r = pan2(x, pan)
        self.dry[0, i:i + len(x)] += l; self.dry[1, i:i + len(x)] += r
        self.wet[0, i:i + len(x)] += l * rv; self.wet[1, i:i + len(x)] += r * rv

    def render(self, ir):
        out = self.dry.copy()
        for c in range(2):
            out[c] += signal.fftconvolve(self.wet[c], ir[c])[:N]
        return out


CH = {
    'D': (['D3', 'A3', 'D4', 'F#4'], 'D2', ['D4', 'F#4', 'A4', 'D5']),
    'Dadd9': (['D3', 'A3', 'E4', 'F#4'], 'D2', ['D4', 'E4', 'F#4', 'A4']),
    'Bm': (['B2', 'F#3', 'B3', 'D4'], 'B1', ['B3', 'D4', 'F#4', 'B4']),
    'G': (['G2', 'D3', 'G3', 'B3'], 'G1', ['G3', 'B3', 'D4', 'G4']),
    'Gmaj7': (['G2', 'D3', 'F#3', 'B3'], 'G1', ['G3', 'B3', 'D4', 'F#4']),
    'Gadd9': (['G2', 'D3', 'A3', 'B3'], 'G1', ['G3', 'A3', 'B3', 'D4']),
    'A': (['A2', 'E3', 'A3', 'C#4'], 'A1', ['A3', 'C#4', 'E4', 'A4']),
    'Asus4': (['A2', 'E3', 'A3', 'D4'], 'A1', ['A3', 'D4', 'E4', 'A4']),
    'A/C#': (['C#3', 'E3', 'A3', 'C#4'], 'C#2', ['A3', 'C#4', 'E4', 'A4']),
    'Em': (['E3', 'G3', 'B3', 'D4'], 'E2', ['E4', 'G4', 'B4', 'D5']),
    'F#sus4': (['F#2', 'C#3', 'F#3', 'B3'], 'F#1', ['F#3', 'B3', 'C#4', 'F#4']),
    'F#': (['F#2', 'C#3', 'F#3', 'A#3'], 'F#1', ['F#3', 'A#3', 'C#4', 'F#4']),
}
KICKS = []          # kick times -> sidechain


def pad(bus, ch, t0, dur, g=0.05, cutoff=2200, att=0.35, rel=0.7, rv=0.35, str_g=0.6):
    notes = CH[ch][0]
    for i, nn in enumerate(notes):
        p = -0.35 + 0.7 * i / (len(notes) - 1)
        bus.put(spad(nn, dur, att=att, rel=rel, cutoff=cutoff, seed=i + int(t0 * 7)), t0, g, p, rv)
        if str_g:
            bus.put(strings(nn, dur, att=att + 0.1, rel=rel, bright=2600, seed=i * 3 + int(t0 * 5)), t0, g * str_g, -p, rv + 0.1)


def bassline(bus, ch, t0, beats=4, pat='8', g=0.22, note=None):
    root = note or CH[ch][1]
    if pat == '8':
        for i in range(beats * 2):
            bus.put(sub(root, BEAT / 2 * 0.8, att=0.006, rel=0.04), t0 + i * BEAT / 2, g * (1.0 if i % 2 == 0 else 0.8), 0, 0.0)
    elif pat == 'long':
        bus.put(sub(root, beats * BEAT * 0.95, att=0.03, rel=0.2), t0, g, 0, 0.0)
    elif pat == 'push':     # syncopated
        for i, (b, d) in enumerate([(0, 0.7), (0.75, 0.2), (1.5, 0.45), (2.0, 0.7), (2.75, 0.2), (3.5, 0.45)]):
            if b < beats:
                bus.put(sub(root, d * BEAT, att=0.006, rel=0.05), t0 + b * BEAT, g, 0, 0.0)


def arp(bus, ch, t0, beats=4, div=4, g=0.05, bright=1.2, pat=(0, 1, 2, 3, 2, 1, 2, 3), oct_up=False, pan=0.25, rv=0.25):
    tones = CH[ch][2]
    step = BEAT / div
    for i in range(int(beats * div)):
        nn = tones[pat[i % len(pat)]]
        if oct_up and i % 8 >= 4:
            nn = nn[:-1] + str(int(nn[-1]) + 1)
        acc = 1.0 if i % 4 == 0 else 0.72
        bus.put(pluck(nn, 0.32, bright=bright, seed=i), t0 + i * step, g * acc, pan * (1 if (i // 2) % 2 else -1), rv)


def drums(bus, k0, k1, kick_pat='4', clap_on=True, hats='16', open_hats=False, lvl=1.0, fill_last=False):
    for k in range(k0, k1):
        t = bar(k)
        for b in range(4):
            tb = t + b * BEAT
            if kick_pat == '4' or (kick_pat == 'half' and b in (0, 2)) or (kick_pat == 'one' and b == 0):
                bus.put(kick(seed=k * 4 + b), tb, 0.55 * lvl, 0, 0.02); KICKS.append(tb)
            if clap_on and b in (1, 3):
                bus.put(clap(seed=k * 4 + b), tb, 0.30 * lvl, 0.05, 0.3)
            if hats == '16':
                for s in range(4):
                    bus.put(shaker(seed=k * 16 + b * 4 + s), tb + s * BEAT / 4, (0.22 if s % 2 else 0.13) * lvl, 0.3, 0.1)
            elif hats == '8':
                bus.put(hat(seed=k * 8 + b), tb + BEAT / 2, 0.16 * lvl, 0.25, 0.1)
            if open_hats:
                bus.put(hat(open_=True, seed=k * 8 + b), tb + BEAT / 2, 0.11 * lvl, -0.25, 0.15)
        if fill_last and k == k1 - 1:
            for s in range(8):
                bus.put(snare(seed=k * 8 + s), t + 2 * BEAT + s * BEAT / 4, (0.08 + 0.025 * s) * lvl, 0.0, 0.25)


def sidechain(n, times, depth=0.55, rel=0.16):
    g = np.ones(n); L = int(0.6 * SR); tt = np.arange(L) / SR
    curve = 1 - depth * np.exp(-tt / rel) * np.clip(tt / 0.004, 0, 1) - depth * (tt < 0.004) * (1 - np.clip(tt / 0.004, 0, 1))
    for tk in times:
        i = int(round(tk * SR))
        if 0 <= i < n:
            j = min(n, i + L); g[i:j] = np.minimum(g[i:j], curve[:j - i])
    return g


def gate(t_cut, fade, t_on=None, fade_on=0.0):
    t = np.arange(N) / SR
    g = np.clip((t_cut - t) / fade, 0, 1)
    if t_on is not None:
        g *= np.clip((t - t_on) / max(fade_on, 1e-3), 0, 1)
    return g


# ---------------- A: intro 0–5.05 (Dadd9 -> Gmaj7, curious, light) ----------------
def secA(M, P):
    pad(P, 'Dadd9', 0.0, 2.7, g=0.040, cutoff=1900, att=0.5)
    pad(P, 'Gmaj7', 2.55, 2.6, g=0.040, cutoff=1900, att=0.6, rel=0.5)
    for i, nn in enumerate(['D5', 'F#5', 'A5', 'D6']):
        M.put(celesta(nn, 1.0, 1.6), 0.02 + i * 0.07, 0.045, -0.3 + 0.2 * i, 0.45)
    M.put(glock('A6', 1.0, 2.0), 0.02, 0.03, 0.3, 0.5)
    # e-piano motif (sparse, around the speech)
    for t, nn, g in [(1.47, 'A4', 0.05), (1.73, 'D5', 0.045), (2.0, 'E5', 0.04), (2.55, 'B4', 0.05), (3.06, 'D5', 0.045), (3.57, 'C#5', 0.05), (4.08, 'F#4', 0.04), (4.59, 'A4', 0.04)]:
        M.put(epiano(nn, 1.3), t, g, 0.15, 0.35)
    for i in range(14):
        t = 1.47 + i * BEAT / 2
        nn = ['D3', 'A3'][i % 2] if t < 3.51 else ['G2', 'D3'][i % 2]
        P.put(lp(pluck(nn, 0.3, bright=0.6, seed=i), 1200), t, 0.05, 0, 0.1)
    P.put(sub('D2', 1.9, att=0.4, rel=0.4), 1.47, 0.08); P.put(sub('G1', 1.4, att=0.2, rel=0.3), 3.51, 0.08)
    M.put(rev_swell(0.55, seed=1), 4.5, 0.18, 0, 0.2)


# ---------------- B: pain 5.05–11.42 (B minor, anxious pulse) ----------------
def secB(M):
    M.put(boom(1.0, 1.8, 70, 28), 5.05, 0.30, 0, 0.2)
    M.put(cymbal(2.0, 1.0, 'crash', seed=4), 5.05, 0.05, -0.2, 0.3)
    for ch, t0, d in [('Bm', 5.05, 2.6), ('G', 7.59, 2.1), ('Em', 9.63, 1.05), ('F#sus4', 10.65, 0.5), ('F#', 11.1, 0.4)]:
        pad(M, ch, t0, d, g=0.042, cutoff=950, att=0.25, rel=0.35, str_g=0.8)
        M.put(sub(CH[ch][1], d, att=0.05, rel=0.2), t0, 0.12, 0, 0)
    # anxious low 16th pulse
    for i in range(int((11.35 - 5.55) / (BEAT / 4))):
        t = 5.55 + i * BEAT / 4
        root = 'B1' if t < 7.59 else ('G1' if t < 9.63 else ('E2' if t < 10.65 else 'F#1'))
        nn = root if i % 4 != 2 else root[:-1] + str(int(root[-1]) + 1)
        M.put(lp(pluck(nn, 0.16, bright=0.5, seed=i), 700), t, 0.10 * (1.0 if i % 4 == 0 else 0.6) * (0.8 + 0.35 * (t - 5.5) / 6), 0, 0.05)
    # heartbeat (lub-dub), accelerating
    for t in [5.55, 6.57, 7.59, 8.61, 9.63, 10.14, 10.65, 10.95, 11.2]:
        M.put(kick(dur=0.3, f0=110, f1=40, click=0.05), t, 0.30, 0, 0.05); M.put(kick(dur=0.25, f0=95, f1=38, click=0.0), t + 0.16, 0.18, 0, 0.05)
    # rising tension: high string tremolo F#5 -> G5
    tr = strings('F#5', 2.6, att=1.6, rel=0.2, bright=4000, seed=9, vib=0.25)
    M.put(tr, 8.8, 0.022, 0.25, 0.3)


# ---------------- C: turn 11.42–15.75 (breath, then build) ----------------
def secC(M, P):
    pad(P, 'Gadd9', 11.42, 2.25, g=0.038, cutoff=1500, att=0.6, rel=0.6)
    P.put(sub('G1', 2.2, att=0.5, rel=0.5), 11.42, 0.07)
    for t, nn in [(11.67, 'D5'), (12.18, 'B4'), (12.69, 'A4'), (13.2, 'D5')]:
        M.put(epiano(nn, 1.4), t, 0.045, 0.2, 0.4)
    # build bar
    pad(P, 'Asus4', 13.71, 1.0, g=0.042, cutoff=1800, att=0.3, rel=0.2)
    pad(P, 'A', 14.73, 0.85, g=0.05, cutoff=3200, att=0.2, rel=0.1)
    P.put(sub('A1', 1.85, att=0.1, rel=0.1), 13.71, 0.10)
    for i in range(8):
        M.put(snare(seed=40 + i), 13.71 + i * BEAT / 2, 0.035 + 0.008 * i, 0, 0.25)
    for i in range(12):
        M.put(snare(seed=60 + i), 15.75 - 2 * BEAT + i * BEAT / 4 - 0.13, 0.07 + 0.012 * i, 0, 0.25)
    arp(P, 'A', 14.73, beats=1.75, div=4, g=0.04, bright=1.6, pat=(0, 1, 2, 3), pan=0.2)
    M.put(riser(1.9, seed=3), 13.72, 0.10, 0, 0.3)
    M.put(cymbal(1.9, 1.0, 'swell', seed=6), 13.72, 0.10, 0, 0.3)


# ---------------- D: reveal 15.75–19.83 ----------------
def secD(M, P):
    t = bar(0)
    M.put(impact(seed=1), t, 0.40, 0, 0.25); M.put(cymbal(3.2, 1.0, 'crash', seed=7), t, 0.16, 0.1, 0.4)
    M.put(kick(seed=99), t, 0.6, 0, 0.05); KICKS.append(t)
    pad(P, 'D', t, 2.0, g=0.055, cutoff=3200, att=0.02, rel=0.4)
    pad(P, 'A/C#', bar(1), 1.0, g=0.05, cutoff=3000, att=0.08, rel=0.2)
    pad(P, 'Bm', bar(1) + 2 * BEAT, 1.02, g=0.05, cutoff=3000, att=0.08, rel=0.3)
    for i, nn in enumerate(['D5', 'F#5', 'A5', 'D6']):
        M.put(glock(nn, 1.0, 1.8), t + 0.02 + i * 0.06, 0.035, -0.3 + 0.2 * i, 0.5)
    for k in (0, 1):
        for b in range(4):
            tb = bar(k) + b * BEAT
            if b in (0, 2) and not (k == 0 and b == 0):
                M.put(kick(seed=k * 4 + b + 100), tb, 0.42, 0, 0.02); KICKS.append(tb)
            if k == 1:
                M.put(hat(seed=k * 8 + b), tb + BEAT / 2, 0.12, 0.25, 0.1)
    bassline(P, 'D', bar(0), 4, 'long', g=0.16); bassline(P, 'A', bar(1), 2, 'long', g=0.16, note='C#2'); bassline(P, 'Bm', bar(1) + 2 * BEAT, 2, 'long', g=0.16)
    for i, nn in enumerate(['D4', 'A4', 'F#4', 'A4', 'D5', 'A4', 'F#4', 'A4', 'C#4', 'A4', 'E4', 'A4', 'B3', 'F#4', 'D4', 'F#4']):
        M.put(epiano(nn, 0.6, index=1.6), bar(0) + i * BEAT / 2, 0.035, 0.2 if i % 2 else -0.2, 0.3)
    M.put(rev_swell(0.7, seed=2), bar(2) - 0.7, 0.16, 0, 0.2)


# ---------------- E: demo groove 19.83–30.03 ----------------
def secE(M, P):
    prog = ['D', 'Bm', 'G', 'A', 'D']
    drums(M, 2, 7, '4', True, '16', open_hats=False, lvl=0.9)
    for j, ch in enumerate(prog):
        k = 2 + j; t = bar(k)
        pad(P, ch, t, BAR, g=0.035, cutoff=2400, att=0.05, rel=0.25)
        bassline(P, ch, t, 4, 'push', g=0.20)
        arp(P, ch, t, beats=4, div=4, g=0.038, bright=1.3, oct_up=(j % 2 == 1))
    M.put(cymbal(2.5, 1.0, 'crash', seed=8), bar(2), 0.07, -0.2, 0.3)


# ---------------- F: bridge 30.03–34.11 (breakdown) + G build 34.11–36.15 ----------------
def secF(M, P):
    for j, ch in enumerate(['Bm', 'G']):
        t = bar(7 + j)
        pad(P, ch, t, BAR, g=0.042, cutoff=1700, att=0.25, rel=0.4)
        bassline(P, ch, t, 4, 'long', g=0.15)
    drums(M, 7, 9, 'half', False, '8', lvl=0.6)
    for i, nn in enumerate(['F#4', 'B4', 'D5', 'B4', 'G4', 'B4', 'D5', 'G5']):
        M.put(epiano(nn, 0.9, index=1.4), bar(7) + i * BEAT, 0.04, 0.2 if i % 2 else -0.2, 0.35)
    t = bar(9)
    pad(P, 'Asus4', t, 2 * BEAT, g=0.045, cutoff=2000, att=0.1, rel=0.1)
    pad(P, 'A', t + 2 * BEAT, 2 * BEAT - 0.1, g=0.05, cutoff=3600, att=0.1, rel=0.05)
    P.put(sub('A1', BAR - 0.12, att=0.05, rel=0.05), t, 0.11)
    for i in range(16):
        M.put(snare(seed=200 + i), t + i * BEAT / 4, 0.03 + 0.007 * i, 0, 0.25)
    M.put(riser(BAR - 0.1, seed=7), t, 0.12, 0, 0.3); M.put(cymbal(BAR - 0.1, 1.0, 'swell', seed=9), t, 0.11, 0, 0.3)


# ---------------- H: anthem 36.15–44.31 ----------------
def secH(M, P):
    prog = ['D', 'A', 'Bm', 'G']
    t = bar(10)
    M.put(impact(seed=5), t, 0.42, 0, 0.25)
    for k in (10, 12, 13):
        M.put(cymbal(3.0, 1.0, 'crash', seed=k), bar(k), 0.13 if k == 10 else 0.08, 0.15, 0.4)
    drums(M, 10, 14, '4', True, '16', open_hats=True, lvl=1.0)
    for j, ch in enumerate(prog):
        tk = bar(10 + j)
        pad(P, ch, tk, BAR, g=0.05, cutoff=3400, att=0.03, rel=0.3)
        bassline(P, ch, tk, 4, '8', g=0.20)
        arp(P, ch, tk, beats=4, div=4, g=0.034, bright=1.6, oct_up=True)
    # celebratory bell cascade on the burst + sparkles in the speech gaps
    for i, nn in enumerate(['D6', 'A5', 'F#5', 'D5', 'A5', 'D6']):
        M.put(glock(nn, 1.0, 1.6), t + i * BEAT / 4, 0.045, 0.3 - 0.12 * i, 0.5)
    for tg, notes in [(37.1, ['F#5', 'A5']), (39.68, ['E5', 'A5']), (41.28, ['F#5', 'B5']), (44.1, ['D5', 'G5'])]:
        for i, nn in enumerate(notes):
            M.put(glock(nn, 1.0, 1.4), tg + i * 0.1, 0.04, 0.25, 0.5)


# ---------------- I: CTA 44.31–53.18 + ending ----------------
def secI(M, P):
    prog = [('D', 44.31, 4), ('Bm', 46.35, 4), ('G', 48.39, 2), ('A', 49.41, 2)]
    drums(M, 14, 17, '4', False, '8', open_hats=False, lvl=0.7)
    for k in (14, 15, 16):
        for b in (3,):
            M.put(clap(seed=300 + k), bar(k) + b * BEAT, 0.16, 0.05, 0.3)
    for ch, t, beats in prog:
        pad(P, ch, t, beats * BEAT, g=0.042, cutoff=2600, att=0.05, rel=0.3)
        bassline(P, ch, t, beats, 'push' if beats == 4 else '8', g=0.17)
        arp(P, ch, t, beats=beats, div=2, g=0.034, bright=1.2, pat=(0, 1, 2, 3))
    # final chord + sting
    t = bar(17)
    M.put(kick(seed=400), t, 0.5, 0, 0.05); KICKS.append(t)
    M.put(cymbal(3.5, 1.0, 'crash', seed=17), t, 0.09, 0.1, 0.45)
    pad(P, 'D', t, 2.6, g=0.05, cutoff=2800, att=0.05, rel=1.4)
    P.put(sub('D2', 2.2, att=0.02, rel=0.8), t, 0.15)
    for i, nn in enumerate(['D5', 'F#5', 'A5', 'D6', 'F#6']):
        M.put(glock(nn, 1.0, 2.2), 51.75 + i * 0.075, 0.05, -0.3 + 0.15 * i, 0.55)
    M.put(chime('D6', 1.0, 2.5), 51.78, 0.03, 0.2, 0.5)


if __name__ == '__main__':
    IR = make_ir(1.8, seed=5)
    # pain section on its own bus (hard stop at 11.42)
    MB = Bus(); secB(MB); B = MB.render(IR) * gate(11.42, 0.3, 5.0, 0.04)
    M, P = Bus(), Bus()
    for f in (secA, secC, secD, secE, secF, secH, secI):
        f(M, P)
    sc = sidechain(N, KICKS, depth=0.5, rel=0.15)
    P.dry *= sc; P.wet *= sc
    A = (M.render(IR) + P.render(IR))
    t = np.arange(N) / SR
    A *= np.clip(1 - (t - 4.98) / 0.12, 0, 1) * (t < 5.2) + (t >= 5.2) * np.clip((t - 11.42) / 0.05, 0, 1)   # mute A/C bus under the pain section
    mus = A + B
    mus *= np.clip((53.18 - t) / 0.6, 0, 1) ** 1.3
    mus = mus[:, :int(TOTAL * SR)]
    L = lufs(mus); mus *= 10 ** ((-20 - L) / 20)
    print('music LUFS before norm %.1f, peak after %.2f' % (L, np.abs(mus).max()))
    for a, b, nm in [(0, 5.05, 'A intro'), (5.05, 11.42, 'B pain'), (11.42, 15.75, 'C turn'), (15.75, 19.83, 'D reveal'), (19.83, 30.03, 'E demo'), (30.03, 34.11, 'F bridge'), (34.11, 36.15, 'G build'), (36.15, 44.31, 'H anthem'), (44.31, 50.43, 'I cta'), (50.43, 53.18, 'J end')]:
        print('%-10s %.1f LUFS' % (nm, short_term(mus, a, b)))
    np.save('music.npy', mus.astype(np.float32))
    pcm = (np.clip(mus.T, -1, 1) * 32767).astype(np.int16)
    with wave.open('music.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
