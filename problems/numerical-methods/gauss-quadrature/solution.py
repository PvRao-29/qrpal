"""Gauss-Legendre and Gauss-Hermite rules.

An n-point Gauss rule integrates every polynomial of degree <= 2n - 1 exactly against its weight function. Its
nodes are the roots of the degree-n orthogonal polynomial for that weight, and its weights are positive.

Legendre (weight 1 on [-1, 1]): P_0 = 1, P_1 = x, (k + 1) P_{k+1} = (2k + 1) x P_k - k P_{k-1}. Newton's method on
P_n from x = cos(pi (i - 1/4) / (n + 1/2)) converges to the i-th largest root in a few steps; P_n' comes from
(1 - x^2) P_n' = n (P_{n-1} - x P_n), and the weights are w_i = 2 / ((1 - x_i^2) P_n'(x_i)^2).

Hermite for the standard normal density (probabilists'): the orthonormal polynomials q_k = He_k / sqrt(k!) satisfy
x q_k = sqrt(k + 1) q_{k+1} + sqrt(k) q_{k-1}, so the nodes are the eigenvalues of the symmetric tridiagonal
(Jacobi) matrix with zero diagonal and off-diagonal sqrt(1), ..., sqrt(n - 1). They are found by bisection with
a Sturm count (the number of negative pivots of J - lambda I), polished by Newton steps using q_n' = sqrt(n)
q_{n-1}. The weights are w_i = 1 / (n q_{n-1}(x_i)^2) (Christoffel numbers); they sum to 1. Working with the
orthonormal q_k keeps every number moderate even where He_n is astronomically large.

Both rules are built on the positive half and mirrored, with an exact 0 in the middle for odd n.

normal_expectation: E f(mu + sigma Z) ~ sum_i w_i f(mu + sigma x_i).

Time O(n^2) per rule (O(n) per polynomial evaluation, a bounded number of steps per root, O(n) roots;
the bisection adds a factor of about 60). Space O(n).
"""
import math


def _mirror(pos, wpos, n):
    nodes = [-x for x in reversed(pos)] + ([0.0] if n % 2 else []) + pos
    return nodes, wpos


def gauss_legendre(n: int) -> list:
    xs, ws = [0.0] * n, [0.0] * n
    for i in range(n // 2):                      # roots in (0, 1), largest first
        x = math.cos(math.pi * (i + 0.75) / (n + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(1, n):
                p0, p1 = p1, ((2 * k + 1) * x * p1 - k * p0) / (k + 1)
            dp = n * (p0 - x * p1) / (1 - x * x)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-16:
                break
        p0, p1 = 1.0, x
        for k in range(1, n):
            p0, p1 = p1, ((2 * k + 1) * x * p1 - k * p0) / (k + 1)
        dp = n * (p0 - x * p1) / (1 - x * x)
        xs[n - 1 - i], xs[i] = x, -x
        ws[n - 1 - i] = ws[i] = 2.0 / ((1 - x * x) * dp * dp)
    if n % 2:
        p0, p1 = 1.0, 0.0                        # P_{n-1}(0) and P_n(0) = 0 for odd n
        for k in range(1, n):
            p0, p1 = p1, (-k * p0) / (k + 1)
        dp = n * p0
        xs[n // 2], ws[n // 2] = 0.0, 2.0 / (dp * dp)
    return [xs, ws]


def _q(n, x):
    """q_{n-1}(x), q_n(x) for the orthonormal probabilists' Hermite polynomials."""
    prev, cur = 0.0, 1.0
    for k in range(n):
        prev, cur = cur, (x * cur - math.sqrt(k) * prev) / math.sqrt(k + 1)
    return prev, cur


def _count_below(n, lam):
    """Eigenvalues of the Hermite Jacobi matrix that are < lam (negative pivots of J - lam I)."""
    count, d = 0, 0.0
    for k in range(n):
        off2 = k if k else 0.0                   # (sqrt k)^2 couples rows k-1 and k
        d = -lam - (off2 / d if k else 0.0)
        if d == 0.0:
            d = -1e-300
        if d < 0:
            count += 1
    return count


def gauss_hermite(n: int) -> list:
    bound = 2.0 * math.sqrt(n) + 2.0
    m = n // 2
    pos = []
    for j in range(n - m, n):                    # the eigenvalues with index n-m .. n-1 are the positive ones
        lo, hi = 0.0, bound
        for _ in range(70):                      # find lambda_j: count_below(lo) <= j < count_below(hi)
            mid = (lo + hi) / 2
            if _count_below(n, mid) <= j:
                lo = mid
            else:
                hi = mid
        x = (lo + hi) / 2
        for _ in range(3):
            qm, qn = _q(n, x)
            x -= qn / (math.sqrt(n) * qm)
        pos.append(x)
    wpos = []
    for x in pos:
        qm, _ = _q(n, x)
        wpos.append(1.0 / (n * qm * qm))
    weights = list(reversed(wpos))
    if n % 2:
        qm, _ = _q(n, 0.0)
        weights.append(1.0 / (n * qm * qm))
    weights += wpos
    nodes = [-x for x in reversed(pos)] + ([0.0] if n % 2 else []) + pos
    return [nodes, weights]


def _f(kind, a, x):
    if kind == "exp":
        return math.exp(a * x)
    if kind == "call":
        return max(math.exp(x) - a, 0.0)
    z = a * x                                    # logistic 1 / (1 + e^{-a x}), stable for both signs
    return 1.0 / (1.0 + math.exp(-z)) if z >= 0 else math.exp(z) / (1.0 + math.exp(z))


def normal_expectation(kind: str, a: float, mu: float, sigma: float, n: int) -> float:
    xs, ws = gauss_hermite(n)
    return sum(w * _f(kind, a, mu + sigma * x) for x, w in zip(xs, ws))
