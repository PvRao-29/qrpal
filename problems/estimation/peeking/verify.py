"""Independent oracle for the repeated-looks problem: a different recursion, coordinates and quadrature.

The reference propagates the density of the running SUM with Gauss-Legendre rules and adds up first-crossing
probabilities. This oracle propagates the density of the standardised statistic Z_k = S_k / sqrt(n_k) on the fixed
continuation interval (-b_k, b_k), with the transition Z_{k+1} | Z_k = z ~ N(sqrt(n_k / n_{k+1}) z, (n_{k+1} - n_k) / n_{k+1}),
on a uniform grid with Simpson's rule (M = 1200 intervals), and returns 1 minus the probability of never rejecting
(no first-crossing sums; the tested answers are at least 1e-4, so the subtraction costs nothing at rtol 1e-6).
The constants are found by bisection on the oracle's own probability. Constants for more than 5 looks are skipped
(covers): forty O(K M^2) recursions are slow in pure Python.

check() pins the reference to published values (repeated testing at 1.96, Pocock and O'Brien-Fleming constants
for 2 to 5 looks at alpha = 0.05), rounded as they are usually printed, and tests that adding looks never lowers
the Type I error."""
import math

M = 1200
TOLERANCE = {"rtol": 2e-6, "atol": 1e-12}


def covers(test):
    if test["call"] in ("pocock_constant", "obrien_fleming_constant"):
        return test["args"][0] <= 5
    return True


def _upper(x):
    return 0.5 * math.erfc(x / math.sqrt(2))


def crossing_probability(looks, bounds):
    if bounds[0] <= 0:
        return 1.0
    b = bounds[0]
    h = 2 * b / M
    zs = [-b + i * h for i in range(M + 1)]
    wt = [(1 if i in (0, M) else (4 if i % 2 else 2)) * h / 3 for i in range(M + 1)]
    f = [math.exp(-0.5 * z * z) / math.sqrt(2 * math.pi) for z in zs]
    for k in range(1, len(looks)):
        if bounds[k] <= 0:
            return 1.0
        r = math.sqrt(looks[k - 1] / looks[k])
        sd = math.sqrt((looks[k] - looks[k - 1]) / looks[k])
        bn = bounds[k]
        hn = 2 * bn / M
        ys = [-bn + i * hn for i in range(M + 1)]
        wn = [(1 if i in (0, M) else (4 if i % 2 else 2)) * hn / 3 for i in range(M + 1)]
        a = [w * fz for w, fz in zip(wt, f)]
        mz = [r * z for z in zs]
        c = 1 / (sd * math.sqrt(2 * math.pi))
        f = [c * math.fsum(ai * math.exp(-0.5 * ((y - m) / sd) ** 2) for ai, m in zip(a, mz)) for y in ys]
        zs, wt = ys, wn
    survive = math.fsum(w * fz for w, fz in zip(wt, f))
    return 1.0 - survive


def peeking_type1(looks, c):
    return crossing_probability(looks, [c] * len(looks))


def _bisect(g, alpha):
    lo, hi = 0.5, 6.0
    for _ in range(26):
        mid = 0.5 * (lo + hi)
        if g(mid) > alpha:
            lo = mid
        else:
            hi = mid
    # finish with two secant steps on the final bracket
    glo, ghi = g(lo) - alpha, g(hi) - alpha
    return lo - glo * (hi - lo) / (ghi - glo)


def pocock_constant(K, alpha):
    looks = list(range(1, K + 1))
    return _bisect(lambda c: peeking_type1(looks, c), alpha)


def obrien_fleming_constant(K, alpha):
    looks = list(range(1, K + 1))
    return _bisect(lambda C: crossing_probability(looks, [C * math.sqrt(K / k) for k in looks]), alpha)


def check(ref):
    fails = []
    published = [
        ("repeated testing at 1.96", lambda K: ref["peeking_type1"](list(range(1, K + 1)), 1.959964), [0.0831, 0.107, 0.126, 0.142], [4, 3, 3, 3]),
        ("Pocock", lambda K: ref["pocock_constant"](K, 0.05), [2.178, 2.289, 2.361, 2.413], [3] * 4),
        ("O'Brien-Fleming", lambda K: ref["obrien_fleming_constant"](K, 0.05), [1.977, 2.004, 2.024, 2.040], [3] * 4),
    ]
    for name, f, vals, digits in published:
        for K, v, d in zip((2, 3, 4, 5), vals, digits):
            got = f(K)
            if round(got, d) != v:
                fails.append(f"{name}, K = {K}: reference {got}, published {v}")
    prev = 0.0
    for K in range(1, 16):
        p = ref["peeking_type1"](list(range(1, K + 1)), 2.0)
        if p < prev - 1e-12:
            fails.append(f"adding a look lowered the Type I error at K = {K}")
        prev = p
    return fails
