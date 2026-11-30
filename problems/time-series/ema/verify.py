"""Independent oracle for ema: explicit weighted sums instead of the recursion.

- ema_t = (1 - a)^t x_0 + sum_{k=1}^{t} a (1 - a)^(t - k) x_k, each output computed from scratch in exact fractions;
- alpha_from_half_life: bisection for a with (1 - a)^h = 1/2 (60-digit decimals);
- irregular times: weight of x_k (k >= 1) is (1 - e^{-(t_k - t_{k-1}) / tau}) e^{-(t_i - t_k) / tau}, and of x_0 is
  e^{-(t_i - t_0) / tau}; summed from scratch for each output, 60 digits.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def ema(values, alpha):
    a, X = F(alpha), [F(v) for v in values]
    out = []
    for t in range(len(X)):
        s = (1 - a) ** t * X[0] + sum(a * (1 - a) ** (t - k) * X[k] for k in range(1, t + 1))
        out.append(float(s))
    return out


def alpha_from_half_life(h):
    with localcontext() as c:
        c.prec = 60
        H, lo, hi = D(repr(float(h))), D(0), D(1)
        for _ in range(220):
            mid = (lo + hi) / 2
            if (H * (1 - mid).ln()).exp() > D("0.5"):      # (1 - a)^h still above one half: a too small
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def ema_irregular(values, times, tau):
    with localcontext() as c:
        c.prec = 60
        X = [D(repr(float(v))) for v in values]
        T = [D(repr(float(v))) for v in times]
        ta = D(repr(float(tau)))
        out = []
        for i in range(len(X)):
            s = (-(T[i] - T[0]) / ta).exp() * X[0]
            for k in range(1, i + 1):
                s += (1 - (-(T[k] - T[k - 1]) / ta).exp()) * (-(T[i] - T[k]) / ta).exp() * X[k]
            out.append(float(s))
        return out
