"""ITU-R BS.1770 integrated loudness + simple helpers (48 kHz)."""
import numpy as np
from scipy import signal
SR = 48000
_B1 = [1.53512485958697, -2.69169618940638, 1.19839281085285]; _A1 = [1.0, -1.69065929318241, 0.73248077421585]
_B2 = [1.0, -2.0, 1.0]; _A2 = [1.0, -1.99004745483398, 0.99007225036621]


def kw(x):
    return signal.lfilter(_B2, _A2, signal.lfilter(_B1, _A1, x))


def lufs(x):
    """x: (ch, n) or (n,)"""
    x = np.atleast_2d(x)
    y = np.array([kw(c) for c in x])
    blk, hop = int(0.4 * SR), int(0.1 * SR)
    if y.shape[1] < blk:
        return -70.0
    idx = range(0, y.shape[1] - blk + 1, hop)
    z = np.array([np.sum(np.mean(y[:, i:i + blk] ** 2, axis=1)) for i in idx])
    L = -0.691 + 10 * np.log10(z + 1e-12)
    z = z[L > -70]
    if not len(z):
        return -70.0
    rel = -0.691 + 10 * np.log10(np.mean(z)) - 10
    z2 = z[(-0.691 + 10 * np.log10(z)) > rel]
    return float(-0.691 + 10 * np.log10(np.mean(z2)))


def short_term(x, t0, t1):
    x = np.atleast_2d(x)
    return lufs(x[:, int(t0 * SR):int(t1 * SR)])


def true_peak_db(x):
    x = np.atleast_2d(x)
    up = signal.resample_poly(x, 4, 1, axis=1)
    return float(20 * np.log10(np.max(np.abs(up)) + 1e-12))
