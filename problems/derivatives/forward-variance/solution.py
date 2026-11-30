"""Forward variance from a term structure of implied vols.

Total variance w(T) = sigma_T^2 T is the integral of the instantaneous variance from 0 to T, so the forward variance
on [T_{i-1}, T_i] is (w_i - w_{i-1}) / (T_i - T_{i-1}); it must be >= 0 (calendar spreads of ATM-forward options have
non-negative value). Linear interpolation of w with flat extrapolation of the forward variance at both ends
(w = sigma_0^2 t before T_0, the last forward variance after T_{n-1}).
Forward start: by homogeneity the option at T_a is S_{T_a} times a call on 1 struck at k, whose value depends only
on the variance between T_a and T_b; E[e^{-r T_a} S_{T_a}] = S e^{-q T_a}.

Time O(n) per query, space O(n).
"""
import math


def _w(Ts, vols, t):
    """Interpolated total variance at t, and the forward variance of t's interval."""
    w = [v * v * T for T, v in zip(Ts, vols)]
    if t <= Ts[0]:
        fv = vols[0] ** 2
        return fv * t, fv
    for i in range(1, len(Ts)):
        if t <= Ts[i]:
            fv = (w[i] - w[i - 1]) / (Ts[i] - Ts[i - 1])
            return w[i - 1] + fv * (t - Ts[i - 1]), fv
    fv = vols[0] ** 2 if len(Ts) == 1 else (w[-1] - w[-2]) / (Ts[-1] - Ts[-2])
    return w[-1] + fv * (t - Ts[-1]), fv


def forward_vols(Ts, vols):
    out, prev_w, prev_t = [], 0.0, 0.0
    for T, v in zip(Ts, vols):
        fv = (v * v * T - prev_w) / (T - prev_t)
        out.append(math.sqrt(fv) if fv >= 0 else None)
        prev_w, prev_t = v * v * T, T
    return out


def interp_vol(Ts, vols, t):
    for T, v in zip(Ts, vols):
        if t == T:
            return float(v)
    w, fv = _w(Ts, vols, t)
    if fv < 0 or w < 0:
        return None
    return math.sqrt(w / t)


def forward_start_call(S, k, Ta, Tb, r, q, Ts, vols):
    var = (_w(Ts, vols, Tb)[0] - _w(Ts, vols, Ta)[0]) / (Tb - Ta)
    if var <= 0:
        return None
    sd = math.sqrt(var * (Tb - Ta))
    tau = Tb - Ta
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    d1 = (math.log(1 / k) + (r - q) * tau + 0.5 * sd * sd) / sd
    unit = math.exp(-q * tau) * N(d1) - k * math.exp(-r * tau) * N(d1 - sd)
    return S * math.exp(-q * Ta) * unit
