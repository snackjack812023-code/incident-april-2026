import json, sys, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
from faster_whisper.audio import pad_or_trim
x, sr = sf.read("work/audio16k.wav", dtype="float32")
model = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=4)
tok = Tokenizer(model.hf_tokenizer, True, task="transcribe", language="th")
clips = json.load(open(sys.argv[1]))
out = []
for c in clips:
    a, b = c["clip"]
    seg = x[int(a*sr):int(b*sr)]
    feats = model.feature_extractor(seg)
    nframes = feats.shape[-1]
    enc = model.encode(pad_or_trim(feats))
    res = {"clip": c["clip"], "variants": []}
    for text in c["texts"]:
        toks = tok.encode(text)
        al = model.find_alignment(tok, [toks], enc, nframes)[0]
        pieces = [{"t": w["word"], "s": round(a + float(w["start"]), 3), "e": round(a + float(w["end"]), 3), "p": round(float(w["probability"]), 3)} for w in al]
        meanp = float(np.mean([p["p"] for p in pieces]))
        res["variants"].append({"text": text, "meanp": meanp, "pieces": pieces})
        print(f"[{a:.2f}-{b:.2f}] p={meanp:.3f} {text}")
        print("    " + " ".join(f"{p['t']}@{p['s']:.2f}" for p in pieces))
    out.append(res)
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
