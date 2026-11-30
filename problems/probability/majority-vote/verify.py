"""Independent oracle for majority-vote: Fourier inversion instead of a convolution DP.

The number of correct voters K has generating function G(z) = prod_i (1 - p_i + p_i z). Evaluate it at the
(n + 1)-th roots of unity w^t and invert:  P(K = k) = (1 / (n + 1)) sum_t w^(-k t) G(w^t).
Complex floating point, so a tolerance of 1e-8 relative / 1e-12 absolute is used for the comparison.
"""
import cmath


def _pmf(ps):
    n = len(ps)
    N = n + 1
    G = []
    for t in range(N):
        z = cmath.exp(2j * cmath.pi * t / N)
        v = 1 + 0j
        for p in ps:
            v *= (1 - p) + p * z
        G.append(v)
    return [max(0.0, (sum(G[t] * cmath.exp(-2j * cmath.pi * k * t / N) for t in range(N)) / N).real) for k in range(N)]


def prob_majority_correct(ps):
    pmf = _pmf(ps)
    return sum(pmf[len(ps) // 2 + 1:])


def prob_exactly(ps, k):
    if k < 0 or k > len(ps):
        return 0.0
    return _pmf(ps)[k]


TOLERANCE = {"rtol": 1e-8, "atol": 1e-12}
