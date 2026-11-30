"""Hedge ratios: OLS in both directions, total least squares, and the reduced major axis.

With centred sums Sxx = sum (x - xbar)^2, Syy, Sxy:
    OLS of y on x:          b = Sxy / Sxx           (minimises vertical squared distances)
    1 / OLS of x on y:      b = Syy / Sxy           (minimises horizontal squared distances)
    total least squares:    the slope of the leading eigenvector of [[Sxx, Sxy], [Sxy, Syy]] (minimises
                            perpendicular squared distances). Setting the derivative of
                            sum (y~ - b x~)^2 / (1 + b^2) to zero gives Sxy b^2 + (Sxx - Syy) b - Sxy = 0, whose root
                            with the sign of Sxy is
                            b = (D + sqrt(D^2 + 4 Sxy^2)) / (2 Sxy) = 2 Sxy / (-D + sqrt(D^2 + 4 Sxy^2)), D = Syy - Sxx.
                            The first form loses digits when D < 0 and the second when D > 0, so use the one whose
                            denominator has no cancellation.
    reduced major axis:     sign(Sxy) sqrt(Syy / Sxx), the TLS slope after standardising both series, mapped back:
                            the geometric mean of the two OLS slopes.
For Sxy != 0, |OLS| < |RMA|, |TLS| < |1/OLS(x on y)|, and the TLS slope of (x, y) is the reciprocal of that of (y, x).
Sxy = 0: TLS is horizontal if Sxx > Syy, vertical (None) if Syy > Sxx, undefined if they are equal.

Time O(n), space O(1).
"""
import math


def _moments(y, x):
    n = len(x)
    if n < 2:
        return None
    xb, yb = math.fsum(x) / n, math.fsum(y) / n
    sxx = math.fsum((u - xb) ** 2 for u in x)
    syy = math.fsum((v - yb) ** 2 for v in y)
    sxy = math.fsum((u - xb) * (v - yb) for u, v in zip(x, y))
    return sxx, syy, sxy


def ols_hedge(y, x):
    m = _moments(y, x)
    if m is None or m[0] == 0:
        return None
    return m[2] / m[0]


def reverse_hedge(y, x):
    m = _moments(y, x)
    if m is None or m[2] == 0:
        return None
    return m[1] / m[2]


def tls_hedge(y, x):
    m = _moments(y, x)
    if m is None:
        return None
    sxx, syy, sxy = m
    if sxy == 0:
        return 0.0 if sxx > syy else None
    d = syy - sxx
    r = math.hypot(d, 2 * sxy)
    if d >= 0:
        return (d + r) / (2 * sxy)
    return 2 * sxy / (r - d)


def rma_hedge(y, x):
    m = _moments(y, x)
    if m is None or m[2] == 0 or m[0] == 0:
        return None
    return math.copysign(math.sqrt(m[1] / m[0]), m[2])
