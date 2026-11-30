"""Tracking a hidden level (the Kalman filter for a random walk observed with noise).

Model:  x_t = x_{t-1} + w_t,  Var(w) = q        y_t = x_t + v_t,  Var(v) = r        x_0 ~ N(m0, p0)

Keep the belief about the current level as a mean m and a variance P. For each observation:

    predict   S = P + q                  the level moved, so the belief widens (the mean does not change)
    update    K = S / (S + r)            weight on the new observation (inverse-variance weighting)
              m <- m + K * (y - m)
              P <- (1 - K) * S           equivalently S*r / (S + r) = K * r

The update is the usual rule for combining two independent estimates of the same number, the prediction (variance
S) and the observation (variance r): weight each by the other's variance.

Steady state: S = P + q and P = S*r / (S + r) give S^2 - q*S - q*r = 0. With lam = q / r the limiting gain
K = S / (S + r) solves K^2 + lam*K - lam = 0:

    K = (-lam + sqrt(lam^2 + 4*lam)) / 2 = 2 / (1 + sqrt(1 + 4/lam))

(the second form avoids cancellation). From then on m <- m + K*(y - m): an EMA with alpha = K.

Likelihood: given the past, y_t is normal with mean m (the prediction) and variance F = S + r, so
    log L = sum_t -0.5 * (log(2*pi*F_t) + (y_t - m_{t-1})^2 / F_t).

Time O(n), space O(n) for the output (O(1) state).
"""
import math


def filter_level(ys, q, r, m0, p0):
    m, p = float(m0), float(p0)
    out = []
    for y in ys:
        s = p + q
        k = s / (s + r)
        m += k * (y - m)
        p = (1 - k) * s
        out.append([m, p])
    return out


def steady_state_gain(q, r):
    if q == 0:
        return 0.0
    lam = q / r
    return 2 / (1 + math.sqrt(1 + 4 / lam))


def log_likelihood(ys, q, r, m0, p0):
    m, p = float(m0), float(p0)
    total = 0.0
    for y in ys:
        s = p + q
        f = s + r                               # variance of the one-step-ahead forecast error
        total -= 0.5 * (math.log(2 * math.pi * f) + (y - m) ** 2 / f)
        k = s / f
        m += k * (y - m)
        p = (1 - k) * s
    return total
