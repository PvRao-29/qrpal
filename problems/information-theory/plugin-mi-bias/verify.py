"""Independent oracle for the plug-in bias problem, in 40-digit decimals.

Two methods, chosen by size:
- Small samples: enumerate every multinomial outcome (all ways to split n draws among the cells), weight it by
  n! / prod c! * prod p^c, and average the estimator computed on it: the plug-in entropy, the Miller-Madow
  estimate (with the number of symbols actually seen), or the plug-in mutual information of the r x c table. No use
  of linearity or of binomial marginals: this is the definition of the expectation.
- Large samples: the binomial marginal of each cell, its probabilities by the multiplicative recurrence in
  decimals (exact to 40 digits, no logarithms or lgamma), and E[K_hat] from (1 - p)^n in decimals.
miller_madow and mm_mutual_information evaluate the plug-in entropies in the form ln N - (1/N) sum c ln c.

check() tests properties on the reference: E[H_hat] <= H (Jensen), E[H_hat] increases towards H with n, a single
draw has entropy 0, n = 2 gives ln 2 (1 - sum p^2), the plug-in MI of an independent table is positive and close to
(r - 1)(c - 1) / (2n) for large n, and symmetry of the expected MI under transposing the table.
"""
import itertools
import math
from decimal import Decimal as D, getcontext

getcontext().prec = 40


def _compositions(n, k):
    """all tuples of k nonnegative ints summing to n"""
    for bars in itertools.combinations(range(n + k - 1), k - 1):
        prev, out = -1, []
        for b in bars:
            out.append(b - prev - 1)
            prev = b
        out.append(n + k - 1 - prev - 1)
        yield out


def _hd(counts):
    n = sum(counts)
    N = D(n)
    return N.ln() - sum(D(c) * D(c).ln() for c in counts if c > 0) / N


def _probs(w):
    W = [D(v) for v in w]
    tot = sum(W)
    return [v / tot for v in W]


def _enumerate(P, n, estimator):
    """E[estimator(counts)] over Multinomial(n, P), by listing every outcome."""
    fact = [math.factorial(i) for i in range(n + 1)]
    tot = D(0)
    for cs in _compositions(n, len(P)):
        if any(c > 0 and p == 0 for c, p in zip(cs, P)):
            continue
        coef = fact[n]
        for c in cs:
            coef //= fact[c]
        pr = D(coef)
        for c, p in zip(cs, P):
            if c:
                pr *= p ** c
        tot += pr * estimator(cs)
    return tot


def _n_outcomes(n, k):
    return math.comb(n + k - 1, k - 1)


def _e_xlogx(p, n):
    """E[(c/n) ln(c/n)], c ~ Binomial(n, p), binomial probabilities by the decimal recurrence."""
    if p == 0 or p == 1:
        return D(0)
    N = D(n)
    pr = (1 - p) ** n
    r = p / (1 - p)
    tot = D(0)
    for c in range(1, n + 1):
        pr = pr * (n - c + 1) / c * r
        x = D(c) / N
        tot += pr * x * x.ln()
    return tot


def expected_plugin_entropy(p, n):
    P = _probs(p)
    if _n_outcomes(n, len(P)) <= 20000:
        return float(_enumerate(P, n, _hd))
    return float(-sum(_e_xlogx(q, n) for q in P))


def miller_madow(counts):
    k = sum(1 for c in counts if c > 0)
    return float(_hd(counts) + D(k - 1) / (2 * sum(counts)))


def _mi_of(cs, r, c):
    rows = [sum(cs[i * c:(i + 1) * c]) for i in range(r)]
    cols = [sum(cs[i * c + j] for i in range(r)) for j in range(c)]
    return _hd(rows) + _hd(cols) - _hd(cs)


def expected_plugin_mi(joint, n):
    r, c = len(joint), len(joint[0])
    P = _probs([v for row in joint for v in row])
    if _n_outcomes(n, len(P)) <= 20000:
        return float(_enumerate(P, n, lambda cs: _mi_of(cs, r, c)))
    px = [sum(P[i * c:(i + 1) * c]) for i in range(r)]
    py = [sum(P[i * c + j] for i in range(r)) for j in range(c)]
    e = lambda ps: -sum(_e_xlogx(q, n) for q in ps)
    return float(e(px) + e(py) - e(P))


def expected_mm_entropy(p, n):
    P = _probs(p)
    if _n_outcomes(n, len(P)) <= 20000:
        mm = lambda cs: _hd(cs) + D(sum(1 for x in cs if x > 0) - 1) / (2 * n)
        return float(_enumerate(P, n, mm))
    ek = sum(1 - (1 - q) ** n for q in P if q > 0)
    return float(-sum(_e_xlogx(q, n) for q in P) + (ek - 1) / (2 * n))


def mm_mutual_information(table):
    r, c = len(table), len(table[0])
    cs = [v for row in table for v in row]
    rows = [sum(cs[i * c:(i + 1) * c]) for i in range(r)]
    cols = [sum(cs[i * c + j] for i in range(r)) for j in range(c)]
    k = lambda v: sum(1 for x in v if x > 0)
    n = sum(cs)
    return float(_mi_of(cs, r, c) + D((k(rows) - 1) + (k(cols) - 1) - (k(cs) - 1)) / (2 * n))


TOLERANCE = {"rtol": 1e-9, "atol": 1e-12}


def check(ref):
    import random
    rng = random.Random(13)
    fails = []
    eh, emi = ref["expected_plugin_entropy"], ref["expected_plugin_mi"]
    for _ in range(25):
        m = rng.randint(1, 8)
        p = [rng.random() for _ in range(m)]
        p = [v / sum(p) for v in p]
        H = -sum(v * math.log(v) for v in p if v > 0)
        prev = -1.0
        for n in (1, 2, 5, 20, 100):
            v = eh(p, n)
            if v > H + 1e-12:
                fails.append(f"E[H_hat] = {v} above H = {H}")
            if v < prev - 1e-12:
                fails.append("E[H_hat] decreased when n grew")
            prev = v
        if abs(eh(p, 1)) > 1e-15:
            fails.append("one draw has nonzero entropy")
        if not math.isclose(eh(p, 2), math.log(2) * (1 - sum(v * v for v in p)), rel_tol=1e-9, abs_tol=1e-15):
            fails.append("n = 2 is not ln 2 (1 - sum p^2)")
    for r, c in ((2, 2), (2, 3), (3, 4)):
        a, b = [rng.uniform(0.5, 1.5) for _ in range(r)], [rng.uniform(0.5, 1.5) for _ in range(c)]
        J = [[x * y for y in b] for x in a]
        v = emi(J, 4000)
        target = (r - 1) * (c - 1) / 8000
        if not (0 < v and abs(v / target - 1) < 0.05):
            fails.append(f"independent {r}x{c}: E[I_hat] = {v}, expected about {target}")
        Jt = [[J[i][j] for i in range(r)] for j in range(c)]
        if not math.isclose(emi(J, 30), emi(Jt, 30), rel_tol=1e-9):
            fails.append("expected MI not symmetric under transposition")
    return fails
