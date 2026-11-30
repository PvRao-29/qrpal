"""Independent oracle for probabilistic-sharpe, in 50-digit decimals with its own normal CDF.

- Phi from the Taylor series of erf (|t| < 3) and the continued fraction for erfc beyond (no math.erfc);
- psr_from_returns: population central moments from exact fractions, Sharpe with the sample sd, then the PSR;
- min_track_record: bisection on T for PSR(T) = Phi(z), i.e. (sr - benchmark) sqrt(T - 1) / sqrt(radicand) = z,
  instead of the inverted formula.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F

PI = D("3.14159265358979323846264338327950288419716939937510582097494459")


def _erf_series(t):
    total, term, n = D(0), t, 0
    while True:
        add = term / (2 * n + 1)
        total += add
        if abs(add) < D("1e-60"):
            return 2 / PI.sqrt() * total
        n += 1
        term = -term * t * t / n


def _erfc_cf(t):
    tiny, f = D("1e-200"), t
    C, Dd, k = f, D(0), 1
    while k < 100000:
        a = D(k) / 2
        Dd = t + a * Dd
        Dd = tiny if Dd == 0 else Dd
        C = t + a / C
        C = tiny if C == 0 else C
        Dd = 1 / Dd
        delta = C * Dd
        f *= delta
        if abs(delta - 1) < D("1e-50"):
            break
        k += 1
    return (-(t * t)).exp() / PI.sqrt() / f


def _erfc(t):
    if t < 0:
        return 2 - _erfc(-t)
    return 1 - _erf_series(t) if t < 3 else _erfc_cf(t)


def _Phi(x):
    return _erfc(-x / D(2).sqrt()) / 2


def _d(x):
    return D(repr(float(x)))


def _rad(sr, skew, kurt):
    return 1 - skew * sr + (kurt - 1) / 4 * sr * sr


def sharpe_std_error(sr, skew, kurt, t):
    with localcontext() as c:
        c.prec = 50
        return float((_rad(_d(sr), _d(skew), _d(kurt)) / (_d(t) - 1)).sqrt())


def _psr(sr, b, skew, kurt, t):
    se = (_rad(sr, skew, kurt) / (t - 1)).sqrt()
    return _Phi((sr - b) / se)


def psr(sr, benchmark_sr, skew, kurt, t):
    with localcontext() as c:
        c.prec = 50
        return float(_psr(_d(sr), _d(benchmark_sr), _d(skew), _d(kurt), _d(t)))


def psr_from_returns(returns, benchmark_sr):
    n = len(returns)
    if n < 2 or min(returns) == max(returns):
        return None
    R = [F(r) for r in returns]
    m = sum(R) / n
    m2, m3, m4 = (sum((r - m) ** k for r in R) / n for k in (2, 3, 4))
    with localcontext() as c:
        c.prec = 50
        dd = lambda fr: D(fr.numerator) / D(fr.denominator)
        M2 = dd(m2)
        sr = dd(m) / (M2 * n / (n - 1)).sqrt()
        skew = dd(m3) / (M2 * M2.sqrt())
        kurt = dd(m4) / (M2 * M2)
        return float(_psr(sr, _d(benchmark_sr), skew, kurt, D(n)))


def min_track_record(sr, benchmark_sr, skew, kurt, z):
    if sr <= benchmark_sr:
        return None
    with localcontext() as c:
        c.prec = 50
        S, B, Z = _d(sr), _d(benchmark_sr), _d(z)
        rad = _rad(S, _d(skew), _d(kurt))
        g = lambda T: (S - B) * (T - 1).sqrt() / rad.sqrt()
        lo, hi = D(1), D(2)
        while g(hi) < Z:
            hi *= 2
        for _ in range(250):
            mid = (lo + hi) / 2
            if g(mid) < Z:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)
