"""Track the horse's head (template matching) and the mic LEDs (cyan blobs) in the FLIPPED source.
Writes build/track.json: per source frame, positions in source pixels (720x1280, flipped orientation)."""
import sys, json, subprocess, numpy as np, cv2

SRC = sys.argv[1]
W, H, S = 720, 1280, 0.5                      # track at half resolution (360x640)
w, h = int(W * S), int(H * S)
proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", SRC, "-an", "-vf", f"hflip,scale={w}:{h}:flags=area", "-f", "rawvideo",
                         "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
FPS = 24
REF_T = 3.0                                     # template frame
FACE = (250, 300)                               # horse face centre at REF_T (360x640 coords)
TW, TH = 96, 128                                # face template size
EYE_OFF, MUZ_OFF = (-26, -56), (20, 96)         # eye / muzzle offsets from the face centre at REF_T

frames, out = [], []
k = 0
while True:
    b = proc.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    frames.append(np.frombuffer(b, np.uint8).reshape(h, w, 3)); k += 1
print("frames", len(frames))
gray = [cv2.GaussianBlur(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), (3, 3), 0) for f in frames]
k0 = int(REF_T * FPS)
tmpl0 = gray[k0][FACE[1] - TH // 2: FACE[1] + TH // 2, FACE[0] - TW // 2: FACE[0] + TW // 2].astype(np.float32)

def track(direction):
    pos = np.array(FACE, float); tmpl = tmpl0.copy(); res = {}
    rng = range(k0, len(gray)) if direction > 0 else range(k0, -1, -1)
    for i in rng:
        g = gray[i].astype(np.float32); R = 70
        x0, y0 = int(max(0, pos[0] - TW // 2 - R)), int(max(0, pos[1] - TH // 2 - R))
        x1, y1 = int(min(w, pos[0] + TW // 2 + R)), int(min(h, pos[1] + TH // 2 + R))
        win = g[y0:y1, x0:x1]
        if win.shape[0] < TH or win.shape[1] < TW: res[i] = (pos.copy(), 0.0); continue
        m = cv2.matchTemplate(win, tmpl, cv2.TM_CCOEFF_NORMED)
        _, sc, _, loc = cv2.minMaxLoc(m)
        if sc > 0.45:
            pos = np.array([x0 + loc[0] + TW / 2, y0 + loc[1] + TH / 2])
            cur = g[int(pos[1] - TH / 2): int(pos[1] + TH / 2), int(pos[0] - TW / 2): int(pos[0] + TW / 2)]
            if cur.shape == tmpl.shape: tmpl = 0.92 * tmpl + 0.08 * cur          # slow adaptation
        res[i] = (pos.copy(), float(sc))
    return res

fw, bw = track(+1), track(-1)
allp = {**bw, **fw}

def mic_leds(f):
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] > 78) & (hsv[..., 0] < 108) & (hsv[..., 1] > 110) & (hsv[..., 2] > 170)).astype(np.uint8)
    m[: int(h * 0.38)] = 0                       # LEDs are below the face
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    blobs = [(st[j, cv2.CC_STAT_AREA], cen[j]) for j in range(1, n) if 2 <= st[j, cv2.CC_STAT_AREA] <= 400]
    if not blobs: return None
    blobs.sort(key=lambda b: -b[0])
    pts = np.array([c for a, c in blobs[:3]])
    return pts.mean(0)

recs = []
prev_m = None
for i in range(len(frames)):
    p, sc = allp[i]
    mm = mic_leds(frames[i])
    if mm is None: mm = prev_m
    prev_m = mm
    recs.append({"f": i, "face": [round(p[0] / S, 1), round(p[1] / S, 1)], "score": round(sc, 3),
                 "eye": [round((p[0] + EYE_OFF[0]) / S, 1), round((p[1] + EYE_OFF[1]) / S, 1)],
                 "muzzle": [round((p[0] + MUZ_OFF[0]) / S, 1), round((p[1] + MUZ_OFF[1]) / S, 1)],
                 "mic": None if mm is None else [round(mm[0] / S, 1), round(mm[1] / S, 1)]})

# smooth trajectories (centred moving average, 5 frames) to avoid jitter in the callout
for key in ("face", "eye", "muzzle", "mic"):
    arr = np.array([r[key] if r[key] is not None else [np.nan, np.nan] for r in recs], float)
    for c in range(2):
        col = arr[:, c]; ok = ~np.isnan(col)
        if ok.sum() < 2: continue
        col = np.interp(np.arange(len(col)), np.nonzero(ok)[0], col[ok])
        arr[:, c] = np.convolve(np.pad(col, 2, mode="edge"), np.ones(5) / 5, mode="valid")
    for r, v in zip(recs, arr): r[key + "_s"] = [round(float(v[0]), 1), round(float(v[1]), 1)]
json.dump(recs, open("build/track.json", "w"))
sc = np.array([r["score"] for r in recs])
print("face score min/median:", sc.min().round(3), np.median(sc).round(3), " frames <0.5:", int((sc < 0.5).sum()))
print("mic found in", sum(r["mic"] is not None for r in recs), "frames")
# visual check sheet
ts = [3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.5, 10.5, 12.5, 17.2, 25.0, 28.0]
tiles = []
for t in ts:
    i = int(t * FPS); f = frames[i].copy(); r = recs[i]
    for key, col in (("eye_s", (0, 255, 255)), ("muzzle_s", (0, 0, 255)), ("mic_s", (255, 255, 0))):
        if r.get(key): cv2.circle(f, (int(r[key][0] * S), int(r[key][1] * S)), 9, col, 2)
    cv2.putText(f, f"{t}s {r['score']:.2f}", (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    tiles.append(cv2.resize(f, (180, 320)))
cv2.imwrite("work/track_check.jpg", cv2.hconcat(tiles), [cv2.IMWRITE_JPEG_QUALITY, 88])
