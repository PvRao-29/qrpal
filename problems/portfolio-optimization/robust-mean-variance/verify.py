"""Independent oracle for robust-mean-variance: Newton's method on the full n-dimensional problem.

No scalar reduction. The robust objective f(w) = m'w - k sqrt(w'Tw) - (g/2) w'Sw is maximised directly by
equality-constrained Newton steps (the KKT system [H 1; 1' 0][d; l] = [-grad; 0] from a feasible start) with the
exact Hessian H = -(g S + k (T/s - T w w' T / s^3)), s = sqrt(w'Tw), and a backtracking line search; it stops when
the Newton decrement is at rounding level. f is strictly concave and smooth away from w = 0, which the budget
excludes. Unbudgeted: the oracle decides "w = 0" by the exact subgradient test m'T^-1 m <= k^2 in fractions, and
otherwise runs unconstrained Newton from the plain mean-variance position.

The worst-case mean is computed by minimising mu'w over the ellipsoid as a Lagrange problem: mu = m - T w / (2 l)
with l chosen to put mu on the boundary, evaluated in exact fractions up to one square root.

check(ref): sampled points on the ellipsoid boundary never give a lower mu'w than worst_case_mean; and the robust
weights are never beaten by random feasible perturbations in robust objective."""
import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40


def _solve(M, b):
    n = len(M)
    G = [list(M[i]) + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(G[r][c]))
        G[c], G[p] = G[p], G[c]
        for r in range(c + 1, n):
            f = G[r][c] / G[c][c]
            for k in range(c, n + 1):
                G[r][k] -= f * G[c][k]
    x = [0 * b[0]] * n
    for i in range(n - 1, -1, -1):
        x[i] = (G[i][n] - sum(G[i][k] * x[k] for k in range(i + 1, n))) / G[i][i]
    return x


def _mv(M, v):
    return [sum(a * b for a, b in zip(row, v)) for row in M]


def _obj(w, m, S, T, g, k):
    return sum(a * b for a, b in zip(m, w)) - k * math.sqrt(sum(a * b for a, b in zip(w, _mv(T, w)))) - g / 2 * sum(
        a * b for a, b in zip(w, _mv(S, w)))


def _newton(w, m, S, T, g, k, budget):
    n = len(w)
    for _ in range(200):
        Tw, Sw = _mv(T, w), _mv(S, w)
        s = math.sqrt(sum(a * b for a, b in zip(w, Tw)))
        grad = [m[i] - k * Tw[i] / s - g * Sw[i] for i in range(n)]
        H = [[-(g * S[i][j] + k * (T[i][j] / s - Tw[i] * Tw[j] / s ** 3)) for j in range(n)] for i in range(n)]
        if budget:
            K = [H[i] + [1.0] for i in range(n)] + [[1.0] * n + [0.0]]
            d = _solve(K, [-x for x in grad] + [0.0])[:n]
        else:
            d = _solve(H, [-x for x in grad])
        dec = sum(a * b for a, b in zip(grad, d))                # = -d'Hd >= 0
        if dec < 1e-30:
            break
        t, f0 = 1.0, _obj(w, m, S, T, g, k)
        while t > 1e-12:
            wn = [a + t * b for a, b in zip(w, d)]
            if sum(x * x for x in wn) > 0 and _obj(wn, m, S, T, g, k) >= f0 + 0.25 * t * dec - 1e-18:
                break
            t /= 2
        w = wn
    return w


def robust_weights(mu_hat, cov, omega, gamma, kappa):
    n = len(mu_hat)
    return _newton([1.0 / n] * n, mu_hat, cov, omega, gamma, kappa, True)


def robust_weights_unbudgeted(mu_hat, cov, omega, gamma, kappa):
    n = len(mu_hat)
    T = [[F(v) for v in row] for row in omega]
    m = [F(v) for v in mu_hat]
    z = _solve(T, m)
    if sum(a * b for a, b in zip(m, z)) <= F(kappa) ** 2:
        return [0.0] * n
    w0 = [x / gamma for x in _solve(cov, mu_hat)]
    return _newton(w0, mu_hat, cov, omega, gamma, kappa, False)


def worst_case_mean(weights, mu_hat, omega, kappa):
    w = [F(v) for v in weights]
    m = [F(v) for v in mu_hat]
    T = [[F(v) for v in row] for row in omega]
    k = F(kappa)
    Tw = [sum(T[i][j] * w[j] for j in range(len(w))) for i in range(len(w))]
    q = sum(a * b for a, b in zip(w, Tw))                         # w'Tw
    if k == 0 or q == 0:
        return float(sum(a * b for a, b in zip(m, w)))
    # minimise mu'w s.t. (mu - m)'T^-1(mu - m) = k^2: mu = m - c T w with c = k / sqrt(w'Tw) on the boundary
    root = Decimal(q.numerator) / Decimal(q.denominator)
    c = Decimal(k.numerator) / Decimal(k.denominator) / root.sqrt()
    mu_star = [Decimal(mi.numerator) / Decimal(mi.denominator) - c * (Decimal(t.numerator) / Decimal(t.denominator))
               for mi, t in zip(m, Tw)]
    return float(sum(a * Decimal(b.numerator) / Decimal(b.denominator) for a, b in zip(mu_star, w)))


def check(ref):
    rng = random.Random(18)
    fails = []
    for trial in range(15):
        n = rng.randint(2, 5)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 2)]
        S = [[sum(A[k][i] * A[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
        B = [[rng.gauss(0, 0.05) for _ in range(n)] for _ in range(n + 2)]
        T = [[sum(B[k][i] * B[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
        m = [rng.uniform(0, 0.12) for _ in range(n)]
        g, k = rng.uniform(1, 5), rng.uniform(0.1, 3)
        w = ref["robust_weights"](m, S, T, g, k)
        wc = ref["worst_case_mean"](w, m, T, k)
        L = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1):
                s = T[i][j] - sum(L[i][p] * L[j][p] for p in range(j))
                L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
        for _ in range(200):
            u = [rng.gauss(0, 1) for _ in range(n)]
            nu = math.sqrt(sum(x * x for x in u))
            mu = [m[i] + k * sum(L[i][p] * u[p] for p in range(i + 1)) / nu for i in range(n)]
            if sum(a * b for a, b in zip(mu, w)) < wc - 1e-12:
                fails.append(f"trial {trial}: a point of the ellipsoid is worse than worst_case_mean")
                break
        f0 = _obj(w, m, S, T, g, k)
        for _ in range(100):
            d = [rng.gauss(0, 0.02) for _ in range(n)]
            dm = sum(d) / n
            p = [a + b - dm for a, b in zip(w, d)]
            if _obj(p, m, S, T, g, k) > f0 + 1e-13:
                fails.append(f"trial {trial}: a feasible perturbation beats the robust weights")
                break
    return fails
