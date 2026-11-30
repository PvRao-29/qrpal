"""Independent oracle for put-call parity, in 40-digit decimals.

parity_gap: the cost today of the conversion portfolio (long call, short put, short e^{-qT} shares, long K bonds),
priced leg by leg. implied_forward: bisection on F for the condition that a forward contract struck at F, priced as
e^{-rT}(F - K), equals call - put. parity_trade: a search over every portfolio with calls and puts in {-1, 0, 1},
shares in {-e^{-qT}, 0, e^{-qT}} and bonds in {-K, 0, K}; a portfolio is riskless if its payoff is zero at
S_T in {0, K/2, K, 2K, 3K} (it is piecewise linear with one kink, at K), and among riskless portfolios that hold
options the one collecting the most cash today (buying at the ask, selling at the bid) is returned if it collects
strictly more than zero. No parity formula is used."""
from decimal import Decimal, localcontext, Context

CTX = Context(prec=40)


def parity_gap(S, K, T, r, q, call, put):
    with localcontext(CTX):
        S, K, T, r, q, c, p = map(Decimal, (S, K, T, r, q, call, put))
        legs = [(+1, c), (-1, p), (-(-q * T).exp(), S), (K, (-r * T).exp())]    # (quantity, unit price)
        return float(sum(n * px for n, px in legs))


def implied_forward(K, T, r, call, put):
    with localcontext(CTX):
        K, T, r, c, p = map(Decimal, (K, T, r, call, put))
        target = c - p
        lo, hi = Decimal(-10) ** 9, Decimal(10) ** 9
        for _ in range(200):
            mid = (lo + hi) / 2
            if (-r * T).exp() * (mid - K) < target:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def parity_trade(S, K, T, r, q, call_bid, call_ask, put_bid, put_ask):
    with localcontext(CTX):
        S, K, T, r, q = map(Decimal, (S, K, T, r, q))
        cb, ca, pb, pa = map(Decimal, (call_bid, call_ask, put_bid, put_ask))
        e = (-q * T).exp()
        bond = (-r * T).exp()
        best = None
        for nc in (-1, 0, 1):
            for np_ in (-1, 0, 1):
                if nc == 0 and np_ == 0:
                    continue
                for ns in (-1, 0, 1):
                    for nb in (-1, 0, 1):
                        pay = [nc * max(x - K, 0) + np_ * max(K - x, 0) + ns * x + nb * K
                               for x in (Decimal(0), K / 2, K, 2 * K, 3 * K)]
                        if any(abs(v) > Decimal("1e-25") * (1 + K) for v in pay):
                            continue
                        cash = -(ca if nc > 0 else cb) * nc - (pa if np_ > 0 else pb) * np_ - ns * e * S - nb * K * bond
                        if cash > 0 and (best is None or cash > best[-1]):
                            best = [nc, np_, ns * e, nb * K, cash]
        if best is None:
            return None
        return [best[0], best[1], float(best[2]), float(best[3]), float(best[4])]
