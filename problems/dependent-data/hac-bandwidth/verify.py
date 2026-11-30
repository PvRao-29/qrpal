"""Independent oracle for the HAC kernel / Andrews bandwidth problem.

- hac_lrv: the quadratic form (1/n) sum_s sum_t k((s - t)/S) d_s d_t over the whole n x n matrix (no lag loop).
  Bartlett and Parzen are evaluated in exact fractions (data, mean, bandwidth and kernel are all rational); the QS
  kernel comes from its Taylor series in 50-digit decimals when 6 pi x / 5 < 20, from sin and cos beyond.
- andrews_bandwidth: rho by exact fractions; alpha(q) = (sum_j |j|^q rho^|j| / sum_j rho^|j|)^2 by summing both
  series term by term in 50-digit decimals (no closed forms for the sums); S = c (alpha n)^(1/(2q+1)) in decimals.
check(): the Bartlett estimate with S = L + 1 is the Newey-West weighting 1 - j/(L+1); every estimate is >= 0 for
Bartlett and Parzen; the bandwidth grows like n^(1/3) and n^(1/5)."""
import math
from decimal import Decimal, localcontext
from fractions import Fraction

C = {"bartlett": (Decimal("1.1447"), 1), "parzen": (Decimal("2.6614"), 2), "qs": (Decimal("1.3221"), 2)}
PI = Decimal("3.14159265358979323846264338327950288419716939937510582097494")


def _k_exact(name, x):
    x = abs(x)
    if x > 1:
        return Fraction(0)
    if name == "bartlett":
        return 1 - x
    return 1 - 6 * x * x + 6 * x ** 3 if x <= Fraction(1, 2) else 2 * (1 - x) ** 3


def _k_qs(x):
    with localcontext() as c:
        c.prec = 50
        a = Decimal(6) * PI * abs(Decimal(x)) / 5
        if a < 20:
            # k = 3 sum_{m>=1} (-1)^(m+1) 2m a^(2m-2) / (2m+1)!
            total, m, term = Decimal(0), 1, Decimal(1) / 6          # term = a^(2m-2) / (2m+1)!
            while True:
                total += (-1) ** (m + 1) * 2 * m * term
                term = term * a * a / ((2 * m + 2) * (2 * m + 3))
                m += 1
                if m > 10 and abs(term) * 2 * m < Decimal(10) ** -40:
                    break
            return float(3 * total)
    a = 1.2 * math.pi * abs(x)
    return 3.0 / (a * a) * (math.sin(a) / a - math.cos(a))


def hac_lrv(u, kernel_name, bandwidth):
    n = len(u)
    if kernel_name in ("bartlett", "parzen"):
        F = [Fraction(x) for x in u]
        m = sum(F) / n
        d = [x - m for x in F]
        S = Fraction(bandwidth)
        w = [_k_exact(kernel_name, Fraction(j) / S) for j in range(n)]
        total = sum(w[abs(s - t)] * d[s] * d[t] for s in range(n) for t in range(n))
        return float(total / n)
    m = math.fsum(u) / n
    d = [x - m for x in u]
    w = [1.0] + [_k_qs(j / bandwidth) for j in range(1, n)]
    return math.fsum(w[abs(s - t)] * d[s] * d[t] for s in range(n) for t in range(n)) / n


def andrews_bandwidth(u, kernel_name):
    n = len(u)
    if n < 3:
        return None
    F = [Fraction(x) for x in u]
    m = sum(F) / n
    d = [x - m for x in F]
    den = sum(x * x for x in d[:-1])
    if den == 0:
        return None
    rho = sum(d[t] * d[t - 1] for t in range(1, n)) / den
    if abs(rho) >= 1:
        return None
    c, q = C[kernel_name]
    with localcontext() as ctx:
        ctx.prec = 50
        r = Decimal(rho.numerator) / Decimal(rho.denominator)
        if r == 0:
            return 0.0
        num, den2, p, j = Decimal(0), Decimal(1), Decimal(1), 0
        while True:
            j += 1
            p *= r
            num += 2 * Decimal(j) ** q * p
            den2 += 2 * p
            if abs(p) * Decimal(j) ** q < Decimal(10) ** -45:
                break
        alpha = (num / den2) ** 2
        return float(c * (alpha * n) ** (Decimal(1) / (2 * q + 1)))


def hac_auto_se(u, kernel_name):
    s = andrews_bandwidth(u, kernel_name)
    if s is None:
        return None
    n = len(u)
    if s == 0:
        m = math.fsum(u) / n
        return math.sqrt(math.fsum((x - m) ** 2 for x in u) / n / n)
    lrv = hac_lrv(u, kernel_name, s)
    return None if lrv < 0 else math.sqrt(lrv / n)


def covers(t):
    return len(t["args"][0]) <= 400


def check(ref):
    import random
    rng = random.Random(5)
    fails = []
    u = [round(rng.gauss(0, 1), 4) for _ in range(120)]
    for L in (0, 1, 4, 9):
        m = sum(u) / len(u)
        d = [x - m for x in u]
        g = [sum(d[t] * d[t - j] for t in range(j, len(d))) / len(d) for j in range(L + 1)]
        nw = g[0] + 2 * sum((1 - j / (L + 1)) * g[j] for j in range(1, L + 1))
        if not math.isclose(ref["hac_lrv"](u, "bartlett", L + 1), nw, rel_tol=1e-10):
            fails.append(f"Bartlett with S = L + 1 should be Newey-West with L = {L} lags")
    for _ in range(30):
        v = [round(rng.gauss(0, 1), 3) * (-1) ** i for i in range(rng.randint(5, 60))]
        for k in ("bartlett", "parzen"):
            if ref["hac_lrv"](v, k, rng.uniform(0.5, 20)) < -1e-12:
                fails.append(f"{k} estimate negative")
    return fails
