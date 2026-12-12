"""Natural 'bright cinematic seaside' grade (numpy). Applied on 720x1280 source frames before upscaling."""
import numpy as np
from scipy.interpolate import PchipInterpolator

def _curve(points):
    x, y = zip(*points); f = PchipInterpolator(x, y)
    return np.clip(f(np.linspace(0, 1, 256)), 0, 1).astype(np.float32)

PRESETS = {
  # (tone curve, split-tone strength, saturation, vibrance, exposure gain)
  "A": dict(curve=[(0, .012), (.1, .088), (.25, .238), (.5, .505), (.75, .772), (.9, .912), (1, .985)], split=1.0, sat=1.05, vib=0.14, gain=1.00),
  "B": dict(curve=[(0, .010), (.1, .085), (.25, .240), (.5, .515), (.75, .785), (.9, .920), (1, .988)], split=1.2, sat=1.07, vib=0.18, gain=1.015),
  "C": dict(curve=[(0, .018), (.1, .095), (.25, .235), (.5, .500), (.75, .768), (.9, .905), (1, .975)], split=1.6, sat=1.03, vib=0.20, gain=1.00),
}

class Grader:
    def __init__(self, preset="A"):
        p = PRESETS[preset]; self.p = p
        self.lut = _curve(p["curve"])
    def __call__(self, rgb_u8):
        p = self.p
        x = self.lut[rgb_u8]                                   # tone curve (per channel), float32 0..1
        x = np.clip(x * p["gain"], 0, 1)
        L = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
        # split toning: cool/teal shadows, warm highlights (subtle)
        sh = np.clip(1 - L / 0.5, 0, 1) ** 1.5; hi = np.clip((L - 0.55) / 0.45, 0, 1) ** 1.5
        s = p["split"]
        x = x + s * (sh * np.array([-0.012, 0.002, 0.016], np.float32) + hi * np.array([0.014, 0.004, -0.012], np.float32))
        # saturation + vibrance (boost muted colours more; gentle on already-saturated skin/red shirt)
        mx = x.max(-1, keepdims=True); mn = x.min(-1, keepdims=True); sat = (mx - mn) / (mx + 1e-4)
        k = p["sat"] * (1 + p["vib"] * (1 - np.clip(sat * 1.6, 0, 1)))
        x = L + (x - L) * k
        return np.clip(x, 0, 1)
