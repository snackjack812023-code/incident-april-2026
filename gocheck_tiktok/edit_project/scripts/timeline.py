"""Edit decision list + derived output timeline (single source of truth)."""
import json
SRC_FPS, OUT_FPS, SR = 25, 30, 48000

# (name, src_in, src_out, kind, protected)  -- protected = original test audio, never trimmed, no music/SFX
SEGMENTS = [
    ("hook1",  1.10,  4.24, "hook",  False),
    ("hook2",  4.46,  6.44, "hook",  False),
    ("test",   8.45, 22.66, "test",  True),   # BEFORE (NC off) -> switch @15.55 -> AFTER (NC on) -> "เป็นยังไงกันบ้างครับ"
    ("cmpOff1", 8.52,  9.81, "cmp_off", True),  # "นี่คือเสียงปกติ"
    ("cmpOn1", 16.28, 17.81, "cmp_on",  True),  # "และนี่คือเสียงหลังจาก"
    ("cmpOff2",12.50, 13.70, "cmp_off", True),  # ambient, mic pointed at the sea, NC off
    ("cmpOn2", 19.40, 20.60, "cmp_on",  True),  # ambient, mic pointed at the sea, NC on
    ("close1",23.08, 26.68, "close", False),
    ("close2",26.98, 28.20, "close", False),
    ("close3",28.52, 32.90, "close", False),
]
NC_SWITCH_SRC = 15.55

def build():
    segs, f = [], 0
    for name, a, b, kind, prot in SEGMENTS:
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
        print(f"{s['name']:8s} src {s['src_in']:6.2f}-{s['src_out']:6.3f}  out {s['out_t0']:6.3f}-{s['out_t1']:6.3f}  frames {s['out_f0']}-{s['out_f1']} {'PROTECTED' if s['protected'] else ''}")
    print("total frames", TOTAL_FRAMES, "duration", DURATION)
    print("NC switch at out", src_to_out(NC_SWITCH_SRC, "test"))
    json.dump(dict(segments=SEGS, total_frames=TOTAL_FRAMES, duration=DURATION, nc_switch_out=src_to_out(NC_SWITCH_SRC, "test")),
              open("build/timeline.json", "w"), indent=1)
