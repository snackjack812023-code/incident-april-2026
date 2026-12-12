"""Clip 2: subtitle phrases (actual speech, forced-alignment word timings) -> output timeline, SRT, events, overlay data.
Spoken "ปักกล้า" is subtitled as the intended "ปักตะกร้า" (+ a small "พูดผิดครับ 😂" note), as requested."""
import json, sys, os
sys.path.insert(0, "scripts")
from timeline import SEGS, seg, src_to_out, out_to_src, DURATION, TOTAL_FRAMES, OUT_FPS, SRC_FPS, NC_SWITCH_SRC, LED_SWITCH_SRC

# word = (text, src_start, highlight, space_after); phrase = (segment, words, src_speech_end, options)
NORMAL = [("อันนี้", 12.54, 0, 0), ("คือ", 12.76, 0, 0), ("โหมด", 12.92, 1, 0), ("ปกติ", 13.12, 1, 0), ("นะครับ", 13.56, 0, 0)]
NCLINE = [("อันนี้", 18.16, 0, 0), ("คือ", 18.36, 0, 0), ("โหมด", 18.56, 1, 0), ("ตัดเสียง", 18.88, 1, 0), ("รบกวน", 19.32, 1, 0)]
P = [
 ("hook1", [("เดี๋ยว", 3.04, 0, 0), ("มาดูกัน", 3.12, 0, 0), ("นะครับ", 3.54, 0, 0)], 3.80, {}),
 ("hook1", [("ว่า", 3.82, 0, 0), ("ไมค์", 3.96, 0, 1), ("Gocheck", 4.18, 1, 0)], 4.62, {}),
 ("hook2", [("รุ่นนี้", 5.72, 0, 0), ("จะ", 6.22, 0, 0), ("สามารถ", 6.48, 0, 0)], 6.88, {}),
 ("hook2", [("สู้", 6.90, 1, 0), ("กับ", 7.16, 0, 0), ("เสียงลม", 7.34, 1, 0)], 8.00, {}),
 ("hook3", [("และ", 9.44, 0, 0), ("เสียงคลื่น", 9.52, 1, 0), ("ทะเล", 9.92, 1, 0)], 10.12, {}),
 ("hook3", [("ได้", 10.12, 0, 0), ("ไหม", 10.38, 0, 0), ("นะครับ", 10.54, 0, 0)], 10.92, {}),
 ("test", NORMAL, 13.92, {}),
 ("test", NCLINE, 19.90, {}),
 ("test", [("เป็นยังไง", 23.20, 1, 0), ("กัน", 23.42, 0, 0), ("บ้าง", 23.50, 0, 0), ("ครับ", 23.70, 0, 0)], 23.94, {}),
 ("cmpOff1", NORMAL, 13.92, {}),
 ("cmpOn1", NCLINE, 19.90, {}),
 ("close", [("ถ้าชอบ", 24.58, 0, 0), ("นะครับ", 24.92, 0, 1), ("สนใจ", 25.24, 1, 0)], 25.60, {}),
 ("close", [("เดี๋ยว", 25.68, 0, 0), ("ผม", 25.92, 0, 0), ("จะ", 25.98, 0, 0), ("ปัก", 26.14, 1, 0), ("ตะกร้า", 26.58, 1, 0)], 27.10, {"slip": 4}),
 ("close", [("ไว้", 27.14, 0, 0), ("ด้านล่าง", 27.38, 1, 0), ("นะครับ", 27.70, 0, 0)], 27.98, {"stack": True}),
]

phrases = []
for sname, words, src_end, opt in P:
    s = seg(sname)
    ws = [dict(t=w[0], s=round(src_to_out(w[1], sname), 3), hl=w[2], sp=w[3]) for w in words]
    for i, w in enumerate(ws):
        w["e"] = ws[i + 1]["s"] if i + 1 < len(ws) else round(src_to_out(src_end, sname), 3)
    phrases.append(dict(seg=sname, words=ws, speech_end=round(src_to_out(src_end, sname), 3), seg_end=s["out_t1"], **opt))

for i, p in enumerate(phrases):
    start = p["words"][0]["s"] - 0.06
    nxt = phrases[i + 1]["words"][0]["s"] - 0.06 if i + 1 < len(phrases) else None
    end = p["speech_end"] + 0.35
    if nxt is not None and nxt - p["speech_end"] < 0.75: end = nxt - 0.001
    if nxt is None or p["seg"] != phrases[i + 1]["seg"]: end = min(end, p["seg_end"] - 0.02)
    p["t0"], p["t1"] = round(max(0.0, start), 3), round(min(end, DURATION), 3)
    p["text"] = "".join(w["t"] + (" " if w["sp"] else "") for w in p["words"]).strip()

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
with open("build/subtitles_th.srt", "w", encoding="utf-8") as f:
    for i, p in enumerate(phrases, 1):
        f.write(f"{i}\n{ts(p['t0'])} --> {ts(p['t1'])}\n{p['text']}\n\n")

T = seg
C = lambda src: src_to_out(src, "close")
nc, led = src_to_out(NC_SWITCH_SRC, "test"), src_to_out(LED_SWITCH_SRC, "test")
ev = dict(
    duration=DURATION, frames=TOTAL_FRAMES, fps=OUT_FPS,
    hook2=T("hook2")["out_t0"], hook3=T("hook3")["out_t0"], hookEnd=T("hook3")["out_t1"],
    ribbonIn=0.92, horseIn=T("hook2")["out_t0"] + 0.16, horseOut=T("hook3")["out_t0"] - 0.10,
    beforeStart=T("test")["out_t0"], ncSwitch=nc, ledSwitch=led,
    normalLine=[src_to_out(12.54, "test"), src_to_out(13.92, "test")],
    listen1=[src_to_out(14.10, "test"), src_to_out(16.50, "test")],
    listen2=[src_to_out(20.05, "test"), src_to_out(23.05, "test")],
    question=[src_to_out(23.14, "test"), T("test")["out_t1"]],
    mag=dict(t0=src_to_out(16.60, "test"), t1=src_to_out(18.10, "test"), cx=772.0, cy=1112.0, r=150.0, zoom=3.3, dy=14.0),
    cmpStart=T("cmpOff1")["out_t0"], cmpEnd=T("cmpOn2")["out_t1"],
    cmpClips=[[T(n)["out_t0"], T(n)["out_t1"], "off" if "Off" in n else "on", "voice" if n.endswith("1") else "ambient"]
              for n in ("cmpOff1", "cmpOn1", "cmpOff2", "cmpOn2")],
    close=T("close")["out_t0"], productCard=T("close")["out_t0"] + 0.10,
    slip=C(26.58), basketWord=C(26.58), ctaPill=C(27.14), arrowIn=C(27.38), ctaSub=C(27.62), speechEnd=C(27.98),
)
json.dump(ev, open("build/events.json", "w"), indent=1)

# SFX only in the opening and closing (never inside the protected test / comparison ranges)
sfx = [dict(type="impact", t=0.0, gain_db=-11), dict(type="pop", t=ev["ribbonIn"], gain_db=-18),
       dict(type="pop", t=ev["horseIn"], gain_db=-16),
       dict(type="pop", t=ev["productCard"], gain_db=-19), dict(type="pop", t=ev["slip"] + 0.02, gain_db=-17),
       dict(type="ding", t=ev["ctaPill"], gain_db=-21), dict(type="pop", t=ev["arrowIn"] + 0.05, gain_db=-20)]
json.dump(sfx, open("build/sfx_events.json", "w"), indent=1)

# tracked horse + mic points mapped through the exact compositor camera -> output pixels, per output frame
from camera import to_out
track = json.load(open("build/track.json"))
NSRC = len(track)
trk = []
for i in range(TOTAL_FRAMES):
    t = i / OUT_FPS; s, st = out_to_src(t)
    k = min(NSRC - 1, int(st * SRC_FPS + 1e-6)); r = track[k]
    row = []
    for key in ("eye_s", "muzzle_s", "face_s", "mic_s"):
        x, y = to_out(r[key], t, ev) if r.get(key) else (-999, -999)
        row += [round(x, 1), round(y, 1)]
    trk.append(row)

meter = json.load(open("build/meter.json")) if os.path.exists("build/meter.json") else {"bands": [[0] * 16] * TOTAL_FRAMES, "level": [0] * TOTAL_FRAMES}
with open("build/overlay_data.js", "w", encoding="utf-8") as f:
    f.write("window.DATA = " + json.dumps(dict(phrases=phrases, ev=ev, meter=meter, trk=trk), ensure_ascii=False) + ";\n")
for p in phrases: print(f"{p['t0']:6.2f}-{p['t1']:6.2f} [{p['seg']}] {p['text']}")
print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in ev.items() if k != "cmpClips"}, ensure_ascii=False))

# ---------------------------------------------------------------- mic magnifier: one path shared by compositor + overlay
import numpy as np, math
from scipy.ndimage import gaussian_filter1d
from camera import affine
mic = np.array([r["mic_s"] if r.get("mic_s") else [np.nan, np.nan] for r in track], float)
for c in range(2):
    ok = ~np.isnan(mic[:, c]); mic[:, c] = np.interp(np.arange(NSRC), np.flatnonzero(ok), mic[ok, c])
mic = gaussian_filter1d(mic, 3.0, axis=0)                    # steady crop centre (LED-state change must not jolt it)
G = ev["mag"]
prog_ = lambda t, a, b: min(1.0, max(0.0, (t - a) / (b - a)))
eob_ = lambda p, s=1.70158: 1 + (s + 1) * (p - 1) ** 3 + s * (p - 1) ** 2
eoc_ = lambda p: 1 - (1 - p) ** 3
eic_ = lambda p: p ** 3
mag = {}
for i in range(TOTAL_FRAMES):
    t = i / OUT_FPS
    if not (G["t0"] <= t < G["t1"]): continue
    s_, st = out_to_src(t); k = min(NSRC - 1, int(st * SRC_FPS + 1e-6))
    pin, pout = prog_(t, G["t0"], G["t0"] + 0.26), prog_(t, G["t1"] - 0.22, G["t1"])
    sc = (eob_(pin, 1.6) if pin > 0 else 0.0) * (1 - eic_(pout))
    mx, my = float(mic[k, 0]), float(mic[k, 1] + G["dy"])
    M, _ = affine(t, ev); px, py = float(M[0, 0] * mx + M[0, 2]), float(M[1, 1] * my + M[1, 2])   # mic on screen
    fly = eoc_(prog_(t, G["t0"], G["t0"] + 0.30)) * (1 - 0.0 * pout)
    cx, cy = px + (G["cx"] - px) * fly, py + (G["cy"] - py) * fly
    mag[i] = dict(k=k, mx=round(mx, 2), my=round(my, 2), cx=round(cx, 2), cy=round(cy, 2), r=round(G["r"] * sc, 2),
                  z=round(float(M[0, 0]) + (G["zoom"] - float(M[0, 0])) * sc, 4), px=round(px, 1), py=round(py, 1))
json.dump(mag, open("build/mag.json", "w"))
with open("build/overlay_data.js", "a", encoding="utf-8") as f:
    f.write("window.DATA.mag = " + json.dumps(mag) + ";\n")
