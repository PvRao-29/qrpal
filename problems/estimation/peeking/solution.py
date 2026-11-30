"""Type I error of a test repeated at interim looks, by numerical integration (no simulation).

Under the null the running sum S_k of n_k iid N(0, 1) observations is a Gaussian random walk: S_{k+1} = S_k + D with
D ~ N(0, n_{k+1} - n_k) independent of the past. At look k we reject if |S_k| >= b_k sqrt(n_k). Let f_k be the
(defective) density of S_k on the event "no rejection at looks 1..k", supported on (-B_k, B_k), B_k = b_k sqrt(n_k):
    f_1(x) = phi(x / sqrt(n_1)) / sqrt(n_1),
    f_{k+1}(y) = integral over (-B_k, B_k) of f_k(x) phi((y - x) / s) / s dx,  s = sqrt(n_{k+1} - n_k).
The probability of rejecting for the first time at look k + 1 is
    integral over (-B_k, B_k) of f_k(x) [Q((B_{k+1} - x) / s) + Q((B_{k+1} + x) / s)] dx,
and the Type I error is the sum of these first-crossing probabilities (plus 2 Q(b_1) at the first look), which keeps
small answers accurate (1 minus the probability of never rejecting would cancel).

Each integral is a Gauss-Legendre rule on (-B_k, B_k), and f_{k+1} is needed only at the next level's nodes, so a
look costs O(N^2) for N nodes. f_k is smooth (an analytic function times a truncation), which is what Gauss-Legendre
needs; N grows with the width of the region measured in steps of the walk.

Pocock: one constant c for K equally spaced looks; O'Brien-Fleming: b_k = C sqrt(K / k). The Type I error decreases
in the constant, so each is a one-dimensional root, found by a safeguarded secant (Illinois) iteration.

Time O(K N^2) per probability, N ~ 60-240.
"""
import math

_GL = {}


def _gauss_legendre(n):
    if n not in _GL:
        xs, ws = [], []
        for i in range(1, n + 1):
            x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
            for _ in range(100):
                p0, p1 = 1.0, x
                for k in range(2, n + 1):
                    p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
                dp = n * (x * p1 - p0) / (x * x - 1)
                dx = p1 / dp
                x -= dx
                if abs(dx) < 1e-16:
                    break
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1)
            xs.append(x)
            ws.append(2 / ((1 - x * x) * dp * dp))
        _GL[n] = (xs, ws)
    return _GL[n]


_R2PI = math.sqrt(2 * math.pi)


def _q(x):
    return 0.5 * math.erfc(x / math.sqrt(2))


def _nodes(B, s):
    """Gauss-Legendre nodes and weights on (-B, B), enough of them for a kernel of width s."""
    n = min(240, max(60, int(8 * B / s) + 40))
    xs, ws = _gauss_legendre(n)
    return [B * x for x in xs], [B * w for w in ws]


def crossing_probability(looks, bounds):
    n1 = looks[0]
    B = [b * math.sqrt(n) for b, n in zip(bounds, looks)]
    total = 2 * _q(bounds[0])
    if len(looks) == 1 or bounds[0] <= 0:
        return min(1.0, total)
    s1 = math.sqrt(n1)
    s_next = math.sqrt(looks[1] - looks[0])
    xs, ws = _nodes(B[0], min(s1, s_next))
    f = [math.exp(-0.5 * (x / s1) ** 2) / (s1 * _R2PI) for x in xs]
    for k in range(1, len(looks)):
        s = math.sqrt(looks[k] - looks[k - 1])
        Bk = B[k]
        total += math.fsum(w * fx * (_q((Bk - x) / s) + _q((Bk + x) / s)) for x, w, fx in zip(xs, ws, f))
        if k == len(looks) - 1 or Bk <= 0:
            break
        s_next = math.sqrt(looks[k + 1] - looks[k])
        ys, vs = _nodes(Bk, min(s, s_next))
        wf = [w * fx for w, fx in zip(ws, f)]
        f = [math.fsum(a * math.exp(-0.5 * ((y - x) / s) ** 2) for a, x in zip(wf, xs)) / (s * _R2PI) for y in ys]
        xs, ws = ys, vs
    return min(1.0, total)


def peeking_type1(looks, c):
    return crossing_probability(looks, [c] * len(looks))


def _solve(g, alpha, lo, hi):
    """root of g(c) = alpha for a decreasing g, by the Illinois (regula falsi) method."""
    flo, fhi = g(lo) - alpha, g(hi) - alpha
    side = 0
    for _ in range(100):
        c = (lo * fhi - hi * flo) / (fhi - flo)
        fc = g(c) - alpha
        if abs(fc) <= 1e-15 * alpha or hi - lo < 1e-14:
            return c
        if (fc > 0) == (flo > 0):
            lo, flo = c, fc
            if side == -1:
                fhi /= 2
            side = -1
        else:
            hi, fhi = c, fc
            if side == 1:
                flo /= 2
            side = 1
    return c


def pocock_constant(K, alpha):
    looks = list(range(1, K + 1))
    return _solve(lambda c: peeking_type1(looks, c), alpha, 0.5, 6.0)


def obrien_fleming_constant(K, alpha):
    looks = list(range(1, K + 1))
    return _solve(lambda C: crossing_probability(looks, [C * math.sqrt(K / k) for k in looks]), alpha, 0.5, 6.0)
