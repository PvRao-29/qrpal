"""Counting labelled graphs by their components: the exponential formula.

All graphs: g_n = 2^C(n,2) (each pair is an edge or not). A graph is a set of connected components on disjoint label
sets, so with exponential generating functions G(x) = sum g_n x^n/n! and C(x) for connected graphs, G = exp(C), i.e.
C = log G. Without power series: condition on the component that contains vertex 1. If it has m vertices, choose
its other m - 1 members (C(n-1, m-1) ways), make it connected (c_m), and put any graph on the rest (g_{n-m}):
    g_n = sum_{m=1}^{n} C(n-1, m-1) c_m g_{n-m}    =>    c_n = g_n - sum_{m=1}^{n-1} C(n-1, m-1) c_m g_{n-m}.

Exactly k components: the component of vertex 1 has m vertices, the rest has k - 1 components:
    a_k(n) = sum_m C(n-1, m-1) c_m a_{k-1}(n - m),     a_0(0) = 1.

Forests: components are trees, t_m = m^(m-2) (Cayley), so F = exp(T), and the same vertex-1 recursion gives
    f_n = sum_m C(n-1, m-1) m^(m-2) f_{n-m}.

Follow-up, G(n, p): each edge present independently with probability p. The vertex-1 argument with probabilities:
the component of vertex 1 is a given set S of size m iff S is internally connected and there is no edge between S and
the other n - m vertices, (1 - p)^{m (n - m)}. Summing over S,
    P_n = 1 - sum_{m=1}^{n-1} C(n-1, m-1) P_m (1 - p)^{m (n - m)}.
The subtracted terms are positive and the tests keep P_n above 1e-3, so the cancellation costs at most 3 digits.

Time O(n^2) big-integer operations (O(k n^2) for k components); space O(n).
"""
import math


def connected_graphs(n):
    g = [2 ** (m * (m - 1) // 2) for m in range(n + 1)]
    c = [0] * (n + 1)
    for m in range(1, n + 1):
        c[m] = g[m] - sum(math.comb(m - 1, j - 1) * c[j] * g[m - j] for j in range(1, m))
    return c[n]


def graphs_with_components(n, k):
    if n == 0:
        return 1 if k == 0 else 0
    g = [2 ** (m * (m - 1) // 2) for m in range(n + 1)]
    c = [0] * (n + 1)
    for m in range(1, n + 1):
        c[m] = g[m] - sum(math.comb(m - 1, j - 1) * c[j] * g[m - j] for j in range(1, m))
    a = [1] + [0] * n                       # zero components: only the empty graph
    for _ in range(k):
        b = [0] * (n + 1)
        for s in range(1, n + 1):
            b[s] = sum(math.comb(s - 1, m - 1) * c[m] * a[s - m] for m in range(1, s + 1))
        a = b
    return a[n]


def labelled_forests(n):
    f = [1] + [0] * n
    for s in range(1, n + 1):
        f[s] = sum(math.comb(s - 1, m - 1) * (m ** (m - 2) if m >= 2 else 1) * f[s - m] for m in range(1, s + 1))
    return f[n]


def prob_connected(n, p):
    q = 1.0 - p
    P = [0.0] * (n + 1)
    for s in range(1, n + 1):
        P[s] = 1.0 - math.fsum(math.comb(s - 1, m - 1) * P[m] * q ** (m * (s - m)) for m in range(1, s))
    return P[n]
