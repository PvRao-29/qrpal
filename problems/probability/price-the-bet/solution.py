"""Pricing a bet on a binomial tail.

The fair (risk-neutral, zero-edge) price of a bet is its expected payoff:

    fair_price = payout * P(X >= k),   X ~ Binomial(n, p),   P(X >= k) = sum_{i=k}^{n} C(n, i) p^i (1-p)^(n-i)

Normal approximation with continuity correction: X is roughly Normal(np, np(1-p)), and the integer event
{X >= k} is the real interval [k - 1/2, infinity):

    P(X >= k) ~ 1 - Phi(z),   z = (k - 0.5 - n p) / sqrt(n p (1 - p)),   1 - Phi(z) = erfc(z / sqrt(2)) / 2

Time O(n - k) big-number terms for the exact price, O(1) for the approximation. Space O(1).
"""
import math


def binomial_tail(n: int, k: int, p: float) -> float:
    if k <= 0:
        return 1.0
    if k > n:
        return 0.0
    return math.fsum(math.comb(n, i) * p ** i * (1.0 - p) ** (n - i) for i in range(k, n + 1))


def fair_price(n: int, k: int, payout: float, p: float) -> float:
    return payout * binomial_tail(n, k, p)


def normal_approx_price(n: int, k: int, payout: float, p: float) -> float:
    z = (k - 0.5 - n * p) / math.sqrt(n * p * (1.0 - p))
    return payout * 0.5 * math.erfc(z / math.sqrt(2.0))
