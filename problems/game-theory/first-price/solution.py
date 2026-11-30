"""First-price auction with values F(v) = v^a on [0, 1] and a reserve r.

Let G(x) = F(x)^(n-1) = x^k, k = a (n - 1), the probability that every rival is below x. A bidder with value v who
bids as if their value were z earns (v - b(z)) G(z). At the equilibrium z = v is optimal, so
    d/dv [ b(v) G(v) ] = v g(v),   b(r) = r   (the marginal type bids the reserve),
giving b(v) G(v) = r G(r) + int_r^v x g(x) dx and, after integrating by parts,
    b(v) = v - int_r^v G(x) dx / G(v) = v - (v^(k+1) - r^(k+1)) / ((k + 1) v^k),
computed as v - (v - r (r/v)^k) / (k + 1) so that nothing underflows for tiny v.
With r = 0: b(v) = k v / (k + 1), e.g. (n - 1) v / n for uniform values.
The bid equals E[max(Y, r) | Y < v] for Y the highest rival value: what you would pay in a second-price auction,
conditional on winning.

Interim utility (envelope theorem): U(v) = (v - b(v)) G(v) = int_r^v G = (v^(k+1) - r^(k+1)) / (k + 1).

Revenue, first price: n int_r^1 b(v) G(v) f(v) dv with b G = (k v^(k+1) + r^(k+1)) / (k + 1) and f = a v^(a-1):
    R1 = n/(k+1) [ a k (1 - r^(an+1)) / (an + 1) + r^(k+1) (1 - r^a) ].
Revenue, second price, by virtual values phi(v) = v - (1 - F)/f:
    R2 = n int_r^1 phi(v) F^(n-1) f dv = n [ (a+1)(1 - r^(an+1)) / (an+1) - (1 - r^(k+1)) / (k+1) ].
Revenue equivalence says R1 = R2 (same allocation, same zero payoff for the lowest type).

Time and space O(1).
"""


def _k(n, a):
    return a * (n - 1)


def equilibrium_bid(v, n, a, reserve):
    r = reserve
    if v < r:
        return None
    k = _k(n, a)
    if v == 0:
        return 0.0
    return v - (v - r * (r / v) ** k) / (k + 1)          # v^(k+1)/v^k and r^(k+1)/v^k, without underflow


def interim_utility(v, n, a, reserve):
    r = reserve
    if v < r:
        return 0.0
    k = _k(n, a)
    return (v ** (k + 1) - r ** (k + 1)) / (k + 1)


def expected_revenue(n, a, reserve, auction):
    r, k = reserve, _k(n, a)
    if auction == "first":
        return n / (k + 1) * (a * k * (1 - r ** (a * n + 1)) / (a * n + 1) + r ** (k + 1) * (1 - r ** a))
    if auction == "second":
        return n * ((a + 1) * (1 - r ** (a * n + 1)) / (a * n + 1) - (1 - r ** (k + 1)) / (k + 1))
    raise ValueError(auction)
