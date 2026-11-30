"""Independent oracle for cvar-linear-programming: exhaustive vertex enumeration in exact arithmetic, no LP.

CVaR_beta(w) = (sum of the k = (1 - beta) S largest scenario losses, the last one counted fractionally) / k is
convex and piecewise linear in w: it is linear on every region of the simplex where the ordering of the losses
L_s(w) = -R_s.w does not change. Those regions are cut out by the hyperplanes L_s(w) = L_t(w) (s < t), and the
feasible set by w_i = 0 (and mean(w) = target with a target). A convex piecewise-linear function attains its
minimum over such a polytope at a vertex of the arrangement. So the oracle intersects every choice of n - 1 of
these hyperplanes with 1'w = 1, keeps the feasible intersection points, evaluates CVaR at each by sorting the
exact losses (fractions.Fraction; inputs read as the decimals they were written as), and returns the smallest
value. It asserts that every minimising vertex is the same point, i.e. that the optimal weights are unique, as
the problem guarantees for its tests.

The cost is C(S(S-1)/2 + n + 1, n - 1) small exact solves: fine for n <= 3 and S <= 25, or n = 4 and S <= 10.

check(ref) compares the reference with a fine grid over the simplex for random 3-asset problems: the reference's
CVaR must not exceed the best grid point, and portfolio_cvar must match the Rockafellar-Uryasev minimisation
over z on random portfolios."""
import itertools
import random
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _solve(M, b):
    n = len(M)
    G = [M[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next((r for r in range(col, n) if G[r][col] != 0), None)
        if piv is None:
            return None
        G[col], G[piv] = G[piv], G[col]
        inv = 1 / G[col][col]
        G[col] = [x * inv for x in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [G[i][n] for i in range(n)]


def _cvar(w, R, k):
    S = len(R)
    losses = sorted((-sum(r[i] * w[i] for i in range(len(w))) for r in R), reverse=True)
    full = min(k.numerator // k.denominator, S)
    total = sum(losses[:full])
    if full < S and k > full:
        total += (k - full) * losses[full]
    return total / k


def portfolio_cvar(weights, returns, beta):
    R = [[_q(v) for v in r] for r in returns]
    k = (1 - _q(beta)) * len(R)
    return float(_cvar([_q(v) for v in weights], R, k))


def _min(returns, beta, target):
    R = [[_q(v) for v in r] for r in returns]
    S, n = len(R), len(R[0])
    k = (1 - _q(beta)) * S
    mu = [sum(r[i] for r in R) / S for i in range(n)]
    if target is not None and _q(target) > max(mu):
        return None
    if n == 1:
        return {"cvar": float(_cvar([F(1)], R, k)), "weights": [1.0]}
    planes = set()
    for s, t in itertools.combinations(range(S), 2):
        a = tuple(R[t][i] - R[s][i] for i in range(n))          # L_s - L_t = (R_t - R_s).w
        if any(a):
            planes.add((a, F(0)))
    for i in range(n):
        planes.add((tuple(F(int(j == i)) for j in range(n)), F(0)))
    if target is not None:
        planes.add((tuple(mu), _q(target)))
    planes = sorted(planes)
    best, points = None, []
    for combo in itertools.combinations(planes, n - 1):
        M = [list(a) for a, _ in combo] + [[F(1)] * n]
        w = _solve(M, [rhs for _, rhs in combo] + [F(1)])
        if w is None or min(w) < 0:
            continue
        if target is not None and sum(m * x for m, x in zip(mu, w)) < _q(target):
            continue
        v = _cvar(w, R, k)
        if best is None or v < best:
            best, points = v, [w]
        elif v == best:
            points.append(w)
    assert all(p == points[0] for p in points), f"optimal weights not unique: {len(set(map(tuple, points)))} vertices"
    return {"cvar": float(best), "weights": [float(x) for x in points[0]]}


def min_cvar(returns, beta):
    return _min(returns, beta, None)


def min_cvar_target(returns, beta, target):
    return _min(returns, beta, target)


def check(ref):
    rng = random.Random(16)
    fails = []
    for trial in range(6):
        S = rng.randint(8, 20)
        R = [[round(rng.gauss(0.01, 0.05), 4), round(rng.gauss(0.005, 0.02), 4), round(rng.gauss(0.008, 0.035), 4)] for _ in range(S)]
        beta = rng.choice([0.8, 0.9, 0.95])
        got = ref["min_cvar"](R, beta)
        steps = 120
        best = min(ref["portfolio_cvar"]([a / steps, b / steps, 1 - (a + b) / steps], R, beta)
                   for a in range(steps + 1) for b in range(steps + 1 - a))
        if got["cvar"] > best + 1e-12:
            fails.append(f"trial {trial}: a grid point has lower CVaR ({best}) than the reference ({got['cvar']})")
        for _ in range(5):
            w = [rng.random() for _ in range(3)]
            w = [x / sum(w) for x in w]
            losses = [-sum(r[i] * w[i] for i in range(3)) for r in R]
            k = (1 - beta) * S
            ru = min(z + sum(max(l - z, 0.0) for l in losses) / k for z in losses)   # the minimum is at a loss
            if abs(ru - ref["portfolio_cvar"](w, R, beta)) > 1e-12:
                fails.append(f"trial {trial}: portfolio_cvar disagrees with the Rockafellar-Uryasev minimum over z")
                break
    return fails
