"""Independent oracle for Gaussian mutual information: integrate the log density ratio, no closed form.

- mi_bits and noisy_signal_mi_bits: I = E[log p(x, y) - log p(x) - log p(y)], with every log density written from
  the bivariate normal density (inverse covariance, determinant), integrated over (x, y) = A z for a standard normal
  z by the 2-D trapezoid rule with step 1/4 on [-14, 14]^2, in 50-digit decimals. For a Gaussian weight times a
  polynomial the rule is accurate far beyond the tolerance, and 50 digits survive the cancellation at rho near 1
  and at rho near 0. The float inputs are converted to decimals exactly.
- gaussian_mi_bits: the same expectation in d <= 4 dimensions by the 3-point Gauss-Hermite rule per coordinate
  (exact: the integrand is quadratic in z), densities from exact rational inverses and determinants.

check() tests properties on the reference: symmetry in rho, monotonicity in |rho|, the signal-plus-noise answer
equal to the bivariate one at rho^2 = s / (s + n), the data-processing inequality (adding more noise never adds
information), the chain rule for two observations, and invariance of the vector version under rescaling a
coordinate.
"""
import itertools
import math
from decimal import Decimal as D, getcontext
from fractions import Fraction

getcontext().prec = 50
LN2 = D(2).ln()
PI = D("3.14159265358979323846264338327950288419716939937510582097")
H = D(1) / 4
GRID = [D(k) * H for k in range(-56, 57)]
WTS = [H * (-(z * z) / 2).exp() / (2 * PI).sqrt() for z in GRID]


def _mi_2x2(a, b, c):
    """I(X;Y) in bits for covariance [[a, b], [b, c]] (decimals), by quadrature of the log density ratio."""
    det = a * c - b * b
    l11 = a.sqrt()
    l21 = b / l11
    l22 = (c - l21 * l21).sqrt()
    const = -(det.ln()) / 2 + (a.ln() + c.ln()) / 2          # log normalising constants of joint vs marginals
    tot = D(0)
    for z1, w1 in zip(GRID, WTS):
        x = l11 * z1
        for z2, w2 in zip(GRID, WTS):
            y = l21 * z1 + l22 * z2
            q_joint = (c * x * x - 2 * b * x * y + a * y * y) / det
            q_marg = x * x / a + y * y / c
            tot += w1 * w2 * (-q_joint + q_marg) / 2
    return float((const + tot) / LN2)


def mi_bits(rho):
    r = D(rho)
    if abs(r) >= 1:
        return None
    return _mi_2x2(D(1), r, D(1))


def noisy_signal_mi_bits(signal_var, noise_var):
    s, n = D(signal_var), D(noise_var)
    if s == 0:
        return 0.0
    if n == 0:
        return None
    return _mi_2x2(s, s, s + n)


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
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [[float(v) for v in row[n:]] for row in A], det


def _lndet(f):
    return math.log(f.numerator) - math.log(f.denominator)


def gaussian_mi_bits(cov, k):
    d = len(cov)
    inv, det = _inv_det(cov)
    invx, detx = _inv_det([row[:k] for row in cov[:k]])
    invy, dety = _inv_det([row[k:] for row in cov[k:]])
    const = 0.5 * (_lndet(detx) + _lndet(dety) - _lndet(det))
    L = [[0.0] * d for _ in range(d)]
    for i in range(d):
        for j in range(i + 1):
            s = cov[i][j] - sum(L[i][m] * L[j][m] for m in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    nodes = [(-math.sqrt(3), 1 / 6), (0.0, 2 / 3), (math.sqrt(3), 1 / 6)]
    terms = []
    for combo in itertools.product(nodes, repeat=d):
        z = [c[0] for c in combo]
        w = math.prod(c[1] for c in combo)
        v = [sum(L[i][m] * z[m] for m in range(i + 1)) for i in range(d)]
        quad = lambda M, u: sum(u[i] * M[i][j] * u[j] for i in range(len(u)) for j in range(len(u)))
        terms.append(w * 0.5 * (-quad(inv, v) + quad(invx, v[:k]) + quad(invy, v[k:])))
    return (const + math.fsum(terms)) / math.log(2)


def check(ref):
    import random
    rng = random.Random(9)
    fails = []
    mi, sn, gv = ref["mi_bits"], ref["noisy_signal_mi_bits"], ref["gaussian_mi_bits"]
    prev = 0.0
    for r in [i / 200 for i in range(200)]:
        v = mi(r)
        if v != mi(-r):
            fails.append(f"mi_bits not symmetric at {r}")
        if v < prev:
            fails.append(f"mi_bits decreases at rho = {r}")
        prev = v
    for _ in range(100):
        s, n = math.exp(rng.uniform(-5, 5)), math.exp(rng.uniform(-5, 5))
        a, b = sn(s, n), mi(math.sqrt(s / (s + n)))
        if not math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12):
            fails.append(f"signal+noise {a} vs bivariate at rho^2 = s/(s+n): {b}")
        if sn(s, n * 1.5) > a:
            fails.append("more noise gave more information")
        n2 = math.exp(rng.uniform(-3, 3))
        cov = [[s, s, s], [s, s + n, s], [s, s, s + n2]]
        both = gv(cov, 1)
        # chain rule: I(X; Y1, Y2) = I(X; Y1) + I(X; Y2 | Y1), and the second term is >= 0
        if both < a - 1e-12:
            fails.append("a second observation reduced the information")
        c = math.exp(rng.uniform(-2, 2))
        scaled = [[cov[i][j] * (c if i == 2 else 1) * (c if j == 2 else 1) for j in range(3)] for i in range(3)]
        if not math.isclose(gv(scaled, 1), both, rel_tol=1e-9, abs_tol=1e-12):
            fails.append("vector MI changed when a coordinate was rescaled")
    return fails
