import sys, json, time, soundfile as sf, numpy as np
from faster_whisper import WhisperModel
model_name, audio, out = sys.argv[1], sys.argv[2], sys.argv[3]
clips = json.loads(sys.argv[4])
x, sr = sf.read(audio, dtype="float32")
t0 = time.time()
model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=2)
res = []
for a, b in clips:
    seg = x[int(a*sr):int(b*sr)]
    segs, info = model.transcribe(seg, language="th", beam_size=5, temperature=0.0,
                                  condition_on_previous_text=False, without_timestamps=True)
    txt = " ".join(s.text.strip() for s in segs)
    res.append({"clip": [a, b], "text": txt})
    print(f"[{a:5.2f}-{b:5.2f}] {txt}", flush=True)
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print("done in", round(time.time()-t0, 1))
