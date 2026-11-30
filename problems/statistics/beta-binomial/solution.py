"""Beta prior, binomial data.

Prior density proportional to p^(a-1) (1-p)^(b-1); likelihood of k heads in n flips proportional to
p^k (1-p)^(n-k). The product is again a Beta: posterior = Beta(A, B) with A = a + k, B = b + n - k.

posterior_mean:        E[p | data] = A / (A + B) = (a + k) / (a + b + n).

prob_next_all_heads:   given p the next m flips are all heads with probability p^m, so the answer is
                       E[p^m | data] = B(A + m, B) / B(A, B) = prod_{i=0}^{m-1} (A + i) / (A + B + i).
                       (Equivalently exp of four lgamma terms; the product is exact and O(m).)

credible_mass_above:   for integer A, B the A-th smallest of N = A + B - 1 independent U(0,1) draws has the
                       Beta(A, B) distribution. It exceeds x exactly when fewer than A of the draws fall
                       below x, so  P(p > x | data) = P(Binomial(N, x) <= A - 1).

                       The terms are summed as logarithms: C(N, j) alone overflows a double for N > ~1030.

Time O(m) and O(A), space O(A).
"""
import math


def posterior_mean(a, b, k, n):
    return (a + k) / (a + b + n)


def prob_next_all_heads(a, b, k, n, m):
    A, B = a + k, b + n - k
    out = 1.0
    for i in range(m):
        out *= (A + i) / (A + B + i)
    return out


def credible_mass_above(a, b, k, n, x):
    A, B = a + k, b + n - k
    N = A + B - 1
    if x <= 0.0:
        return 1.0
    if x >= 1.0:
        return 0.0
    # Each term C(N, j) x^j (1 - x)^(N - j) as a logarithm, added with log-sum-exp. Directly, C(N, j) overflows a
    # double once N passes about 1030 (a strong prior), and x^j can underflow, though every term is below 1.
    lx, l1x, lgN = math.log(x), math.log1p(-x), math.lgamma(N + 1)
    logs = [lgN - math.lgamma(j + 1) - math.lgamma(N - j + 1) + j * lx + (N - j) * l1x for j in range(A)]
    m = max(logs)
    return min(1.0, math.exp(m) * sum(math.exp(v - m) for v in logs))
