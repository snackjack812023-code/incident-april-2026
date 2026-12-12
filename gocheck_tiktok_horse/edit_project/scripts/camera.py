"""Virtual camera (dynamic zoom / punch-ins / shake) shared by the compositor and the overlay data builder,
so tracked points (horse, mic) can be mapped to exactly where they land on screen."""
import math, numpy as np
from timeline import seg

W, H, SW, SH = 1080, 1920, 720, 1280
BASE = W / SW   # 1.5

clamp = lambda x, a=0.0, b=1.0: min(b, max(a, x))
prog = lambda t, a, b: clamp((t - a) / (b - a))
eoc = lambda p: 1 - (1 - p) ** 3
eic = lambda p: p ** 3
eios = lambda p: -(math.cos(math.pi * p) - 1) / 2
lerp = lambda a, b, p: a + (b - a) * p

def bump(t, t0, up=0.12, hold=0.5, down=0.35):
    if t < t0: return 0.0
    if t < t0 + up: return eoc((t - t0) / up)
    if t < t0 + up + hold: return 1.0
    return 1 - eios(prog(t, t0 + up + hold, t0 + up + hold + down))

T_H2, T_H3, T_TEST = seg("hook2")["out_t0"], seg("hook3")["out_t0"], seg("test")["out_t0"]
T_CMP, T_CL, T_END = seg("cmpOff1")["out_t0"], seg("close")["out_t0"], seg("close")["out_t1"]
CENTER = (520.0, 900.0)          # between the presenter's face and the horse: both stay in frame

def cam(t, EV):
    """zoom, anchor (x, y) in output px, shake amplitude (px)"""
    ax, ay = CENTER; shake = 0.0
    NC, Q0 = EV["ncSwitch"], EV["question"][0]
    if t < T_H2:                                       # hook 1: slam reveal + slow push
        z = lerp(1.20, 1.04, eoc(prog(t, -0.04, 0.42))) + 0.03 * eios(prog(t, 0.42, T_H2))
        shake = 9 * (1 - prog(t, 0.0, 0.30))
    elif t < T_H3:                                     # hook 2: punch, then glide toward the horse while the sticker is up
        hp = eios(prog(t, EV["horseIn"] - 0.1, EV["horseIn"] + 0.9))
        ax, ay = lerp(CENTER[0], 640.0, hp), lerp(CENTER[1], 860.0, hp)
        z = lerp(1.13, 1.05, eoc(prog(t, T_H2, T_H2 + 0.24))) + 0.05 * hp
        shake = 4 * (1 - prog(t, T_H2, T_H2 + 0.16))
    elif t < T_TEST:                                   # hook 3: punch then push
        z = lerp(1.14, 1.05, eoc(prog(t, T_H3, T_H3 + 0.26))) + 0.03 * prog(t, T_H3 + 0.26, T_TEST)
        shake = 4 * (1 - prog(t, T_H3, T_H3 + 0.16))
    elif t < T_CMP:                                    # protected test section (visual moves only)
        if t < NC:
            z = lerp(1.13, 1.03, eoc(prog(t, T_TEST, T_TEST + 0.45))) + 0.03 * prog(t, T_TEST + 0.45, NC - 0.6)
            z += 0.07 * eios(prog(t, NC - 0.55, NC))                      # lean in on the switch
        else:
            z = lerp(1.13, 1.04, eoc(prog(t, NC, NC + 0.55))) + 0.03 * prog(t, NC + 0.55, Q0)
            z += 0.08 * eios(prog(t, Q0, Q0 + 0.5))                       # push in on "เป็นยังไงกันบ้างครับ"
            shake = 5 * (1 - prog(t, NC, NC + 0.2)) if t < NC + 0.2 else 0
    elif t < T_CL:                                     # comparison montage: snap-in per clip
        c = [c for c in EV["cmpClips"] if c[0] - 1e-6 <= t][-1]
        z = lerp(1.12, 1.04, eoc(prog(t, c[0], c[0] + 0.22))) + 0.02 * prog(t, c[0] + 0.22, c[1])
        shake = 6 * (1 - prog(t, c[0], c[0] + 0.16))
    else:                                              # closing CTA
        z = lerp(1.10, 1.03, eoc(prog(t, T_CL, T_CL + 0.4))) + 0.04 * prog(t, T_CL + 0.4, T_END)
        z += 0.03 * bump(t, EV["basketWord"], up=0.1, hold=0.35, down=0.4)
    return z, ax, ay, shake

def shake_xy(t, amp):
    return (amp * (math.sin(2 * math.pi * 13.0 * t + 0.3) * 0.7 + math.sin(2 * math.pi * 21.0 * t + 1.7) * 0.3),
            amp * (math.sin(2 * math.pi * 11.0 * t + 2.1) * 0.7 + math.sin(2 * math.pi * 17.0 * t + 0.4) * 0.3))

def affine(t, EV):
    """2x3 matrix mapping SOURCE pixels (720x1280, flipped) to OUTPUT pixels (1080x1920)"""
    z, ax, ay, amp = cam(t, EV)
    amp = min(amp, max(0.0, (z - 1.0) * 540 * 0.85))
    dx, dy = shake_xy(t, amp)
    s = BASE * z
    return np.array([[s, 0, ax - z * ax + dx], [0, s, ay - z * ay + dy]], np.float32), z

def to_out(pt, t, EV):
    M, _ = affine(t, EV)
    return float(M[0, 0] * pt[0] + M[0, 2]), float(M[1, 1] * pt[1] + M[1, 2])
