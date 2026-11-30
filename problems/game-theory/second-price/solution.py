"""Second-price auction with Uniform(0, 1) values.

Part 1. Let Y be the highest of the n - 1 rival values, P(Y <= y) = y^(n-1). Bidding b (clip B = min(b, 1)) wins
when Y < B and pays Y:
    u = int_0^B (v - y) d(y^(n-1)) = v B^(n-1) - (n-1)/n B^n.
Maximised at B = v: over-bidding only adds wins at a price above v, under-bidding only loses wins at a price below v.

Part 2. By the revenue formula with virtual values (expected payment = expected virtual value of the winner),
phi(v) = v - (1 - F(v))/f(v) = 2v - 1, and the winner is the highest value when it is at least r:
    E[R] = n int_r^1 (2v - 1) v^(n-1) dv = 2n (1 - r^(n+1))/(n+1) - (1 - r^n).
Check: r = 0 gives (n-1)/(n+1) = E[second-highest].

Follow-up. Seller payoff E[R] + v0 r^n has derivative n r^(n-1) (v0 - (2r - 1)), zero where the virtual value of the
reserve equals the seller's value: r* = (1 + v0)/2, for every n (for n = 1 the same).

Time O(1) (powers), space O(1).
"""


def bidder_utility(value, bid, n):
    B = min(max(bid, 0.0), 1.0)
    return value * B ** (n - 1) - (n - 1) / n * B ** n


def expected_revenue(n, reserve):
    r = reserve
    return 2 * n * (1 - r ** (n + 1)) / (n + 1) - (1 - r ** n)


def optimal_reserve(n, seller_value):
    return (1 + seller_value) / 2
