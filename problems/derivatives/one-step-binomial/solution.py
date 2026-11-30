"""One-period binomial pricing.

Replicate the claim with Delta shares and B in the bond:
    Delta u S + B e^{r dt} = V_u,   Delta d S + B e^{r dt} = V_d
=>  Delta = (V_u - V_d) / ((u - d) S),   B = e^{-r dt} (u V_d - d V_u) / (u - d).
The price Delta S + B rearranges to e^{-r dt} (q V_u + (1 - q) V_d) with q = (e^{r dt} - d) / (u - d), the
probability that makes the stock grow like the bond. No-arbitrage requires 0 < q < 1, i.e. d < e^{r dt} < u:
otherwise the stock dominates the bond in both states (or the other way round).
Two steps: backward induction, with max(intrinsic, continuation) at the intermediate nodes for an American option.

Time and space O(1).
"""
import math


def risk_neutral_prob(u, d, r, dt):
    g = math.exp(r * dt)
    if not d < g < u:
        return None
    return (g - d) / (u - d)


def _payoff(x, K, kind):
    return max(x - K, 0.0) if kind == "call" else max(K - x, 0.0)


def one_step_price(S, K, u, d, r, dt, kind):
    if risk_neutral_prob(u, d, r, dt) is None:
        return None
    vu, vd = _payoff(u * S, K, kind), _payoff(d * S, K, kind)
    shares = (vu - vd) / ((u - d) * S)
    cash = math.exp(-r * dt) * (u * vd - d * vu) / (u - d)
    return [shares * S + cash, shares, cash]


def two_step_price(S, K, u, d, r, dt, kind, american):
    q = risk_neutral_prob(u, d, r, dt)
    if q is None:
        return None
    disc = math.exp(-r * dt)
    vals = [_payoff(S * u ** j * d ** (2 - j), K, kind) for j in range(3)]       # j up moves
    for step in (1, 0):
        vals = [disc * (q * vals[j + 1] + (1 - q) * vals[j]) for j in range(step + 1)]
        if american:
            vals = [max(v, _payoff(S * u ** j * d ** (step - j), K, kind)) for j, v in enumerate(vals)]
    return vals[0]
