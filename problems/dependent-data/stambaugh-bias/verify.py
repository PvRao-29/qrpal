"""Independent oracle for the Stambaugh problem. It never uses the identity E[bhat - beta] = gamma E[rhohat - rho].

- exact_slope_bias: build actual returns and run the predictive regression itself. For T <= 7, enumerate every
  path of (v_t, e_t) with v_t = +-1 and e_t = +-1 (4^T equally likely paths), set r_t = alpha + beta x_{t-1} +
  gamma v_t + e_t with arbitrary alpha = 0.3, beta = 0.37, and average bhat - beta. For larger T, enumerate the
  v paths with e = 0 (bhat is linear in e and every sign pattern of e appears with its mirror, so the e terms
  cancel exactly in the average).
- stambaugh_bias: the first-order bias is Kendall's E[rhohat - rho] ~ -(1 + 3 rho)/T times the ratio
  E[bhat - beta] / E[rhohat - rho]; the oracle measures that ratio by exact enumeration in a discrete model where
  (u_t, v_t) is drawn from a 4-point joint table with Var(v) = sigma_v^2 and Cov(u, v) = sigma_uv (u = +-s,
  P(u has the sign of v) = (1 + c)/2), so gamma is never written down.
- predictive_regression: bhat and rhohat by exact-fraction normal equations, and gammahat as the coefficient of x_t
  in the three-regressor OLS of r_t on [1, x_{t-1}, x_t] (Gauss-Jordan elimination in fractions), not as a
  residual-on-residual slope.
check(): bhat = b + gammahat rhohat (the omitted-variable identity) on random data."""
import itertools
import math
from fractions import Fraction


def _ols_slope(z, w):
    n = len(z)
    mz, mw = sum(z) / n, sum(w) / n
    return sum((a - mz) * (b - mw) for a, b in zip(z, w)) / sum((a - mz) ** 2 for a in z)


def _bias_by_enumeration(rho, gamma, T, alpha=0.3, beta=0.37):
    total, count = 0.0, 0
    if T <= 7:
        for v in itertools.product((-1.0, 1.0), repeat=T):
            x = [0.0]
            for vt in v:
                x.append(rho * x[-1] + vt)
            for e in itertools.product((-1.0, 1.0), repeat=T):
                r = [alpha + beta * x[t] + gamma * v[t] + e[t] for t in range(T)]
                total += _ols_slope(x[:-1], r)
                count += 1
    else:
        for v in itertools.product((-1.0, 1.0), repeat=T):
            x = [0.0]
            for vt in v:
                x.append(rho * x[-1] + vt)
            r = [alpha + beta * x[t] + gamma * v[t] for t in range(T)]
            total += _ols_slope(x[:-1], r)
            count += 1
    return total / count - beta


def exact_slope_bias(rho, gamma, T):
    return _bias_by_enumeration(rho, gamma, T)


def stambaugh_bias(rho, sigma_uv, sigma_v, T):
    if sigma_uv == 0:
        return 0.0
    s = 2 * abs(sigma_uv) / sigma_v + 1.0
    c = sigma_uv / (s * sigma_v)                 # Cov(u, v) = s sigma_v c = sigma_uv
    n = 5
    outcomes = [(sv, su, ((1 + c) if su == sv else (1 - c)) / 4) for sv in (-1, 1) for su in (-1, 1)]
    eb = er = 0.0
    for path in itertools.product(outcomes, repeat=n):
        pr = math.prod(o[2] for o in path)
        v = [sigma_v * o[0] for o in path]
        u = [s * o[1] for o in path]
        x = [0.0]
        for vt in v:
            x.append(rho * x[-1] + vt)
        r = [0.37 * x[t] + u[t] for t in range(n)]
        eb += pr * (_ols_slope(x[:-1], r) - 0.37)
        er += pr * (_ols_slope(x[:-1], x[1:]) - rho)
    return eb / er * (-(1 + 3 * rho) / T)


def _augmented(R, X):
    """Coefficients (c, b, g) of r_t on [1, x_{t-1}, x_t] by Gauss-Jordan on the normal equations, or None."""
    T = len(R)
    z, w = X[:-1], X[1:]
    cols = [[Fraction(1)] * T, z, w]
    A = [[sum(a * b for a, b in zip(ci, cj)) for cj in cols] + [sum(a * b for a, b in zip(ci, R))] for ci in cols]
    for col in range(3):
        piv = next((i for i in range(col, 3) if A[i][col] != 0), None)
        if piv is None:
            return None                           # x_t is an exact linear function of x_{t-1}
        A[col], A[piv] = A[piv], A[col]
        A[col] = [a / A[col][col] for a in A[col]]
        for i in range(3):
            if i != col and A[i][col] != 0:
                f = A[i][col]
                A[i] = [a - f * b for a, b in zip(A[i], A[col])]
    return A[0][3], A[1][3], A[2][3]


def predictive_regression(r, x):
    T = len(r)
    if T < 3 or len(x) != T + 1:
        return None
    R = [Fraction(a) for a in r]
    X = [Fraction(a) for a in x]
    z, w = X[:-1], X[1:]
    if max(z) == min(z):
        return None
    aug = _augmented(R, X)
    if aug is None:
        return None
    beta, rho, gamma = _ols_slope(z, R), _ols_slope(z, w), aug[2]
    return [float(beta), float(rho), float(gamma), float(beta + gamma * (1 + 3 * rho) / T)]


def covers(t):
    return t["call"] != "exact_slope_bias" or t["args"][2] <= 18


def check(ref):
    import random
    rng = random.Random(8)
    fails = []
    for _ in range(20):
        T = rng.randint(5, 80)
        x = [rng.gauss(0, 1)]
        for _ in range(T):
            x.append(0.8 * x[-1] + rng.gauss(0, 1))
        r = [0.1 * x[t] + rng.gauss(0, 1) for t in range(T)]
        bhat, rho, gam, _ = ref["predictive_regression"](r, x)
        _, b, _ = _augmented([Fraction(a) for a in r], [Fraction(a) for a in x])
        if not math.isclose(bhat, float(b) + gam * rho, rel_tol=1e-9, abs_tol=1e-12):
            fails.append("bhat should equal b + gammahat * rhohat (b: coefficient of x_{t-1} given x_t)")
    return fails
