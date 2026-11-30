"""Independent oracle for risk-contributions.

- The variance w' S w is computed exactly in fractions.Fraction (floats are exact binary fractions), and the
  volatility as a 40-digit decimal square root; the "no risk" rule is applied to the exact variance.
- The marginal contributions are not taken from the formula S w / sigma: they are the derivative of the
  volatility computed by the complex step, Im sigma(w + i h e_k) / h with h = 1e-30, which is exact to rounding
  for an analytic function and involves no subtraction.
- Incremental risks recompute the exact variance with one weight removed.

check(ref) tests Euler's theorem (components add up to the volatility, percents to 1), positive homogeneity
(scaling the weights by c > 0 scales vol and components by c and leaves marginal and percent unchanged) and the
sign flip of marginal contributions under w -> -w."""
import cmath
import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40


def _exact_var(w, cov):
    W = [F(x) for x in w]
    C = [[F(x) for x in row] for row in cov]
    n = len(W)
    return sum(W[i] * C[i][j] * W[j] for i in range(n) for j in range(n))


def _sqrt(q):
    return float((Decimal(q.numerator) / Decimal(q.denominator)).sqrt()) if q > 0 else 0.0


def _complex_vol(w, cov, k, h):
    n = len(w)
    z = [complex(w[i], h if i == k else 0.0) for i in range(n)]
    q = sum(z[i] * cov[i][j] * z[j] for i in range(n) for j in range(n))
    return cmath.sqrt(q)


def risk_contributions(weights, cov):
    n = len(weights)
    var = _exact_var(weights, cov)
    bound = F(sum(abs(weights[i]) * math.sqrt(cov[i][i]) for i in range(n))) ** 2   # (sum |w_i| s_i)^2
    if var <= F(1e-14) * bound:
        return None
    vol = _sqrt(var)
    h = 1e-30
    marginal = [_complex_vol(weights, cov, k, h).imag / h for k in range(n)]
    component = [weights[k] * marginal[k] for k in range(n)]
    percent = [c / vol for c in component]
    return {"vol": vol, "marginal": marginal, "component": component, "percent": percent}


def incremental_risk(weights, cov):
    vol = _sqrt(_exact_var(weights, cov))
    out = []
    for i in range(len(weights)):
        w = list(weights)
        w[i] = 0
        out.append(vol - _sqrt(_exact_var(w, cov)))
    return out


def check(ref):
    rng = random.Random(3)
    fails = []
    for trial in range(40):
        n = rng.randint(1, 9)
        A = [[rng.gauss(0, 0.2) for _ in range(n)] for _ in range(n + 2)]
        cov = [[sum(A[k][i] * A[k][j] for k in range(n + 2)) for j in range(n)] for i in range(n)]
        w = [rng.uniform(-1, 1) for _ in range(n)]
        r = ref["risk_contributions"](w, cov)
        if r is None:
            fails.append(f"trial {trial}: None for a risky portfolio")
            continue
        if not math.isclose(sum(r["component"]), r["vol"], rel_tol=1e-11):
            fails.append(f"trial {trial}: components add up to {sum(r['component'])}, vol {r['vol']}")
        if not math.isclose(sum(r["percent"]), 1.0, rel_tol=1e-11):
            fails.append(f"trial {trial}: percents add up to {sum(r['percent'])}")
        c = rng.uniform(0.1, 10)
        s = ref["risk_contributions"]([c * x for x in w], cov)
        if not (math.isclose(s["vol"], c * r["vol"], rel_tol=1e-11)
                and all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12) for a, b in zip(s["percent"], r["percent"]))
                and all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12) for a, b in zip(s["marginal"], r["marginal"]))):
            fails.append(f"trial {trial}: scaling the weights by {c:.3f} is not positively homogeneous")
        m = ref["risk_contributions"]([-x for x in w], cov)
        if not all(math.isclose(a, -b, rel_tol=1e-9, abs_tol=1e-12) for a, b in zip(m["marginal"], r["marginal"])):
            fails.append(f"trial {trial}: marginals do not flip sign with the weights")
    return fails
