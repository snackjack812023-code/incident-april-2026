"""Background-only frames (graded + camera + magnifier, no overlay) at chosen output times, for overlay previews."""
import sys, subprocess, os, math
sys.path.insert(0, "scripts")
from timeline import OUT_FPS
times = [float(x) for x in sys.argv[1].split(",")]
idx = [int(round(t * OUT_FPS)) for t in times]
subprocess.run([sys.executable, "scripts/compose.py", "work/bg/tmp", ",".join(map(str, idx)) + ",", "0", "bg"], check=True)
for t, i in zip(times, idx):
    os.replace(f"work/bg/tmp_{i:05d}.jpg", f"work/bg/bg_{math.floor(i / OUT_FPS * 100 + 0.5) / 100:.2f}.jpg")
print("ok", [f"{i / OUT_FPS:.2f}" for i in idx])
