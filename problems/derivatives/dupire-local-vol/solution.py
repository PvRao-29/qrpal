"""Dupire local volatility from a grid of call prices.

Dupire: if dS = (r - q) S dt + sigma_loc(S, t) S dW, the call prices C(K, T) satisfy the forward equation
    C_T = (1/2) sigma_loc(K, T)^2 K^2 C_KK - (r - q) K C_K - q C,
so  sigma_loc^2 = (C_T + (r - q) K C_K + q C) / ((1/2) K^2 C_KK).
On a grid: at an interior node (K_i, T_j) take the quadratic through the three neighbouring strikes (same T) and
the quadratic through the three neighbouring maturities (same K), and use their derivatives at the node:
    C_KK = 2 [ (C_{i+1} - C_i)/h2 - (C_i - C_{i-1})/h1 ] / (h1 + h2),
    C_K  = [ h1^2 (C_{i+1} - C_i) + h2^2 (C_i - C_{i-1}) ] / (h1 h2 (h1 + h2)),
and C_T the same first-derivative formula in T. A non-positive denominator (non-convex prices) or a negative
numerator (calendar arbitrage) has no real local vol: None.

Time O(n m), space O(n m).
"""
import math


def _d1(xm, x0, xp, ym, y0, yp):
    h1, h2 = x0 - xm, xp - x0
    return (h1 * h1 * (yp - y0) + h2 * h2 * (y0 - ym)) / (h1 * h2 * (h1 + h2))


def _d2(xm, x0, xp, ym, y0, yp):
    h1, h2 = x0 - xm, xp - x0
    return 2 * ((yp - y0) / h2 - (y0 - ym) / h1) / (h1 + h2)


def local_vol_grid(strikes, maturities, prices, r, q):
    out = []
    for j in range(1, len(maturities) - 1):
        row = []
        for i in range(1, len(strikes) - 1):
            K = strikes[i]
            k3, c3 = strikes[i - 1:i + 2], prices[j][i - 1:i + 2]
            CK, CKK = _d1(*k3, *c3), _d2(*k3, *c3)
            CT = _d1(*maturities[j - 1:j + 2], prices[j - 1][i], prices[j][i], prices[j + 1][i])
            num = CT + (r - q) * K * CK + q * prices[j][i]
            den = 0.5 * K * K * CKK
            row.append(math.sqrt(num / den) if den > 0 and num >= 0 else None)
        out.append(row)
    return out
