"""Independent oracle for the two-headed coin, in exact fractions.

- posterior: start from the prior and apply Bayes' rule one flip at a time (each head multiplies the double coin's
  weight by 1 and a fair coin's by 1/2, then renormalise);
- next flip: the ratio of marginal likelihoods P(heads + 1 heads in a row) / P(heads in a row), each the
  prior-weighted average over the two kinds of coin, instead of mixing the two coins' next-flip probabilities.
"""
from fractions import Fraction as F


def posterior_double_headed(n_coins, n_double, heads):
    q = F(n_double, n_coins)
    for _ in range(heads):
        q = q * 1 / (q * 1 + (1 - q) * F(1, 2))
    return float(q)


def _marginal(n_coins, n_double, k):
    return F(n_double, n_coins) + F(n_coins - n_double, n_coins) * F(1, 2) ** k


def prob_next_heads(n_coins, n_double, heads):
    return float(_marginal(n_coins, n_double, heads + 1) / _marginal(n_coins, n_double, heads))
