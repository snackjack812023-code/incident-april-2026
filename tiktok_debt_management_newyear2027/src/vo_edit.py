#!/usr/bin/env python3
"""Debt Management System ad: re-time the voice lines (tighter pauses, no speed change).
Writes vo/vo.wav (48 kHz), vo/vo48.npy, vo/parts.json, web/vo_data.js (line + cue timing, mouth data)."""
import json, wave, numpy as np
from scipy.signal import resample_poly, butter, sosfilt

SRC = 'vo_raw.wav'
# id, cues [(text, src split start)], src_a, src_b, gap_after
# {..} marks a highlighted keyword in the subtitle
PARTS = [
 ('L1',  [('ปีใหม่แล้ว...', None)],                                   0.00,  1.48, 0.30),
 ('L2',  [('คุณรู้หรือยังครับ', None), ('ว่าตัวเองมี{หนี้ทั้งหมด}เท่าไหร่?', 2.89)], 1.87, 4.76, 0.30),
 ('L3',  [('เดือนนี้ต้องจ่ายกี่บาท?', None)],                          5.25,  6.80, 0.22),
 ('L4',  [('หนี้แต่ละก้อนเหลือเท่าไหร่?', None)],                      7.33,  8.98, 0.22),
 ('L5',  [('แล้วอีกนานแค่ไหน', None), ('ถึงจะปลดหนี้ได้?', 10.70)],    9.38, 11.77, 0.30),
 ('L6',  [('ถ้าคุณยังตอบคำถามเหล่านี้ไม่ได้...', None)],               12.40, 14.28, 0.35),
 ('L7',  [('ผมอยากให้ลองใช้ระบบนี้ครับ', None)],                       14.81, 16.52, 0.40),
 ('L8',  [('Debt Management System', None)],                           17.41, 18.90, 0.25),
 ('L9',  [('ระบบบริหารจัดการหนี้สิน', None)],                          19.40, 21.23, 0.22),
 ('L10', [('ที่รวบรวม{หนี้ทั้งหมด}', None), ('ของคุณไว้ในที่เดียว', 22.60)], 21.51, 23.94, 0.22),
 ('L11', [('บันทึกการชำระเงิน', None)],                                24.54, 25.76, 0.20),
 ('L12', [('ดูยอดหนี้คงเหลือ', None)],                                 26.28, 27.57, 0.20),
 ('L13', [('ตรวจสอบ{วันครบกำหนด}', None)],                             28.33, 29.61, 0.22),
 ('L14', [('และวาง{แผนการปลดหนี้}', None), ('ของตัวเองได้ง่ายขึ้น', 31.49)], 30.29, 32.77, 0.30),
 ('L15', [('เพราะก่อนที่เราจะจัดการหนี้ได้...', None)],                33.49, 35.18, 0.25),
 ('L16', [('เราต้องรู้ก่อนว่า', None), ('เรากำลังมีหนี้อยู่เท่าไหร่', 36.77)], 35.71, 38.07, 0.45),
 ('L17', [('และพิเศษ', None), ('ต้อนรับปีใหม่ {2027}', 40.05)],         39.18, 41.99, 0.25),
 ('L18', [('จากราคาปกติ 580 บาท', None)],                              42.43, 44.78, 0.25),
 ('L19', [('{ลด 50%}', None)],                                          45.19, 46.54, 0.25),
 ('L20', [('เหลือเพียง {290 บาท}', None), ('เท่านั้น!', 48.68)],        46.90, 49.46, 0.40),
 ('L21', [('ใครสนใจระบบนี้', None)],                                   50.13, 51.32, 0.18),
 ('L22', [('คอมเมนต์คำว่า “{ปลดหนี้}”', None), ('ไว้ได้เลยครับ', 53.23)], 51.57, 53.94, 0.35),
 ('L23', [('ปีใหม่นี้...', None)],                                      54.84, 55.54, 0.25),
 ('L24', [('มาเริ่มจัดการหนี้ของเรา', None), ('ให้เป็นระบบกันครับ', 57.215)], 55.95, 58.10, 0.0),
]
START = 0.20      # first word starts here (hook frame 0 already shows the presenter)
HOLD = 1.50       # end card hold after the last word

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

def eq_chain(y, sr):
    # gentle broadcast tone: high-pass, de-mud, presence, air (zero-phase FFT shelves/peaks)
    y = sosfilt(butter(2, 75, 'highpass', fs=sr, output='sos'), y)
    N = len(y); Y = np.fft.rfft(y); f = np.fft.rfftfreq(N, 1 / sr)
    def peak(fc, g, q):
        bw = fc / q; return g * np.exp(-0.5 * ((f - fc) / (bw / 2)) ** 2)
    def shelf_hi(fc, g): return g / (1 + (fc / np.maximum(f, 1)) ** 2)
    gdb = peak(320, -1.5, 1.2) + peak(3200, 1.5, 1.0) + shelf_hi(10000, 1.0)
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
    for k, (pid, cues, a, b, gap) in enumerate(PARTS):
        lo = (PARTS[k - 1][3] + a) / 2 if k else 0.0
        hi = (b + PARTS[k + 1][2]) / 2 if k + 1 < len(PARTS) else len(x) / sr0
        ra, rb = refine(db, a, b, lo, hi)
        seg = x[int(ra * sr0):int(rb * sr0)].copy()
        seg = resample_poly(seg, SR, sr0)
        seg = eq_chain(seg, SR)
        nf_in, nf_out = int(0.006 * SR), int(0.020 * SR)
        seg[:nf_in] *= np.linspace(0, 1, nf_in); seg[-nf_out:] *= np.linspace(1, 0, nf_out)
        clips.append([pid, cues, ra, rb, gap, seg])
    # gentle level match (keep the TTS dynamics; only pull outliers toward the median)
    lv = [active_rms_db(c[5], SR) for c in clips]; ref = float(np.median(lv))
    for c, l in zip(clips, lv):
        c[5] *= 10 ** (0.6 * (ref - l) / 20)
    total = START + sum(len(c[5]) / SR + c[4] for c in clips) + HOLD
    out = np.zeros(int(np.ceil(total * SR)) + SR)
    t = START; meta = []; cues_out = []
    for pid, cues, ra, rb, gap, seg in clips:
        i = int(round(t * SR)); out[i:i + len(seg)] += seg
        t1 = t + len(seg) / SR
        meta.append(dict(id=pid, text=' '.join(c[0] for c in cues).replace('{', '').replace('}', ''), src=[round(ra, 3), round(rb, 3)], t0=round(t, 3), t1=round(t1, 3)))
        starts = [t] + [t + (s - ra) for _, s in cues[1:]]
        for j, (txt, _) in enumerate(cues):
            c0 = starts[j]; c1 = starts[j + 1] if j + 1 < len(cues) else t1
            cues_out.append(dict(part=pid, text=txt, t0=round(c0, 3), t1=round(c1, 3)))
        t = t1 + gap
    end_voice = meta[-1]['t1']; total = round(end_voice + HOLD, 3)
    out = out[:int(round(total * SR))]
    pk = np.abs(out).max(); out *= 0.5 / pk          # headroom; the mix sets the final level
    with wave.open('vo/vo.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())
    np.save('vo/vo48.npy', out.astype(np.float32))
    json.dump(dict(total=total, parts=meta, cues=cues_out), open('vo/parts.json', 'w'), ensure_ascii=False, indent=1)
    # mouth data at 60 Hz per line: open (0..99) and wide (0..99)
    FR = 60; hop = SR // FR; lip = {}
    for m in meta:
        i0 = int(m['t0'] * SR); i1 = int(m['t1'] * SR); seg = out[i0:i1]
        n = len(seg) // hop; op = []; wd = []; sm_o = 0.0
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
    js = 'window.VO=' + json.dumps(dict(total=total, parts=meta, cues=cues_out), ensure_ascii=False) + ';\n'
    js += 'window.LIP=' + json.dumps(lip, separators=(',', ':')) + ';\n'
    open('web/vo_data.js', 'w').write(js)
    for m in meta: print(f"{m['id']:4s} {m['t0']:6.2f}-{m['t1']:6.2f}  {m['text']}")
    print('voice end', end_voice, 'total', total)

if __name__ == '__main__':
    main()
