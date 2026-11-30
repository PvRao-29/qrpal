"""Dollar-neutral and beta-neutral long-short books, and a two-instrument hedge that achieves both.

Keep the longs, scale every short by one factor k > 0.
    dollar neutral:  L + k S = 0 with L = sum of longs, S = sum of shorts (negative):  k = -L / S.
    beta neutral:    BL + k BS = 0 with BL = sum_{w > 0} w beta, BS = sum_{w < 0} w beta:  k = -BL / BS,
                     which needs BL and BS of opposite signs (otherwise no positive k exists).
A beta-neutral book is generally not dollar-neutral (long high beta, short low beta means more short dollars).
To make the book both, add two hedge instruments with betas b1 != b2 and solve
    h1 + h2 = -sum w,     b1 h1 + b2 h2 = -sum w beta
    h1 = (b2 sum w - sum w beta) / (b1 - b2),     h2 = -sum w - h1.

Time O(n), space O(n).
"""
import math


def _scale_shorts(weights, k):
    return [w * k if w < 0 else float(w) for w in weights]


def dollar_neutral(weights):
    L = math.fsum(w for w in weights if w > 0)
    S = math.fsum(w for w in weights if w < 0)
    if L == 0 or S == 0:
        return None
    return _scale_shorts(weights, -L / S)


def beta_neutral(weights, betas):
    BL = math.fsum(w * b for w, b in zip(weights, betas) if w > 0)
    BS = math.fsum(w * b for w, b in zip(weights, betas) if w < 0)
    if BS == 0 or BL == 0:
        return None
    k = -BL / BS
    if k <= 0:
        return None
    return _scale_shorts(weights, k)


def hedge_both(weights, betas, beta_1, beta_2):
    if beta_1 == beta_2:
        return None
    net = math.fsum(weights)
    net_beta = math.fsum(w * b for w, b in zip(weights, betas))
    h1 = (beta_2 * net - net_beta) / (beta_1 - beta_2)
    return [h1, -net - h1]
