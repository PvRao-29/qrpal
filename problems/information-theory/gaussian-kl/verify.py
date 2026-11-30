"""Independent oracle for the Gaussian KL divergences: integrate the log density ratio, no closed form.

- kl_normal: D = integral of phi(z) [log p(x) - log q(x)] dz with x = mu1 + sigma1 z, each log density evaluated
  from the normal density's formula. The trapezoid rule with step 1/4 on [-40, 40], in 40-digit decimals: for a
  Gaussian weight times a polynomial it is accurate to far below 1e-100 (the error decays like exp(-2 pi^2 / h^2)).
- kl_diag_normal: the same integral, one coordinate at a time, summed.
- kl_mvn: E_p[log p(X) - log q(X)] over X = mu1 + L1 Z with the 3-point Gauss-Hermite rule in every coordinate
  (exact for polynomials of degree 5, and the integrand is quadratic in Z). The densities use inverses and
  determinants in exact rational arithmetic (Gauss-Jordan on fractions), not Cholesky solves and traces.

check() tests properties on the reference: D >= 0, D = 0 for equal arguments, invariance when both distributions
go through the same affine map, the full-covariance version agreeing with the diagonal one on diagonal matrices,
and the asymmetry D(p||q) != D(q||p) for unequal variances.
"""
import itertools
import math
from decimal import Decimal as D, getcontext
from fractions import Fraction

getcontext().prec = 40
H = D(1) / 4
GRID = [D(k) * H for k in range(-160, 161)]
TWO_PI = 2 * D("3.14159265358979323846264338327950288419716939937510")
WTS = [H * (-(z * z) / 2).exp() / TWO_PI.sqrt() for z in GRID]


def _d(x):
    return D(repr(float(x)))


def _logpdf(x, m, s):
    return -(s * s * TWO_PI).ln() / 2 - (x - m) ** 2 / (2 * s * s)


def kl_normal(mu1, sigma1, mu2, sigma2):
    m1, s1, m2, s2 = map(_d, (mu1, sigma1, mu2, sigma2))
    tot = D(0)
    for z, w in zip(GRID, WTS):
        x = m1 + s1 * z
        tot += w * (_logpdf(x, m1, s1) - _logpdf(x, m2, s2))
    return float(tot)


def kl_diag_normal(mu1, sigma1, mu2, sigma2):
    return math.fsum(kl_normal(a, b, c, d) for a, b, c, d in zip(mu1, sigma1, mu2, sigma2))


def _inv_det(S):
    n = len(S)
    A = [[Fraction(v) for v in row] + [Fraction(int(i == j)) for j in range(n)] for i, row in enumerate(S)]
    det = Fraction(1)
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            det = -det
        det *= A[c][c]
        piv = A[c][c]
        A[c] = [v / piv for v in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    return [[float(v) for v in row[n:]] for row in A], det


def _chol(S):
    n = len(S)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = S[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    return L


def kl_mvn(mu1, cov1, mu2, cov2):
    d = len(mu1)
    inv1, det1 = _inv_det(cov1)
    inv2, det2 = _inv_det(cov2)
    const = 0.5 * (math.log(det2.numerator) - math.log(det2.denominator)
                   - math.log(det1.numerator) + math.log(det1.denominator))
    L = _chol(cov1)
    nodes = [(-math.sqrt(3), 1 / 6), (0.0, 2 / 3), (math.sqrt(3), 1 / 6)]
    terms = []
    for combo in itertools.product(nodes, repeat=d):
        z = [c[0] for c in combo]
        w = math.prod(c[1] for c in combo)
        x = [mu1[i] + sum(L[i][k] * z[k] for k in range(i + 1)) for i in range(d)]
        a = [x[i] - mu1[i] for i in range(d)]
        b = [x[i] - mu2[i] for i in range(d)]
        qa = sum(a[i] * inv1[i][j] * a[j] for i in range(d) for j in range(d))
        qb = sum(b[i] * inv2[i][j] * b[j] for i in range(d) for j in range(d))
        terms.append(w * (-0.5 * qa + 0.5 * qb))
    return const + math.fsum(terms)


def check(ref):
    import random
    rng = random.Random(8)
    fails = []
    kl, kd, km = ref["kl_normal"], ref["kl_diag_normal"], ref["kl_mvn"]
    for _ in range(200):
        m1, m2 = rng.uniform(-3, 3), rng.uniform(-3, 3)
        s1, s2 = math.exp(rng.uniform(-3, 3)), math.exp(rng.uniform(-3, 3))
        v = kl(m1, s1, m2, s2)
        if v < 0:
            fails.append(f"negative KL {v}")
        if kl(m1, s1, m1, s1) != 0.0:
            fails.append(f"KL of a distribution with itself is {kl(m1, s1, m1, s1)}")
        a, b = rng.choice([-1, 1]) * math.exp(rng.uniform(-2, 2)), rng.uniform(-5, 5)
        w = kl(a * m1 + b, abs(a) * s1, a * m2 + b, abs(a) * s2)
        if not math.isclose(v, w, rel_tol=1e-9, abs_tol=1e-12):
            fails.append(f"KL not invariant under x -> {a} x + {b}: {v} vs {w}")
        if abs(math.log(s1 / s2)) > 0.1 and math.isclose(v, kl(m2, s2, m1, s1), rel_tol=1e-6):
            fails.append(f"KL symmetric for unequal variances? {v}")
    for _ in range(30):
        d = rng.randint(1, 4)
        mu1 = [rng.uniform(-2, 2) for _ in range(d)]
        mu2 = [rng.uniform(-2, 2) for _ in range(d)]
        s1 = [math.exp(rng.uniform(-1, 1)) for _ in range(d)]
        s2 = [math.exp(rng.uniform(-1, 1)) for _ in range(d)]
        c1 = [[s1[i] ** 2 if i == j else 0.0 for j in range(d)] for i in range(d)]
        c2 = [[s2[i] ** 2 if i == j else 0.0 for j in range(d)] for i in range(d)]
        x, y = kd(mu1, s1, mu2, s2), km(mu1, c1, mu2, c2)
        if not math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12):
            fails.append(f"diagonal {x} vs full covariance {y}")
    return fails
