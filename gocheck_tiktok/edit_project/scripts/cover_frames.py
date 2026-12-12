import sys, subprocess, numpy as np, cv2
sys.path.insert(0, "scripts")
from grade import Grader
SRC = "/root/.claude/uploads/c392ecdc-0f6d-5e2a-84d5-553067c91d94/c22e0512-lv_0_20261212160935.mp4"
g = Grader("B"); outs = []
for t in [float(x) for x in sys.argv[1].split(",")]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1", "-vf", "scale=in_color_matrix=bt709:in_range=tv:out_range=full,hflip,format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    f = (g(np.frombuffer(raw, np.uint8).reshape(1280, 720, 3)) * 255 + .5).astype(np.uint8)
    up = cv2.resize(f, (1080, 1920), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    up = np.clip(up + 0.42 * (up - cv2.GaussianBlur(up, (0, 0), 1.15)), 0, 255).astype(np.uint8)
    cv2.imwrite(f"work/cover_bg_{t:.2f}_flip.jpg", cv2.cvtColor(up, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 96])
    outs.append(cv2.resize(up, (360, 640), interpolation=cv2.INTER_AREA))
cv2.imwrite("work/cover_cands.jpg", cv2.cvtColor(np.concatenate(outs, 1), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
