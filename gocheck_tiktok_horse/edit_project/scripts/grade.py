"""'Cinematic beach lifestyle' grade for flat overcast footage (numpy/OpenCV, on 720x1280 source frames).
Neutral highlights so the white horse / sky stay clean; gentle warmth only in skin mid-tones; local-contrast 'clarity'."""
import numpy as np, cv2
from scipy.interpolate import PchipInterpolator

def _curve(points):
    x, y = zip(*points); f = PchipInterpolator(x, y)
    return np.clip(f(np.linspace(0, 1, 256)), 0, 1).astype(np.float32)

PRESETS = {
  # curve, exposure gain, cool-shadow strength, mid warmth, saturation, vibrance, clarity
  "H1": dict(curve=[(0, .010), (.1, .080), (.25, .228), (.5, .512), (.75, .790), (.9, .925), (1, .990)], gain=1.03, cool=1.0, warm=0.010, sat=1.05, vib=0.22, clar=0.22),
  "H2": dict(curve=[(0, .006), (.1, .070), (.25, .215), (.5, .515), (.75, .800), (.9, .932), (1, .992)], gain=1.04, cool=1.2, warm=0.013, sat=1.07, vib=0.28, clar=0.30),
  "H":  dict(curve=[(0, .008), (.1, .076), (.25, .222), (.5, .513), (.75, .794), (.9, .928), (1, .991)], gain=1.035, cool=1.1, warm=0.010, sat=1.06, vib=0.24, clar=0.26),
  "H3": dict(curve=[(0, .022), (.1, .092), (.25, .238), (.5, .512), (.75, .782), (.9, .918), (1, .985)], gain=1.05, cool=0.8, warm=0.008, sat=1.04, vib=0.18, clar=0.16),
}

class Grader:
    def __init__(self, preset="H1"):
        self.p = PRESETS[preset]; self.lut = _curve(self.p["curve"])
    def __call__(self, rgb_u8):
        p = self.p
        x = self.lut[rgb_u8]
        x = np.clip(x * p["gain"], 0, 1)
        L = 0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2]
        if p["clar"]:                                          # local contrast on luminance only (no colour shift)
            Lb = cv2.GaussianBlur(L, (0, 0), 14)
            d = (L - Lb) * p["clar"] * (1 - np.abs(L - 0.5) * 1.2).clip(0.15, 1)   # less in deep shadows / bright highlights
            x = x + d[..., None]
            L = L + d
        L = L[..., None]
        sh = np.clip(1 - L / 0.45, 0, 1) ** 1.6                # cool, slightly teal shadows
        mid = np.clip(1 - np.abs(L - 0.48) / 0.30, 0, 1) ** 1.2  # skin / sand mid-tones get a touch of warmth
        x = x + p["cool"] * sh * np.array([-0.012, 0.003, 0.015], np.float32) + p["warm"] * mid * np.array([1.0, 0.25, -0.85], np.float32)
        mx = x.max(-1, keepdims=True); mn = x.min(-1, keepdims=True); sat = (mx - mn) / (mx + 1e-4)
        k = p["sat"] * (1 + p["vib"] * (1 - np.clip(sat * 1.6, 0, 1)))
        hi = np.clip((L - 0.80) / 0.18, 0, 1)                  # keep near-whites (horse, sky) neutral: no saturation boost
        k = k * (1 - hi) + 1.0 * hi
        x = L + (x - L) * k
        return np.clip(x, 0, 1)
