"""Independent oracle for sliding-median: sort every window from scratch (the method the problem forbids). The even
median is averaged exactly. Covers n * window <= 3e6."""
from fractions import Fraction as F


def sliding_median(xs, window):
    out = []
    for i in range(len(xs) - window + 1):
        s = sorted(xs[i:i + window])
        m = window // 2
        out.append(float(s[m]) if window % 2 else float((F(s[m - 1]) + F(s[m])) / 2))
    return out


def sliding_quantile(xs, window, q):
    k = int(q * (window - 1))
    return [float(sorted(xs[i:i + window])[k]) for i in range(len(xs) - window + 1)]


def covers(t):
    xs, w = t["args"][0], t["args"][1]
    return len(xs) * max(1, min(w, len(xs))) <= 3_000_000
