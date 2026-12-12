"""Assemble the edited audio.
Voice/dialogue = ORIGINAL audio only, cut per EDL (no NR, no EQ, no compression).
The finished mix gets ONE static master gain (-0.6 dB, whole programme) so the AAC encoder never rides gain on peaks.
Music + SFX are synthesized (tonal only, no noise-based sounds) and placed ONLY outside protected test ranges."""
import json, numpy as np, soundfile as sf, sys
sys.path.insert(0, "scripts")
from timeline import SEGS, TOTAL_FRAMES, SR, OUT_FPS, DURATION

orig, sr = sf.read("work/orig_f32.wav", dtype="float64"); assert sr == SR
N = TOTAL_FRAMES * (SR // OUT_FPS)          # exact sample count of the output
XF = int(0.030 * SR); H = XF // 2           # 30 ms equal-power crossfade centred on each cut

voice = np.zeros((N, 2))
for k, s in enumerate(SEGS):
    a = int(round(s["src_in"] * SR)); n = (s["out_f1"] - s["out_f0"]) * (SR // OUT_FPS)
    o = s["out_f0"] * (SR // OUT_FPS)
    pre = H if k > 0 else 0; post = H if k < len(SEGS) - 1 else 0
    chunk = orig[a - pre: a + n + post].copy()
    w = np.ones(len(chunk))
    if pre:  w[:XF] = np.sin(np.linspace(0, np.pi / 2, XF)) ** 1        # equal-power in
    if post: w[-XF:] = np.cos(np.linspace(0, np.pi / 2, XF)) ** 1       # equal-power out
    if k == 0: w[:int(0.008 * SR)] *= np.linspace(0, 1, int(0.008 * SR))  # de-click very first sample
    chunk *= w[:, None]
    voice[o - pre: o + n + post] += chunk

# ---------------------------------------------------------------- music synth (tonal only)
def note_hz(n):  # midi -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)
def env_adsr(n, a, d, s, r, sustain_len):
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = t > sustain_len
    e[rel] *= np.exp(-(t[rel] - sustain_len) / max(r, 1e-4))
    return e
def additive(f, n, bright=2200.0, detune=0.0, phase=0.0):
    t = np.arange(n) / SR; y = np.zeros(n)
    k = 1
    while k * f < 9000:
        amp = (1.0 / k) * np.exp(-(k * f) / bright)
        y += amp * np.sin(2 * np.pi * k * f * (1 + detune) * t + phase * k)
        k += 1
    return y
def pan(y, p):  # p in [-1,1]
    return np.stack([y * np.sqrt((1 - p) / 2), y * np.sqrt((1 + p) / 2)], 1)

BPM = 100.0; BEAT = 60 / BPM
CH = {  # chord tones (midi)
    "Dmaj9": [50, 57, 61, 64, 66], "Gmaj9": [43, 54, 57, 59, 62], "A6": [45, 57, 61, 64, 66],
    "F#m7": [42, 57, 61, 64, 69], "Bm7": [47, 54, 57, 62, 66], "Dadd9": [50, 57, 62, 64, 66]}
BASS = {"Dmaj9": 38, "Gmaj9": 43, "A6": 45, "F#m7": 42, "Bm7": 47, "Dadd9": 38}

def render_cue(chords, length, seed=1):
    """chords: list of (name, start_beat, n_beats)"""
    n = int(length * SR); out = np.zeros((n, 2)); rng = np.random.default_rng(seed)
    for name, sb, nb in chords:
        t0 = int(sb * BEAT * SR); dur = nb * BEAT
        # pad
        for i, m in enumerate(CH[name][1:]):
            ln = min(int((dur + 1.2) * SR), n - t0)
            if ln <= 0: continue
            for dt, pp in ((-0.004, -0.55), (0.0, 0.0), (0.0045, 0.55)):
                y = additive(note_hz(m), ln, bright=1400, detune=dt, phase=rng.uniform(0, 6))
                y *= env_adsr(ln, 0.35, 0.9, 0.75, 0.55, dur) * 0.020
                out[t0:t0 + ln] += pan(y, pp)
        # bass
        bf = note_hz(BASS[name]); ln = min(int((dur + 0.3) * SR), n - t0)
        if ln > 0:
            t = np.arange(ln) / SR
            y = (np.sin(2 * np.pi * bf * t) + 0.25 * np.sin(2 * np.pi * 2 * bf * t)) * env_adsr(ln, 0.015, 0.6, 0.6, 0.12, dur - 0.05) * 0.10
            out[t0:t0 + ln] += pan(y, 0)
        # marimba-like arpeggio, 8th notes
        tones = sorted(CH[name][1:])
        pattern = [0, 2, 1, 3, 2, 4, 3, 1]
        for j in range(int(nb * 2)):
            m = tones[pattern[j % len(pattern)] % len(tones)] + 12
            st = t0 + int(j * BEAT / 2 * SR); ln = min(int(0.9 * SR), n - st)
            if ln <= 0: continue
            t = np.arange(ln) / SR; f = note_hz(m)
            y = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.32) + 0.22 * np.sin(2 * np.pi * 3.98 * f * t) * np.exp(-t / 0.05)
                 + 0.12 * np.sin(2 * np.pi * 2.0 * f * t) * np.exp(-t / 0.12))
            y *= np.minimum(1, t / 0.002) * (0.050 if j % 2 == 0 else 0.038)
            out[st:st + ln] += pan(y, -0.35 if j % 2 == 0 else 0.35)
        # soft kick on beats 1 & 3, tonal rim on 2 & 4
        for b in range(int(nb)):
            st = t0 + int(b * BEAT * SR)
            if b % 2 == 0:
                ln = min(int(0.35 * SR), n - st)
                if ln > 0:
                    t = np.arange(ln) / SR; f = 48 + 90 * np.exp(-t / 0.03)
                    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16) * 0.16
                    out[st:st + ln] += pan(y, 0)
            else:
                ln = min(int(0.06 * SR), n - st)
                if ln > 0:
                    t = np.arange(ln) / SR
                    y = (np.sin(2 * np.pi * 1850 * t) + 0.6 * np.sin(2 * np.pi * 2770 * t)) * np.exp(-t / 0.010) * 0.020
                    out[st:st + ln] += pan(y, 0.15)
    # small room reverb (feedback delay network-ish via sparse echoes of the tonal signal)
    wet = np.zeros_like(out)
    for d, g, p in ((0.031, 0.35, 0), (0.047, 0.30, 1), (0.071, 0.26, 0), (0.097, 0.22, 1), (0.131, 0.17, 0), (0.173, 0.13, 1), (0.229, 0.10, 0), (0.301, 0.07, 1)):
        k = int(d * SR); wet[k:, p] += out[:-k, p] * g; wet[k:, 1 - p] += out[:-k, p] * g * 0.6
    return out + 0.55 * wet

intro_len = next(s for s in SEGS if s["name"] == "test")["out_t0"]      # music must be silent by the start of the protected test section
intro = render_cue([("Dmaj9", 0, 4), ("Gmaj9", 4, 4), ("A6", 8, 3)], intro_len + 0.0, seed=3)
ti = np.arange(len(intro)) / SR
intro *= np.clip((intro_len - 0.08 - ti) / 0.75, 0, 1)[:, None] ** 1.5      # fade to exact zero before test
close_t0 = next(s for s in SEGS if s["name"] == "close")["out_t0"]
outro_len = DURATION - close_t0
outro = render_cue([("Gmaj9", 0, 2), ("A6", 2, 2), ("Bm7", 4, 2), ("Dadd9", 6, 4)], outro_len, seed=5)
to = np.arange(len(outro)) / SR
outro *= (np.clip(to / 0.45, 0, 1) * np.clip((outro_len - to) / 0.9, 0, 1))[:, None]
outro *= 10 ** (-4.0 / 20)                          # closing dialogue is quieter than the hook: keep the bed ~15 dB under it

music = np.zeros((N, 2))
music[:len(intro)] += intro
o0 = int(round(close_t0 * SR)); music[o0:o0 + len(outro)] += outro[:N - o0]

# ---------------------------------------------------------------- SFX (tonal, short; never inside test ranges)
def sfx_impact(L=0.6):
    n = int(L * SR); t = np.arange(n) / SR
    f = 38 + 70 * np.exp(-t / 0.06)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.20)
    y += 0.35 * np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.035) + 0.2 * np.sin(2 * np.pi * 3900 * t) * np.exp(-t / 0.02)
    return pan(y * np.minimum(1, t / 0.0015), 0)
def sfx_pop(L=0.16, f0=420, f1=1150):
    n = int(L * SR); t = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.018)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035) * np.minimum(1, t / 0.001)
    return pan(y, 0)
def sfx_ding(L=1.1, f=1568.0):
    n = int(L * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / d) for a, r, d in ((1, 1, 0.45), (0.5, 2.76, 0.18), (0.25, 5.40, 0.08), (0.3, 2.0, 0.3)))
    return pan(y * np.minimum(1, t / 0.002), 0.1)

sfx = np.zeros((N, 2))
EVENTS = json.load(open("build/sfx_events.json")) if len(sys.argv) > 1 else []
for ev in EVENTS:
    y = {"impact": sfx_impact, "pop": sfx_pop, "ding": sfx_ding}[ev["type"]]()
    y *= 10 ** (ev["gain_db"] / 20)
    s0 = int(ev["t"] * SR); e0 = min(N, s0 + len(y)); sfx[s0:e0] += y[:e0 - s0]

# guard: zero music/SFX inside protected ranges (hard guarantee)
prot = np.zeros(N, bool)
for s in SEGS:
    if s["protected"]:
        prot[int(s["out_t0"] * SR) - H: int(s["out_t1"] * SR) + H] = True
music[prot] = 0; sfx[prot] = 0
leak = float(np.abs(music[prot]).max() + np.abs(sfx[prot]).max()) if prot.any() else 0.0

# music level: scale so its loudness sits ~20 LU under the dialogue
def rms_db(y): return 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12)
mus_mask = np.abs(music).sum(1) > 1e-6
MUSIC_GAIN_DB = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
music *= 10 ** (MUSIC_GAIN_DB / 20)

# auto-duck the MUSIC bus under the dialogue (dialogue itself is never touched)
hop = 240; vm = np.abs(voice).mean(1)
fr = np.sqrt(np.convolve(vm ** 2, np.ones(2400) / 2400, mode="same"))[::hop]
db = 20 * np.log10(fr + 1e-9)
target = np.where(db > -26, -5.0, 0.0)          # -5 dB on music while someone is talking
g = np.zeros_like(target); cur = 0.0
for i, v in enumerate(target):
    coef = 0.35 if v < cur else 0.06           # fast duck, slow recovery
    cur += (v - cur) * coef; g[i] = cur
duck = 10 ** (np.interp(np.arange(N), np.arange(len(g)) * hop, g) / 20)
music *= duck[:, None]

# bus limiter on music+SFX only: never let them push the sum above the dialogue's own peak / full scale
bus = music + sfx
lim = np.maximum(1.0, np.abs(voice).max(1)) * 0.995
over = np.abs(voice + bus).max(1)
gr = np.ones(N)
m = over > lim
if m.any():
    need = np.clip((lim - np.abs(voice).max(1)) / (np.abs(bus).max(1) + 1e-9), 0, 1)
    gr[m] = need[m]
    w = 480
    gr = -np.convolve(-np.pad(gr, w), np.ones(1), mode="same")[w:-w]
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    gr = uniform_filter1d(minimum_filter1d(gr, 960), 960)
bus *= gr[:, None]; music *= gr[:, None]; sfx *= gr[:, None]

# static master gain on the WHOLE programme (a fixed volume offset, not compression/EQ): keeps every sample under
# 0.95 FS so the AAC encoder never engages its per-frame clip-avoidance gain riding on the test audio
MASTER_GAIN_DB = -0.6
mix = (voice + bus) * 10 ** (MASTER_GAIN_DB / 20)
json.dump({"master_gain_db": MASTER_GAIN_DB}, open("build/audio_info.json", "w"))
sf.write("build/voice.wav", voice.astype(np.float32), SR, subtype="FLOAT")
sf.write("build/music.wav", music.astype(np.float32), SR, subtype="FLOAT")
sf.write("build/sfx.wav", sfx.astype(np.float32), SR, subtype="FLOAT")
sf.write("build/mix.wav", mix.astype(np.float32), SR, subtype="FLOAT")
print("samples", N, "dur", N / SR, "leak in protected:", leak)
print("voice peak", np.abs(voice).max(), "mix peak", np.abs(mix).max(), "music rms (where present) dB", rms_db(music[mus_mask]) if mus_mask.any() else None)

# ---------------------------------------------------------------- live meter data (from ORIGINAL dialogue track only)
mono = voice.mean(1); win = 2048; hann = np.hanning(win)
edges = np.geomspace(120, 10000, 17); freqs = np.fft.rfftfreq(win, 1 / SR)
bands, levels = [], []
prev = np.zeros(16); prev_l = 0.0
for i in range(TOTAL_FRAMES):
    c = int((i + 0.5) / OUT_FPS * SR); seg = mono[max(0, c - win // 2): c + win // 2]
    if len(seg) < win: seg = np.pad(seg, (0, win - len(seg)))
    spec = np.abs(np.fft.rfft(seg * hann)) / (win / 4)
    b = np.array([np.sqrt(np.mean(spec[(freqs >= edges[j]) & (freqs < edges[j + 1])] ** 2) + 1e-12) for j in range(16)])
    db = 20 * np.log10(b + 1e-9); v = np.clip((db + 78) / 66, 0, 1)
    prev = np.where(v > prev, v, prev * 0.80 + v * 0.20)       # fast attack, smooth release
    r = rms_db(seg); lv = float(np.clip((r + 66) / 60, 0, 1)); prev_l = lv if lv > prev_l else prev_l * 0.8 + lv * 0.2
    bands.append([round(float(x), 3) for x in prev]); levels.append(round(prev_l, 3))
json.dump({"bands": bands, "level": levels}, open("build/meter.json", "w"))
