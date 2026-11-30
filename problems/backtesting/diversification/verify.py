"""Independent oracle for diversification, exact (inputs read as the decimals they are written as).

- portfolio_vol: the covariance matrix s_i s_j rho_ij built explicitly, w' Sigma w by matrix-vector products;
- equal-weight variance: count the n diagonal and n (n - 1) off-diagonal covariance entries, divide by n^2;
- combined Sharpe: mean / sd of the average with each strategy scaled to sd 1, as a signed exact square root;
- strategies_needed: search n (doubling, then bisection) for the smallest n with V(n) <= (1 + target) floor,
  compared exactly (no ceil of a float ratio); the floor is the limit rho var;
- min_var_weight: the vertex of the exact quadratic V(w) = Var(w R1 + (1 - w) R2), from three evaluations.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _sqrt(fr):
    with localcontext() as c:
        c.prec = 40
        return D(fr.numerator).sqrt() / D(fr.denominator).sqrt()


def portfolio_vol(weights, vols, corr):
    m = len(weights)
    S = [[_q(vols[i]) * _q(vols[j]) * _q(corr[i][j]) for j in range(m)] for i in range(m)]
    w = [_q(x) for x in weights]
    Sw = [sum(S[i][j] * w[j] for j in range(m)) for i in range(m)]
    var = sum(a * b for a, b in zip(w, Sw))
    return float(_sqrt(max(var, F(0))))


def _V(var, rho, n):
    return (n * var + n * (n - 1) * rho * var) / (n * n)


def equal_weight_variance(var, rho, n):
    return float(_V(_q(var), _q(rho), n))


def combined_sharpe(sharpe, rho, n):
    s = _q(sharpe)
    r2 = s * s / _V(F(1), _q(rho), n)
    mag = float(_sqrt(r2))
    return mag if s >= 0 else -mag


def strategies_needed(rho, target):
    if rho == 0:
        return None
    r, t = _q(rho), _q(target)
    ok = lambda n: _V(F(1), r, n) <= (1 + t) * r
    hi = 1
    while not ok(hi):
        hi *= 2
    lo = hi // 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return max(1, hi)


def min_var_weight(s1, s2, rho):
    a, b, r = _q(s1), _q(s2), _q(rho)
    V = lambda w: w * w * a * a + (1 - w) ** 2 * b * b + 2 * w * (1 - w) * r * a * b
    v0, v1, v2 = V(F(0)), V(F(1)), V(F(2))
    curv = (v2 - 2 * v1 + v0) / 2
    if curv == 0:
        return None
    return float(-(v1 - v0 - curv) / (2 * curv))
