#!/usr/bin/env python3
"""Christmas special VO edit: cut TTS role labels, re-time lines, give each character a voice.
Writes vo/vo.wav (48 kHz mono float32), vo/parts.json, web/vo_data.js (timing + lip data)."""
import json, wave, numpy as np, parselmouth
from parselmouth.praat import call
from scipy.signal import resample_poly, butter, sosfilt

SRC = 'vo_raw.wav'
# id, speaker, text, src_a, src_b, gap_after (s)
PARTS = [
 ('S1','santa','ของขวัญถึงไหนแล้ว!?',            3.15, 4.59, 0.30),
 ('S2','santa','คืนนี้จะส่งทันไหม!?',             5.05, 6.47, 0.35),
 ('E1','elf1', 'ผมส่งใน LINE แล้วครับ!',          8.28, 9.50, 0.30),
 ('E2','elf2', 'ผมรออนุมัติอยู่ครับ!',            11.40,12.64,0.35),
 ('E3a','elf3','อ้าว...',                          14.60,14.84,0.32),
 ('E3b','elf3','นึกว่าอีกทีมทำ!',                 15.31,16.23,0.85),
 ('S3a','santa','โอ๊ย...',                         19.54,20.24,0.25),
 ('S3b','santa','คริสต์มาสปีนี้จะรอดไหมเนี่ย!',   20.97,22.75,0.55),
 ('N1','narr','ขนาดซานต้ายังต้องปวดหัวกับการตามงาน',24.42,27.14,0.25),
 ('N2','narr','แล้วบริษัทของคุณล่ะครับ?',         27.65,28.75,0.35),
 ('N3','narr','งานตกหล่น',                        29.36,30.21,0.22),
 ('N4','narr','ไม่รู้ว่าใครรับผิดชอบ',            30.68,31.96,0.22),
 ('N5','narr','ไม่รู้ว่างานถึงไหนแล้ว',           32.51,33.89,0.22),
 ('N6','narr','แถมยังต้องเสียเวลาตามงานทุกวัน',   34.41,36.15,0.55),
 ('N7','narr','แต่ถ้าเรามีระบบติดตามงาน...',      36.67,38.20,0.35),
 ('N8','narr','ที่เปิดขึ้นมาแล้วรู้ทันทีว่า',     38.76,40.44,0.30),
 ('N9','narr','ใครทำอะไร',                        40.98,41.82,0.25),
 ('N10','narr','งานอยู่สถานะไหน',                 42.41,43.62,0.25),
 ('N11','narr','และต้องเสร็จเมื่อไหร่',           44.10,45.06,0.30),
 ('N12','narr','การทำงานก็จะง่ายขึ้นครับ',        45.64,47.09,0.45),
 ('S4a','santa','โฮ่ โฮ่ โฮ่!',                    50.51,52.19,0.25),
 ('S4b','santa','รู้งี้ใช้ระบบตั้งนานแล้ว!',      52.77,55.15,0.70),
 ('N13','narr','และคริสต์มาสปีนี้...',            58.07,59.15,0.35),
 ('N14','narr','ผมมีของขวัญมาฝากทุกคนครับ',       59.68,61.10,0.35),
 ('N15','narr','แจกฟรี!',                          61.62,62.27,0.30),
 ('N16','narr','ระบบติดตามงาน Task Management System',62.90,65.36,0.35),
 ('N17','narr','ให้ปีใหม่ของคุณ',                 65.90,66.87,0.22),
 ('N18','narr','เริ่มต้นด้วยการทำงานที่เป็นระบบมากกว่าเดิม',67.45,69.59,0.40),
 ('N19','narr','ใครอยากได้ระบบนี้ พิมพ์คำว่า Merry Christmas ไว้ในคอมเมนต์ได้เลยครับ!',69.92,74.26,0.45),
 ('N20','narr','Merry Christmas และสวัสดีปีใหม่ครับ!',74.78,77.18,0.0),
]
START = 0.60      # first line starts here (hook)
HOLD = 1.60       # ending hold after the last word
# voice design: pitch ratio, formant ratio, pitch-range factor
VOICE = {'santa': (0.80, 0.90, 1.10), 'elf1': (1.28, 1.11, 1.10),
         'elf2': (1.16, 1.06, 0.95), 'elf3': (1.42, 1.15, 1.20), 'narr': None}
GAIN_DB = {'S1': 1.0, 'S2': 1.0, 'S3a': -1.5, 'N15': 1.0}

def load(p):
    w = wave.open(p, 'rb'); sr = w.getframerate()
    return sr, np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768

def env_db(x, sr, hop=0.005):
    h = int(sr * hop); n = len(x) // h
    return 20 * np.log10(np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9)

def refine(db, a, b, lo, hi, hop=0.005, thr=-52.0):
    """grow [a,b] outward to include soft onsets/tails, not beyond [lo,hi]."""
    i = int(a / hop)
    while i > int(lo / hop) and db[i - 1] > thr: i -= 1
    j = int(b / hop)
    while j < min(len(db), int(hi / hop)) and db[j] > thr: j += 1
    return i * hop, j * hop

def change_voice(x, sr, spec):
    if spec is None: return x
    pr, fr, rng = spec
    pad = np.zeros(int(0.12 * sr))
    snd = parselmouth.Sound(np.concatenate([pad, x, pad]), sampling_frequency=sr)
    pitch = snd.to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=450)
    f0 = pitch.selected_array['frequency']; f0 = f0[f0 > 0]
    med = float(np.median(f0)) if len(f0) else 130.0
    out = call(snd, 'Change gender', 70, 450, fr, med * pr, rng, 1.0)
    y = out.values[0]
    n0 = len(pad); y = y[n0:n0 + len(x)]
    if len(y) < len(x): y = np.pad(y, (0, len(x) - len(y)))
    return y

def eq_chain(y, sr, spk):
    # high-pass + gentle tone per character (FFT-domain zero-phase shelves/peaks)
    hp = 115 if spk.startswith('elf') else 70
    y = sosfilt(butter(2, hp, 'highpass', fs=sr, output='sos'), y)
    N = len(y); Y = np.fft.rfft(y); f = np.fft.rfftfreq(N, 1 / sr)
    def peak(fc, g, q):
        bw = fc / q; return g * np.exp(-0.5 * ((f - fc) / (bw / 2)) ** 2)
    def shelf_lo(fc, g): return g / (1 + (f / fc) ** 2)
    def shelf_hi(fc, g): return g / (1 + (fc / np.maximum(f, 1)) ** 2)
    gdb = peak(300, -1.5, 1.2) + peak(3500, 1.5, 1.0) + shelf_hi(9000, 1.0)
    if spk == 'santa': gdb += shelf_lo(160, 2.5) + peak(2600, -1.0, 1.4)
    if spk.startswith('elf'): gdb += peak(4200, 2.0, 1.2)
    if spk == 'elf2': gdb += peak(1300, 2.0, 2.5)    # a little nasal
    Y *= 10 ** (gdb / 20)
    return np.fft.irfft(Y, N)

def active_rms_db(y, sr):
    d = env_db(y, sr, 0.01); v = d[d > d.max() - 25]
    return 10 * np.log10(np.mean(10 ** (v / 10)))

def main():
    sr0, x = load(SRC)
    db = env_db(x, sr0)
    SR = 48000
    clips = []
    for k, (pid, spk, txt, a, b, gap) in enumerate(PARTS):
        lo = (PARTS[k - 1][4] + a) / 2 if k else max(0, a - 0.2)
        hi = (b + PARTS[k + 1][3]) / 2 if k + 1 < len(PARTS) else len(x) / sr0
        ra, rb = refine(db, a, b, lo, hi)
        seg = x[int(ra * sr0):int(rb * sr0)].copy()
        seg = change_voice(seg, sr0, VOICE[spk])
        seg = resample_poly(seg, SR, sr0)
        seg = eq_chain(seg, SR, spk)
        nf_in, nf_out = int(0.008 * SR), int(0.025 * SR)
        seg[:nf_in] *= np.linspace(0, 1, nf_in); seg[-nf_out:] *= np.linspace(1, 0, nf_out)
        clips.append([pid, spk, txt, ra, rb, gap, seg])
    # level match: equal active RMS, then per-line offsets
    ref = np.median([active_rms_db(c[6], SR) for c in clips])
    for c in clips:
        c[6] *= 10 ** ((ref - active_rms_db(c[6], SR) + GAIN_DB.get(c[0], 0)) / 20)
    total = START + sum(len(c[6]) / SR + c[5] for c in clips) + HOLD
    out = np.zeros(int(np.ceil(total * SR)) + SR)
    t = START; meta = []
    for pid, spk, txt, ra, rb, gap, seg in clips:
        i = int(round(t * SR)); out[i:i + len(seg)] += seg
        meta.append(dict(id=pid, spk=spk, text=txt, src=[round(ra, 3), round(rb, 3)],
                         t0=round(t, 3), t1=round(t + len(seg) / SR, 3)))
        t += len(seg) / SR + gap
    end_voice = meta[-1]['t1']; total = end_voice + HOLD
    out = out[:int(round(total * SR))]
    pk = np.abs(out).max(); out *= 0.5 / pk          # headroom; mix sets final level
    with wave.open('vo/vo.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    np.save('vo/vo48.npy', out.astype(np.float32))
    json.dump(dict(total=round(total, 3), parts=meta), open('vo/parts.json', 'w'), ensure_ascii=False, indent=1)
    # lip data at 60 Hz per part: open (0..99) and wide (0..99)
    FR = 60; hop = SR // FR; lip = {}
    for m in meta:
        i0 = int(m['t0'] * SR); i1 = int(m['t1'] * SR); seg = out[i0:i1]
        n = len(seg) // hop; op = []; wd = []
        sm_o = 0.0
        for j in range(n + 1):
            f = seg[j * hop:(j + 1) * hop + hop]
            if len(f) < 64: f = np.pad(f, (0, 64 - len(f)))
            r = np.sqrt(np.mean(f ** 2)) + 1e-9; d = 20 * np.log10(r / 0.5)
            o = np.clip((d + 42) / 30, 0, 1)
            sm_o = o if o > sm_o else sm_o * 0.55 + o * 0.45
            S = np.abs(np.fft.rfft(f * np.hanning(len(f)))); fr = np.fft.rfftfreq(len(f), 1 / SR)
            band = (fr > 250) & (fr < 4000)
            c = (S[band] * fr[band]).sum() / (S[band].sum() + 1e-9)
            op.append(int(round(sm_o * 99))); wd.append(int(np.clip((c - 900) / 1700, 0, 1) * 99))
        lip[m['id']] = dict(o=op, w=wd)
    js = 'window.VO=' + json.dumps(dict(total=round(total, 3), parts=meta), ensure_ascii=False) + ';\n'
    js += 'window.LIP=' + json.dumps(lip, separators=(',', ':')) + ';\n'
    open('web/vo_data.js', 'w').write(js)
    for m in meta: print(f"{m['id']:4s} {m['spk']:6s} {m['t0']:6.2f}-{m['t1']:6.2f}  {m['text']}")
    print('voice end', end_voice, 'total', round(total, 3))

if __name__ == '__main__':
    main()
