"""Smoothing an AR(1) signal with an EMA: how much IC it keeps and how much turnover it saves.

Signal: s_t = rho s_{t-1} + eps_t, stationary with Var(s) = 1. Smoothed: e_t = lam e_{t-1} + (1 - lam) s_t, so
e_t = (1 - lam) sum_k lam^k s_{t-k}. With Cov(s_t, s_{t-k}) = rho^|k|:
    Cov(e_t, s_t)  = (1 - lam) sum_k (lam rho)^k = (1 - lam) / (1 - lam rho)
    Var(e_t)       = (1 - lam)^2 sum_{j,k} lam^(j+k) rho^|j-k| = (1 - lam)(1 + lam rho) / ((1 + lam)(1 - lam rho))
    corr(e_t, s_t) = sqrt((1 - lam^2) / (1 - lam^2 rho^2))                        (the IC retained)
    lag-1 autocorrelation of e:  (lam + rho) / (1 + lam rho)        (from e_t = lam e_{t-1} + (1 - lam) s_t and
                                 Cov(s_t, e_{t-1}) = rho Cov(s_{t-1}, e_{t-1}))
If returns satisfy r_{t+1} = ic s_t + noise independent of the signal's past, then corr(e_t, r_{t+1}) =
ic corr(e_t, s_t). Turnover of a position proportional to the standardised signal is measured by the sd of its
daily change, sqrt(2 (1 - autocorr)); relative to trading the raw signal that is
    sqrt((1 - (lam + rho)/(1 + lam rho)) / (1 - rho)) = sqrt((1 - lam) / (1 + lam rho)).
Near rho = 1 the retained IC falls slowly and the turnover saving is large: smoothing a persistent signal is cheap.

Time O(1), space O(1).
"""
import math


def ema_ic_retained(rho, lam):
    return math.sqrt((1 - lam) * (1 + lam) / ((1 - lam * rho) * (1 + lam * rho)))


def ema_autocorr(rho, lam):
    return (lam + rho) / (1 + lam * rho)


def ema_turnover_ratio(rho, lam):
    return math.sqrt((1 - lam) / (1 + lam * rho))


def lambda_for_turnover(rho, ratio):
    """Follow-up: the lam whose turnover ratio is `ratio`: (1 - lam)/(1 + lam rho) = ratio^2, solved for lam."""
    if not 0 < ratio <= 1:
        return None
    q = ratio * ratio
    return (1 - q) / (1 + rho * q)
