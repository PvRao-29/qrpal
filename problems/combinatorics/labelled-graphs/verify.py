"""Independent oracle for labelled graphs.

- n <= 6: every graph on n labelled vertices is listed (all edge subsets) and its components found by union-find;
  this gives the connected count, the counts by number of components, the forests (edge count = n - components) and,
  weighted by p^edges (1 - p)^(non-edges) in exact rationals, the probability of being connected.
- Larger n, counts: power series with exact rational coefficients, no vertex-1 recursion. With
  H(x) = G(x) - 1 = sum_{m>=1} 2^C(m,2) x^m / m!, the connected series is log(1 + H) = sum_k (-1)^(k+1) H^k / k,
  truncated at x^n (H^k starts at x^k). Graphs with k components: n! [x^n] C(x)^k / k!. Forests:
  exp(T) = sum_k T^k / k! with T(x) = sum m^(m-2) x^m / m!. Up to n = 60 for log and powers, n = 80 for forests.
- prob_connected, 7 <= n <= 10: the connected graphs counted by number of edges (bivariate counts from the series
  log(1 + H(x, y)) with (1 + y)^C(m,2) in place of 2^C(m,2), exact integer polynomials in y), then
  sum_e c(n, e) p^e (1 - p)^(C(n,2) - e) in exact rationals. Larger n: the conditioning recursion evaluated in
  50-digit decimal arithmetic, which checks that the float reference keeps its accuracy.
"""
import itertools
import math
from decimal import Decimal, localcontext, Context
from fractions import Fraction


def _all_graphs(n):
    pairs = list(itertools.combinations(range(n), 2))
    out = []                                    # (edges, components)
    for mask in range(1 << len(pairs)):
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        comps, e = n, 0
        for i, (u, v) in enumerate(pairs):
            if mask >> i & 1:
                e += 1
                a, b = find(u), find(v)
                if a != b:
                    parent[a] = b
                    comps -= 1
        out.append((e, comps))
    return out


def _mul(a, b, n):
    out = [Fraction(0)] * (n + 1)
    for i, x in enumerate(a):
        if x:
            for j in range(n + 1 - i):
                if b[j]:
                    out[i + j] += x * b[j]
    return out


def _log1p(H, n):
    out = [Fraction(0)] * (n + 1)
    power = list(H)
    for k in range(1, n + 1):
        sign = 1 if k % 2 else -1
        for i in range(n + 1):
            out[i] += sign * power[i] / k
        power = _mul(power, H, n)
    return out


def _C(n):
    H = [Fraction(0)] + [Fraction(2 ** (m * (m - 1) // 2), math.factorial(m)) for m in range(1, n + 1)]
    return _log1p(H, n)


def connected_graphs(n):
    if n <= 6:
        return sum(1 for e, c in _all_graphs(n) if c == 1)
    return int(_C(n)[n] * math.factorial(n))


def graphs_with_components(n, k):
    if n <= 6:
        if n == 0:
            return 1 if k == 0 else 0
        return sum(1 for e, c in _all_graphs(n) if c == k)
    C = _C(n)
    power = [Fraction(1)] + [Fraction(0)] * n
    for _ in range(k):
        power = _mul(power, C, n)
    return int(power[n] * math.factorial(n) / math.factorial(k))


def labelled_forests(n):
    if n <= 6:
        return sum(1 for e, c in _all_graphs(n) if e == n - c)
    T = [Fraction(0)] + [Fraction(m ** (m - 2) if m >= 2 else 1, math.factorial(m)) for m in range(1, n + 1)]
    total = [Fraction(1)] + [Fraction(0)] * n
    power = [Fraction(1)] + [Fraction(0)] * n
    for k in range(1, n + 1):
        power = _mul(power, T, n)
        for i in range(n + 1):
            total[i] += power[i] / math.factorial(k)
    return int(total[n] * math.factorial(n))


def _bivariate_connected(n):
    """Integer polynomial in y: number of connected graphs on n vertices by number of edges."""
    def poly_pow_1py(e):
        return [math.comb(e, j) for j in range(e + 1)]

    def pmul(a, b):
        out = [Fraction(0)] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            if x:
                for j, y in enumerate(b):
                    out[i + j] += x * y
        return out

    def padd(a, b, s=1):
        out = [Fraction(0)] * max(len(a), len(b))
        for i, x in enumerate(a):
            out[i] += x
        for i, x in enumerate(b):
            out[i] += s * x
        return out
    H = [[Fraction(0)]] + [[Fraction(v, math.factorial(m)) for v in poly_pow_1py(m * (m - 1) // 2)]
                           for m in range(1, n + 1)]

    def smul(A, B):
        out = [[Fraction(0)] for _ in range(n + 1)]
        for i in range(n + 1):
            for j in range(n + 1 - i):
                if any(A[i]) and any(B[j]):
                    out[i + j] = padd(out[i + j], pmul(A[i], B[j]))
        return out
    logs = [[Fraction(0)] for _ in range(n + 1)]
    power = H
    for k in range(1, n + 1):
        sign = 1 if k % 2 else -1
        logs = [padd(logs[i], [x / k for x in power[i]], sign) for i in range(n + 1)]
        power = smul(power, H)
    return [int(x * math.factorial(n)) for x in logs[n]]


def prob_connected(n, p):
    P = Fraction(p)
    Q = 1 - P
    N = n * (n - 1) // 2
    if n <= 6:
        return float(sum(P ** e * Q ** (N - e) for e, c in _all_graphs(n) if c == 1))
    if n <= 10:
        cs = _bivariate_connected(n)
        return float(sum(c * P ** e * Q ** (N - e) for e, c in enumerate(cs) if c))
    with localcontext(Context(prec=50)):
        pd = Decimal(p)
        q = 1 - pd
        R = [Decimal(0)] * (n + 1)
        for s in range(1, n + 1):
            R[s] = 1 - sum((math.comb(s - 1, m - 1) * R[m] * q ** (m * (s - m)) for m in range(1, s)), Decimal(0))
        return float(R[n])


def covers(t):
    n = t["args"][0]
    if t["call"] in ("connected_graphs", "graphs_with_components"):
        return n <= 60
    return True
