"""Edit decision list + derived output timeline (single source of truth) -- clip 2 (horse beach test)."""
import json
SRC_FPS, OUT_FPS, SR = 24, 24, 48000          # keep the camera's native 24 fps (no 24->30 pulldown judder)

# (name, src_in, src_out, kind, protected)  -- protected = original test audio, never trimmed, no music/SFX
SEGMENTS = [
    ("hook1",   2.90,  4.80, "hook",  False),   # เดี๋ยวมาดูกันนะครับว่าไมค์ Gocheck
    ("hook2",   5.62,  8.30, "hook",  False),   # รุ่นนี้จะสามารถสู้กับเสียงลม
    ("hook3",   9.32, 11.04, "hook",  False),   # และเสียงคลื่นทะเลได้ไหมนะครับ
    ("test",   12.42, 24.02, "test",  True),    # โหมดปกติ -> switch @17.25 -> โหมดตัดเสียงรบกวน -> เป็นยังไงกันบ้างครับ
    ("cmpOff1",12.46, 14.00, "cmp_off", True),  # "อันนี้คือโหมดปกตินะครับ"
    ("cmpOn1", 18.10, 19.98, "cmp_on",  True),  # "อันนี้คือโหมดตัดเสียงรบกวน"
    ("cmpOff2",14.60, 15.90, "cmp_off", True),  # ambient wind + waves, normal mode
    ("cmpOn2", 20.05, 21.35, "cmp_on",  True),  # ambient, noise-cancellation mode
    ("close",  24.40, 29.90, "close", False),   # ถ้าชอบนะครับ สนใจ เดี๋ยวผมจะปักตะกร้าไว้ด้านล่างนะครับ + CTA hold
]
NC_SWITCH_SRC = 17.25      # mic LED flips to the noise-cancel icon at ~17.2 s, ambient drops at 17.33 s
LED_SWITCH_SRC = 17.20

def build():
    segs, f = [], 0
    for name, a, b, kind, prot in SEGMENTS:
        a = round(a * SRC_FPS) / SRC_FPS                   # snap to the source frame grid (exact A/V mapping)
        n = round((b - a) * OUT_FPS)
        segs.append(dict(name=name, src_in=a, src_out=a + n / OUT_FPS, kind=kind, protected=prot,
                         out_f0=f, out_f1=f + n, out_t0=f / OUT_FPS, out_t1=(f + n) / OUT_FPS))
        f += n
    return segs, f

SEGS, TOTAL_FRAMES = build()
DURATION = TOTAL_FRAMES / OUT_FPS

def seg(name):
    return next(s for s in SEGS if s["name"] == name)

def src_to_out(src_t, name):
    s = seg(name); return s["out_t0"] + (src_t - s["src_in"])

def out_to_src(t):
    for s in SEGS:
        if s["out_t0"] - 1e-9 <= t < s["out_t1"] - 1e-9:
            return s, s["src_in"] + (t - s["out_t0"])
    s = SEGS[-1]; return s, s["src_in"] + (t - s["out_t0"])

if __name__ == "__main__":
    for s in SEGS:
        print(f"{s['name']:8s} src {s['src_in']:6.3f}-{s['src_out']:6.3f}  out {s['out_t0']:6.3f}-{s['out_t1']:6.3f}  frames {s['out_f0']}-{s['out_f1']} {'PROTECTED' if s['protected'] else ''}")
    print("total frames", TOTAL_FRAMES, "duration", DURATION)
    print("NC switch at out", src_to_out(NC_SWITCH_SRC, "test"))
    json.dump(dict(segments=SEGS, total_frames=TOTAL_FRAMES, duration=DURATION, nc_switch_out=src_to_out(NC_SWITCH_SRC, "test")),
              open("build/timeline.json", "w"), indent=1)
