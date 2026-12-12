import sys, json, time
from faster_whisper import WhisperModel
model_name = sys.argv[1]; audio = sys.argv[2]; out = sys.argv[3]
t0 = time.time()
model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=4)
import soundfile as sf, numpy as np
x, sr = sf.read(audio, dtype="float32"); assert sr == 16000
segments, info = model.transcribe(x, language="th", beam_size=5, word_timestamps=True,
                                  vad_filter=False, condition_on_previous_text=False,
                                  initial_prompt="รีวิวไมค์ Gocheck ทดสอบเสียงลมทะเล เปิดโหมดตัดเสียงรบกวน")
res = []
for s in segments:
    res.append({"start": s.start, "end": s.end, "text": s.text,
                "words": [{"start": w.start, "end": w.end, "word": w.word, "p": w.probability} for w in (s.words or [])]})
    print(f"[{s.start:6.2f}-{s.end:6.2f}] {s.text}", flush=True)
json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
print("done in", time.time()-t0)
