import subprocess, sherpa_onnx, numpy as np, soundfile as sf
cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model="mms_model.onnx", tokens="mms_tokens.txt", noise_scale=0.45, noise_scale_w=0.5, length_scale=1.0),
    num_threads=4))
tts = sherpa_onnx.OfflineTts(cfg)
def say(parts, out):
    """parts: list of (text, length_scale, pause_after_s)"""
    sr = 16000; buf = []
    for txt, ls, pause in parts:
        txt = txt.replace("ำ", "ํา")  # sara am -> nikhahit + sara aa
        a = tts.generate(txt, sid=0, speed=1.0 / ls)
        x = np.array(a.samples, np.float32)
        buf += [x, np.zeros(int(pause * sr), np.float32)]
    x = np.concatenate(buf); x /= np.abs(x).max()
    sf.write("raw_" + out, x, sr)
    # deep documentary voice: -3 semitones (same tempo), warmth, compression, small room
    k = 2 ** (-3 / 12)
    af = (f"asetrate={int(sr*k)},aresample=48000,atempo={1/k:.5f},highpass=f=70,"
          "equalizer=f=140:t=q:w=1:g=4,equalizer=f=3200:t=q:w=1.2:g=2,"
          "acompressor=threshold=-20dB:ratio=4:attack=5:release=120:makeup=4,"
          "aecho=0.8:0.5:35|70:0.18|0.10,loudnorm=I=-16:TP=-2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "raw_" + out, "-af", af, "-ac", "1", out], check=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out], capture_output=True, text=True).stdout)
    print(out, round(d, 2))
say([("ครั้งแรก", 1.35, 0.45), ("ของโลกใบนี้", 1.25, 0)], "v1.wav")
say([("ภารกิจดำดิ่ง", 1.25, 0.35), ("สู่ใต้ทะเลลึก", 1.3, 0)], "v2.wav")
say([("การดำน้ำ", 1.2, 0.5), ("ในน้ำตื้น", 1.1, 0)], "v3.wav")
say([("ขอดูอีกครั้ง", 1.1, 0)], "v4.wav")
say([("เนชั่นแนล จีโอกราฟิก", 1.1, 0.25), ("ยังต้องขอสัมภาษณ์", 1.1, 0)], "v5.wav")
