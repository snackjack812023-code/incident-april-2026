"""Subtitle phrases (actual speech, word timings from forced alignment) -> output timeline, SRT, overlay data."""
import json, sys
sys.path.insert(0, "scripts")
from timeline import SEGS, seg, src_to_out, DURATION, TOTAL_FRAMES, OUT_FPS, NC_SWITCH_SRC

# word = (text, src_start, highlight, space_after)
P = [
 ("hook1", [("ไมค์",1.22,0,1),("Gocheck",1.52,1,0)], 1.92),
 ("hook1", [("จะเอา",1.94,0,0),("เสียงลม",2.30,1,1),("และ",2.70,0,0),("เสียงคลื่น",2.92,1,0)], 3.30),
 ("hook1", [("ของ",3.30,0,0),("ทะเล",3.42,0,0),("อยู่",3.62,0,0),("ไหม?",3.84,0,0)], 4.19),
 ("hook2", [("เดี๋ยว",4.64,0,0),("วันนี้",4.75,0,0),("ผมจะมา",4.91,0,0),("ทดสอบ",5.29,1,0)], 5.61),
 ("hook2", [("ให้ดู",5.61,0,0),("กัน",5.87,0,0),("นะครับ",5.99,0,0)], 6.32),
 ("test",  [("นี่คือ",8.68,0,0),("เสียง",8.96,0,0),("ปกติ",9.18,1,0)], 9.75),
 ("test",  [("ที่",9.85,0,0),("ยังไม่ได้",9.94,0,0),("เปิด",10.30,1,0)], 10.50),
 ("test",  [("เสียงรบกวน",10.55,0,0),("นะครับ",11.04,0,0)], 11.36),
 ("test",  [("และ",16.37,0,0),("นี่คือ",16.48,0,0),("เสียง",16.90,0,0)], 17.34),
 ("test",  [("หลังจาก",17.36,1,0),("ที่",17.85,0,0),("ได้",17.97,0,0),("เปิด",18.16,1,0)], 18.33),
 ("test",  [("เสียงรบกวน",18.40,0,0),("แล้ว",18.86,0,0),("นะครับ",18.98,0,0)], 19.30),
 ("test",  [("เป็น",21.70,0,0),("ยังไง",21.80,1,0),("กัน",21.96,0,0),("บ้าง",22.06,0,0),("ครับ",22.28,0,0)], 22.58),
 ("cmpOff1",[("นี่คือ",8.68,0,0),("เสียง",8.96,0,0),("ปกติ",9.18,1,0)], 9.75),
 ("cmpOn1", [("และ",16.37,0,0),("นี่คือ",16.48,0,0),("เสียง",16.90,0,0),("หลังจาก",17.36,1,0)], 17.80),
 ("close1",[("สำหรับ",23.22,0,0),("คนที่",23.43,0,0),("สนใจ",23.71,0,0),("ไมค์",24.09,1,0),("นะครับ",24.47,0,0)], 24.83),
 ("close1",[("ที่จะไป",24.83,0,0),("ถ่ายคลิป",25.21,1,0)], 25.75),
 ("close1",[("ถ่าย",25.75,0,1),("Content",25.93,1,1),("นะครับ",26.35,0,0)], 26.60),
 ("close2",[("ผม",27.11,0,0),("แนะนำ",27.20,1,0),("ตัวนี้",27.49,1,0),("เลยครับ",27.77,0,0)], 28.13),
 ("close3",[("เดี๋ยวผม",28.66,0,0),("จะแปะ",28.80,0,0),("ลิงก์",29.20,0,0),("ตะกร้า",29.86,1,0)], 30.22),
 ("close3",[("ด้านล่าง",30.22,1,0),("นะครับ",30.48,0,0)], 30.80),
]

phrases = []
for sname, words, src_end in P:
    s = seg(sname)
    ws = [dict(t=w[0], s=round(src_to_out(w[1], sname), 3), hl=w[2], sp=w[3]) for w in words]
    for i, w in enumerate(ws):
        w["e"] = ws[i + 1]["s"] if i + 1 < len(ws) else round(src_to_out(src_end, sname), 3)
    phrases.append(dict(seg=sname, words=ws, speech_end=round(src_to_out(src_end, sname), 3), seg_end=s["out_t1"]))

for i, p in enumerate(phrases):
    start = p["words"][0]["s"] - 0.06
    nxt = phrases[i + 1]["words"][0]["s"] - 0.06 if i + 1 < len(phrases) else None
    end = p["speech_end"] + 0.35
    if nxt is not None and nxt - p["speech_end"] < 0.75: end = nxt - 0.001
    end = min(end, p["seg_end"] - 0.02) if nxt is None or p["seg"] != phrases[i + 1]["seg"] else end
    p["t0"], p["t1"] = round(max(0.0, start), 3), round(min(end, DURATION), 3)
    p["text"] = "".join(w["t"] + (" " if w["sp"] else "") for w in p["words"]).strip()

def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
with open("build/subtitles_th.srt", "w", encoding="utf-8") as f:
    for i, p in enumerate(phrases, 1):
        f.write(f"{i}\n{ts(p['t0'])} --> {ts(p['t1'])}\n{p['text']}\n\n")

T = lambda n: seg(n)
nc = src_to_out(NC_SWITCH_SRC, "test")
ev = dict(
    duration=DURATION, frames=TOTAL_FRAMES, fps=OUT_FPS,
    hookEnd=T("hook2")["out_t1"], hook2=T("hook2")["out_t0"],
    beforeStart=T("test")["out_t0"], ncSwitch=nc,
    slip1=src_to_out(10.55, "test"), slip2=src_to_out(18.40, "test"),
    listen1=[src_to_out(11.45, "test"), nc - 0.15], listen2=[src_to_out(19.40, "test"), src_to_out(21.62, "test")],
    question=[src_to_out(21.62, "test"), T("test")["out_t1"]],
    cmpStart=T("cmpOff1")["out_t0"], cmpEnd=T("cmpOn2")["out_t1"],
    cmpClips=[[T(n)["out_t0"], T(n)["out_t1"], "off" if "Off" in n else "on", "voice" if n.endswith("1") else "ambient"] for n in ("cmpOff1", "cmpOn1", "cmpOff2", "cmpOn2")],
    close1=T("close1")["out_t0"], close2=T("close2")["out_t0"], close3=T("close3")["out_t0"],
    creatorCard=T("close1")["out_t0"] + 0.22, pinCard=T("close2")["out_t0"] + 0.12,
    ctaPill=src_to_out(29.18, "close3"), ctaSub=src_to_out(29.62, "close3"),
    cartIn=src_to_out(30.30, "close3"), speechEnd=src_to_out(30.80, "close3"),
)
meter = json.load(open("build/meter.json"))
with open("build/overlay_data.js", "w", encoding="utf-8") as f:
    f.write("window.DATA = " + json.dumps(dict(phrases=phrases, ev=ev, meter=meter), ensure_ascii=False) + ";\n")
json.dump(ev, open("build/events.json", "w"), indent=1)
for p in phrases: print(f"{p['t0']:6.2f}-{p['t1']:6.2f} [{p['seg']}] {p['text']}")
print(json.dumps(ev, indent=None))
