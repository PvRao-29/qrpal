"""Independent oracle for one-step binomial pricing, in 40-digit decimals.

No risk-neutral probability formula. one_step_price: the 2x2 replication system
[uS, e^{r dt}; dS, e^{r dt}] [shares, cash] = [V_u, V_d] is solved by Cramer's rule. risk_neutral_prob: the price of
the up-state Arrow security (pays 1 if up, 0 if down), found by the same replication, times e^{r dt}; arbitrage is
detected as an Arrow security with a non-positive price (some state is free). two_step_price: every one of the
four paths is enumerated with its Arrow-security price; for an American option the value is the maximum over all
2^3 exercise policies (exercise or not at the root, at the up node, at the down node) of the policy's value, i.e.
the optimal stopping problem is solved by brute force, not by backward induction."""
from decimal import Decimal, localcontext, Context

CTX = Context(prec=40)


def _arrow(u, d, g):
    """Prices of the up and down Arrow securities over one step, by replication."""
    det = u * g - d * g                       # determinant of [[u, g], [d, g]] with S = 1
    up = (g * 1 - g * 0) / det * 1 + (u * 0 - d * 1) / det        # shares + cash for payoff (1, 0)
    down = (g * 0 - g * 1) / det * 1 + (u * 1 - d * 0) / det      # payoff (0, 1)
    return up, down


def _pay(x, K, kind):
    return max(x - K, Decimal(0)) if kind == "call" else max(K - x, Decimal(0))


def risk_neutral_prob(u, d, r, dt):
    with localcontext(CTX):
        u, d, g = Decimal(u), Decimal(d), (Decimal(r) * Decimal(dt)).exp()
        up, down = _arrow(u, d, g)
        if up <= 0 or down <= 0:
            return None
        return float(up * g)


def one_step_price(S, K, u, d, r, dt, kind):
    with localcontext(CTX):
        S, K, u, d, g = Decimal(S), Decimal(K), Decimal(u), Decimal(d), (Decimal(r) * Decimal(dt)).exp()
        up, down = _arrow(u, d, g)
        if up <= 0 or down <= 0:
            return None
        vu, vd = _pay(u * S, K, kind), _pay(d * S, K, kind)
        det = u * S * g - d * S * g
        shares = (vu * g - vd * g) / det
        cash = (u * S * vd - d * S * vu) / det
        return [float(shares * S + cash), float(shares), float(cash)]


def two_step_price(S, K, u, d, r, dt, kind, american):
    with localcontext(CTX):
        S, K, u, d, g = Decimal(S), Decimal(K), Decimal(u), Decimal(d), (Decimal(r) * Decimal(dt)).exp()
        up, down = _arrow(u, d, g)
        if up <= 0 or down <= 0:
            return None
        best = None
        policies = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)] if american else [(0, 0, 0)]
        for ex0, exu, exd in policies:
            if ex0:
                v = _pay(S, K, kind)
            else:
                v = Decimal(0)
                for m1, a1 in (("u", up), ("d", down)):
                    s1 = S * (u if m1 == "u" else d)
                    if (exu if m1 == "u" else exd):
                        v += a1 * _pay(s1, K, kind)
                        continue
                    for m2, a2 in (("u", up), ("d", down)):
                        v += a1 * a2 * _pay(s1 * (u if m2 == "u" else d), K, kind)
            best = v if best is None or v > best else best
        return float(best)
