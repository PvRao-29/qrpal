"""A dynamic hedge ratio: the Kalman filter with a time-varying observation coefficient.

Model:  beta_t = beta_{t-1} + w_t,  Var(w) = q        y_t = beta_t * x_t + v_t,  Var(v) = r
        beta_0 ~ N(beta0, p0); the x_t are known numbers.

Same loop as "Tracking a Hidden Level", with x_t in the observation. After t-1 steps beta_{t-1} ~ N(b, P).

    predict   S = P + q                        the hedge ratio drifted, so the belief widens
              yhat = b * x_t,   F = x_t^2 S + r  prediction of y_t and its variance
    update    K = S x_t / F                    gain per unit of surprise in y
              b <- b + K (y_t - yhat)
              P <- S - K x_t S = S r / F

(Combining precisions: 1/P' = 1/S + x_t^2/r, the observation is worth x_t^2/r units of information about beta.)
With x_t = 1 this is exactly the level filter; with x_t = 0 nothing is learned (K = 0, P = S).

Innovations: e_t = (y_t - yhat_t) / sqrt(F_t), formed BEFORE the update. Under the model they are i.i.d. N(0, 1).

Time O(n), space O(n) for the output.
"""
import math


def _run(y, x, q, r, beta0, p0):
    b, p = float(beta0), float(p0)
    for yt, xt in zip(y, x):
        s = p + q
        f = xt * xt * s + r
        e = yt - b * xt
        k = s * xt / f
        b += k * e
        p = s * r / f
        yield b, p, e / math.sqrt(f)


def kalman_beta(y, x, q, r, beta0, p0):
    betas, variances = [], []
    for b, p, _ in _run(y, x, q, r, beta0, p0):
        betas.append(b)
        variances.append(p)
    return [betas, variances]


def innovations(y, x, q, r, beta0, p0):
    return [e for _, _, e in _run(y, x, q, r, beta0, p0)]
