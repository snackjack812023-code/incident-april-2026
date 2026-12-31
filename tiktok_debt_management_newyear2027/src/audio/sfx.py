#!/usr/bin/env python3
"""Synthesized sound effects placed on the edit (output seconds)."""
import numpy as np, json
from scipy import signal
from synth import SR, tvec, glock, celesta, chime, boom, cymbal, noise_sweep, sine_glide, pan2, make_ir
from modern import kick, snare, impact, rev_swell, riser, lp, hp, bp, clap

TOTAL = 53.18
N = int(TOTAL * SR) + SR
out = np.zeros((2, N)); wet = np.zeros((2, N))
R = np.random.default_rng(77)


def put(x, t0, g=1.0, pan=0.0, rv=0.12):
    i = int(round(t0 * SR))
    if i >= N:
        return
    if i < 0:
        x = x[-i:]; i = 0
    x = x[:N - i] * g
    l, r = pan2(x, pan)
    out[0, i:i + len(x)] += l; out[1, i:i + len(x)] += r
    wet[0, i:i + len(x)] += l * rv; wet[1, i:i + len(x)] += r * rv


def nz(dur):
    return R.standard_normal(int(dur * SR))


# ---------- generators ----------
def whoosh(dur=0.45, f0=300, f1=3500, peak=0.55, seed=0):
    return noise_sweep(dur, f0, f1, amp=1.0, q=1.3, shape='rise-fall', seed=seed, peak=peak)


def tap():
    n = int(0.045 * SR); t = tvec(n)
    blip = np.sin(2 * np.pi * 2100 * t) * np.exp(-t / 0.008)
    ck = hp(R.standard_normal(n), 3000) * np.exp(-t / 0.0025)
    return 0.6 * blip + 0.5 * ck


def key(seed=0):
    n = int(0.03 * SR); t = tvec(n); r = np.random.default_rng(seed)
    f = 1500 + r.uniform(-250, 250)
    return (bp(r.standard_normal(n), f * 0.7, f * 2.2) * np.exp(-t / 0.006) + 0.3 * np.sin(2 * np.pi * f * t) * np.exp(-t / 0.004)) * 0.7


def ding(f1=1318.5, f2=1760.0, gap=0.085, amp=1.0):
    n = int(0.9 * SR); t = tvec(n); y = np.zeros(n)
    for k, f in enumerate([f1, f2]):
        tt = t - k * gap; on = tt >= 0; tt = np.maximum(tt, 0)
        y += on * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt) * np.exp(-tt / 0.08)) * np.exp(-tt / 0.22)
    return amp * y * 0.5


def alert():           # slightly uneasy notification ping
    n = int(0.6 * SR); t = tvec(n)
    y = (np.sin(2 * np.pi * 1245 * t) + 0.7 * np.sin(2 * np.pi * 1175 * t + 0.4)) * np.exp(-t / 0.12)
    y2 = np.sin(2 * np.pi * 932 * np.maximum(t - 0.11, 0)) * (t >= 0.11) * np.exp(-np.maximum(t - 0.11, 0) / 0.14)
    return (y + 0.8 * y2) * 0.35


def error_thud():
    n = int(0.3 * SR); t = tvec(n)
    body = np.sin(2 * np.pi * (90 + 40 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.08)
    buzz = signal.square(2 * np.pi * 150 * t) * np.exp(-t / 0.05) * 0.15
    return lp(body + buzz, 1500) * 0.8


def paper(dur=0.32, seed=0):
    r = np.random.default_rng(seed); n = int(dur * SR); t = tvec(n)
    x = bp(r.standard_normal(n), 1200, 7000) * (np.abs(np.sin(2 * np.pi * (14 + 6 * r.random()) * t)) ** 2 * 0.7 + 0.3)
    return x * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.2 * 0.5


def slap():
    n = int(0.12 * SR); t = tvec(n)
    return (lp(R.standard_normal(n), 2500) * np.exp(-t / 0.018) + 0.6 * np.sin(2 * np.pi * 160 * t) * np.exp(-t / 0.03)) * 0.6


def tick(f=2600, amp=1.0):
    n = int(0.05 * SR); t = tvec(n)
    return amp * (hp(R.standard_normal(n), 2000) * np.exp(-t / 0.003) * 0.6 + np.sin(2 * np.pi * f * t) * np.exp(-t / 0.006))


def tok():               # big clock tick for the countdown
    n = int(0.5 * SR); t = tvec(n)
    body = np.sin(2 * np.pi * 820 * t) * np.exp(-t / 0.05) + 0.6 * np.sin(2 * np.pi * 410 * t) * np.exp(-t / 0.09)
    ck = hp(R.standard_normal(n), 2500) * np.exp(-t / 0.004)
    return (body + 0.8 * ck) * 0.5


def sparkle(dur=0.8, seed=0, n_=14, lo=3000, hi=9000):
    r = np.random.default_rng(seed); n = int(dur * SR); y = np.zeros(n)
    for k in range(n_):
        t0 = r.uniform(0, dur * 0.75); f = r.uniform(lo, hi); i = int(t0 * SR); L = int(0.18 * SR); tt = tvec(L)
        s = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.04) * r.uniform(0.4, 1.0)
        y[i:i + L] += s[:n - i]
    return y * 0.35


def whistle(dur=0.35, seed=0):
    n = int(dur * SR); t = tvec(n); r = np.random.default_rng(seed)
    f = 900 + 1700 * (t / dur) ** 0.7
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    air = bp(r.standard_normal(n), 2500, 8000) * 0.25
    return (tone + air) * (t / dur) ** 0.6 * np.clip((dur - t) / 0.02, 0, 1)


def burst(seed=0, dist=1.0):
    n = int(1.6 * SR); t = tvec(n); r = np.random.default_rng(seed)
    pop = lp(r.standard_normal(n), 1800 * dist + 400) * np.exp(-t / 0.05) + np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.12) * 0.8
    crack = np.zeros(n)
    for k in range(40):
        i = int(r.uniform(0.08, 1.2) * SR); L = int(0.012 * SR)
        crack[i:i + L] += hp(r.standard_normal(L), 3000) * r.uniform(0.2, 1.0) * np.exp(-i / SR / 0.6)
    return (pop * 0.9 + crack * 0.35) * dist


def ticker(dur, seed=0):
    """count-up ticks, decelerating"""
    n = int(dur * SR); y = np.zeros(n); t = 0.0; k = 0
    while t < dur * 0.92:
        i = int(t * SR); s = tick(3200 + 300 * (k % 3), 0.5)
        y[i:i + len(s)] += s[:n - i]; k += 1
        t += 0.028 + 0.16 * (t / dur) ** 2.2
    return y


# ---------- demo recording -> output time ----------
DEMO_MAP = [[19.55, 20.05, 0, 15], [20.05, 20.5, 15, 34], [20.5, 20.95, 34, 60], [20.95, 21.6, 60, 116], [21.6, 22.3, 116, 150], [22.3, 22.65, 150, 162],
            [22.65, 23.3, 162, 206], [23.3, 24.9, 206, 254], [24.9, 25.2, 254, 262], [25.2, 25.95, 262, 290], [25.95, 26.25, 290, 318], [26.25, 26.7, 318, 334],
            [26.7, 26.85, 348, 362], [26.85, 27.4, 362, 380], [27.4, 28.2, 380, 403], [28.2, 29.42, 403, 432]]


def f2t(f):
    for a, b, f0, f1 in DEMO_MAP:
        if f0 <= f <= f1 and f1 > f0:
            return a + (f - f0) / (f1 - f0) * (b - a)
    return None


marks = json.load(open('../rec/log.json'))['log']['m_main']['marks']

# ===================== placement =====================
# hook
put(sparkle(1.2, 1, 18), 0.0, 0.18, 0.0, 0.4)
put(ding(1760, 2349, 0.07), 3.05, 0.10, 0.0, 0.3)
put(whoosh(0.4, 400, 3000, seed=2), 4.75, 0.16, 0.0, 0.2)
# pain
put(whoosh(0.5, 200, 2000, 0.3, seed=3), 4.95, 0.22, 0, 0.2)
for i, t0 in enumerate([5.12, 5.3, 5.5, 5.7, 6.0]):
    put(paper(0.34, i), t0, 0.30, -0.6 + 0.3 * i, 0.15)
for i, t0 in enumerate([5.25, 5.75, 6.6, 7.4]):
    put(alert(), t0, 0.22, [-0.4, 0.4, -0.2, 0.3][i], 0.25)
for t0 in [5.3, 6.95, 7.75, 8.85]:
    put(error_thud(), t0, 0.22, 0, 0.1)
for t0 in [6.2, 7.0]:
    put(slap(), t0, 0.25, 0.3 if t0 < 6.5 else -0.3, 0.1)
k = 0; t0 = 8.8
while t0 < 11.25:
    put(tick(2300 if k % 2 == 0 else 1900, 1.0), t0, 0.10 + 0.08 * (t0 - 8.8) / 2.4, 0.15 if k % 2 else -0.15, 0.1); k += 1; t0 += 0.25
put(whoosh(0.42, 2500, 300, 0.3, seed=4), 11.0, 0.18, 0, 0.2)
# turn -> orb -> reveal
put(sparkle(0.9, 5, 12, 2500, 7000), 14.45, 0.22, 0.5, 0.4)
put(sine_glide(1.0, 400, 1200, amp=0.12, harm=(1.0, 0.4)) * np.hanning(int(1.0 * SR)), 14.45, 0.5, 0.5, 0.4)
put(noise_sweep(1.1, 300, 5000, amp=1.0, q=1.4, shape='rise', seed=6), 14.5, 0.26, 0.3, 0.25)
put(rev_swell(1.0, seed=7), 14.75, 0.25, 0, 0.2)
put(impact(seed=9), 15.75, 0.26, 0, 0.3)
put(sparkle(1.4, 8, 26), 15.76, 0.15, 0, 0.5)
# reveal
put(ding(1568, 2093, 0.06), 15.88, 0.07, 0, 0.35)
put(whoosh(0.5, 200, 1500, seed=10), 16.1, 0.13, -0.2, 0.2)
put(whoosh(0.45, 300, 2500, seed=11), 16.42, 0.12, 0.4, 0.2)
put(sparkle(0.9, 12, 14, 5000, 11000), 16.35, 0.11, 0, 0.4)
put(whoosh(0.55, 250, 3000, seed=12), 18.8, 0.22, 0, 0.2)
# demo UI (taps from the recording log)
for nm in ['tab_debts', 'add', 'name', 'type', 'orig', 'bal', 'mon', 'day', 'save', 'open_new', 'pay', 'psave', 'tab_cal', 'day10', 'day5', 'bell', 'tab_plan', 'slide']:
    t = f2t(marks[nm])
    if t is not None:
        put(tap(), t, 0.22, 0.1, 0.08)
for t in np.linspace(f2t(marks['name'] + 3), f2t(marks['name'] + 18), 7):
    put(key(int(t * 100)), t, 0.16, 0.15, 0.05)
for nm in ['orig', 'bal', 'mon']:
    for j in range(3):
        put(key(j + marks[nm]), f2t(marks[nm] + 3 + j * 2), 0.16, 0.15, 0.05)
put(whoosh(0.3, 600, 3000, seed=13), f2t(marks['add']) + 0.03, 0.12, 0, 0.1)            # sheet opens
put(ding(1318.5, 1975.5, 0.07), f2t(marks['save']) + 0.06, 0.16, 0, 0.25)                 # saved
put(whoosh(0.3, 600, 3000, seed=14), f2t(marks['open_new']) + 0.03, 0.12, 0, 0.1)
put(whoosh(0.25, 800, 3500, seed=15), f2t(marks['pay']) + 0.03, 0.10, 0, 0.1)
put(ding(1568, 2349.3, 0.08), f2t(marks['psave']) + 0.06, 0.18, 0, 0.25)                  # payment recorded
put(sparkle(0.6, 16, 10, 4000, 9000), f2t(marks['psave']) + 0.1, 0.12, 0, 0.3)
put(ding(1760, 1760, 0.0), f2t(marks['bell']) + 0.05, 0.14, 0.2, 0.25)                    # alerts
for j in range(12):
    put(tick(3000 + 60 * j, 0.6), 27.42 + j * 0.065, 0.13, 0.2, 0.05)                    # slider steps
for t0 in [19.6, 22.25, 23.65, 25.15, 26.65]:
    put(whoosh(0.22, 1200, 5000, seed=int(t0 * 10)), t0, 0.08, 0, 0.1)                    # step tags
for t0 in [24.0, 25.75, 27.9]:
    put(ding(1975.5, 2637, 0.06), t0, 0.12, 0, 0.3)                                       # benefits
# presenter + dashboard
put(whoosh(0.45, 300, 2500, seed=20), 29.32, 0.18, 0, 0.2)
put(whoosh(0.5, 200, 1800, seed=21), 31.5, 0.18, 0.3, 0.2)
put(ticker(1.25, 1), 31.8, 0.22, 0.3, 0.1)
put(ding(1975.5, 2637, 0.06), 32.65, 0.12, 0, 0.3)
# countdown + offer
put(whoosh(0.45, 2500, 300, 0.3, seed=22), 34.02, 0.18, 0, 0.2)
for t0 in [34.3, 34.95, 35.6]:
    put(tok(), t0, 0.22, 0, 0.3)
put(riser(1.85, seed=23), 34.3, 0.05, 0, 0.3)
put(impact(seed=24), 36.15, 0.22, 0, 0.3)
for i, (t0, x) in enumerate([(36.15, 260), (36.35, 820), (36.6, 540), (37.0, 180), (37.2, 900), (42.0, 230), (42.2, 860), (42.5, 540), (44.6, 200), (45.3, 880), (50.2, 220), (50.6, 860)]):
    p = (x - 540) / 540 * 0.7; dist = 1.0 if t0 < 44 else 0.55
    put(whistle(0.35, i), t0, 0.07 * dist, p, 0.3); put(burst(i, dist), t0 + 0.35, 0.14, p, 0.45)
put(sparkle(1.6, 25, 30), 36.2, 0.13, 0, 0.5)
put(whoosh(0.5, 300, 2500, seed=26), 37.25, 0.16, 0, 0.2)
put(ding(1318.5, 1318.5, 0.0), 37.95, 0.08, 0, 0.3)
put(noise_sweep(0.22, 1500, 7000, amp=1.0, q=1.2, shape='rise-fall', seed=27, peak=0.4), 39.93, 0.14, 0, 0.1)   # strike slash
put(impact(seed=28)[:int(0.9 * SR)] * np.linspace(1, 0, int(0.9 * SR)) ** 2, 40.1, 0.26, 0, 0.2); put(kick(seed=5), 40.1, 0.26, 0, 0.05); put(snare(seed=6), 40.1, 0.09, 0, 0.25)
put(whoosh(0.45, 500, 3500, seed=29), 41.22, 0.16, 0.3, 0.2)
put(ding(1568, 1568, 0.0), 41.6, 0.08, 0, 0.3)
put(impact(seed=30)[:int(1.0 * SR)] * np.linspace(1, 0, int(1.0 * SR)) ** 2, 42.0, 0.26, 0, 0.25)
put(chime('D6', 1.0, 2.5), 42.02, 0.065, 0, 0.5); put(chime('A6', 1.0, 2.2), 42.06, 0.045, 0.2, 0.5)
put(sparkle(1.6, 31, 34), 42.05, 0.14, 0, 0.5)
# CTA
put(whoosh(0.45, 300, 2500, seed=32), 44.22, 0.18, 0, 0.2)
put(whoosh(0.3, 800, 3500, seed=33), 45.75, 0.12, 0, 0.15)
typed = 7
for j in range(typed):
    put(key(500 + j), 46.35 + j * 0.55 / typed, 0.20, 0.0, 0.05)
put(tap(), 47.35, 0.24, 0.3, 0.1)
put(noise_sweep(0.5, 800, 6000, amp=1.0, q=1.3, shape='rise-fall', seed=34, peak=0.3), 47.38, 0.16, 0.3, 0.2)
for j in range(6):
    put(tick(2800 + 200 * j, 0.5), 47.45 + j * 0.09, 0.10, 0.3, 0.2)
put(whoosh(0.5, 300, 2200, seed=35), 48.3, 0.18, 0, 0.2)
put(ding(1318.5, 1760, 0.07), 49.0, 0.10, 0, 0.3)
put(sparkle(1.0, 36, 16), 49.6, 0.16, 0, 0.45)

if __name__ == '__main__':
    IR = make_ir(1.4, seed=8)
    y = out.copy()
    for c in range(2):
        y[c] += signal.fftconvolve(wet[c], IR[c])[:N]
    y = y[:, :int(TOTAL * SR)]
    print('sfx peak %.2f' % np.abs(y).max())
    np.save('sfx.npy', y.astype(np.float32))
