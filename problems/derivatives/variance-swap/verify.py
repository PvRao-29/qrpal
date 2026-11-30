"""Independent oracle for the variance swap problems, in exact rational and 40-digit decimal arithmetic.

var_swap_strike: the strip is built as an explicit portfolio, one weight per traded option (puts and calls kept as
separate instruments, the K_* strike holding half a put and half a call), with strike widths taken from the
midpoints between neighbouring strikes (the ends extended by the full gap); the value is summed exactly in fractions
and only e^{rT} is evaluated in decimals. The correction term is evaluated in fractions.
var_swap_pnl: logs in decimals. check() tests the theory: a dense, wide strip of flat-vol prices gives sigma^2, the
answer is invariant to rescaling every price, strike and the forward by the same factor, and a downward skew raises
the fair variance above the ATM vol squared."""
import math
from fractions import Fraction as Fr
from decimal import Decimal, localcontext, Context

CTX = Context(prec=40)


def var_swap_strike(strikes, puts, calls, F, r, T):
    K = [Fr(k) for k in strikes]
    n = len(K)
    Fw = Fr(F)
    star = [k for k in K if k <= Fw][-1]
    mids = [K[0] - (K[1] - K[0]) / 2] + [(a + b) / 2 for a, b in zip(K, K[1:])] + [K[-1] + (K[-1] - K[-2]) / 2]
    port = []                                   # (weight, price)
    for i, k in enumerate(K):
        width = mids[i + 1] - mids[i]
        w = 2 * width / (k * k)
        if k < star:
            port.append((w, Fr(puts[i])))
        elif k > star:
            port.append((w, Fr(calls[i])))
        else:
            port += [(w / 2, Fr(puts[i])), (w / 2, Fr(calls[i]))]
    value = sum(w * p for w, p in port)
    corr = (Fw / star - 1) ** 2
    with localcontext(CTX):
        g = (Decimal(r) * Decimal(T)).exp()
        dec = lambda f: Decimal(f.numerator) / Decimal(f.denominator)
        return float((g * dec(value) - dec(corr)) / Decimal(T))


def var_swap_pnl(path, k_var, vega_notional, periods_per_year):
    with localcontext(CTX):
        P = [Decimal(x) for x in path]
        m = len(P) - 1
        rv = Decimal(periods_per_year) / m * sum((P[j] / P[j - 1]).ln() ** 2 for j in range(1, m + 1))
        kv = Decimal(k_var)
        return float(Decimal(vega_notional) / (2 * kv.sqrt()) * (rv - kv))


def check(ref):
    fails = []
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))

    def strip(F, ks, T, r, volf):
        df = math.exp(-r * T)
        P, C = [], []
        for k in ks:
            sd = volf(k) * math.sqrt(T)
            d1 = (math.log(F / k) + sd * sd / 2) / sd
            C.append(df * (F * N(d1) - k * N(d1 - sd)))
            P.append(df * (k * N(-(d1 - sd)) - F * N(-d1)))
        return P, C
    ks = [10 + 0.25 * i for i in range(1600)]
    P, C = strip(103.7, ks, 0.5, 0.03, lambda k: 0.3)
    v = ref["var_swap_strike"](ks, P, C, 103.7, 0.03, 0.5)
    if abs(v - 0.09) > 1e-4:
        fails.append(f"flat 30% strip gives {v}, not 0.09")
    lam = 3.0
    v2 = ref["var_swap_strike"]([k * lam for k in ks], [p * lam for p in P], [c * lam for c in C], 103.7 * lam, 0.03, 0.5)
    if abs(v2 - v) > 1e-9:
        fails.append("not invariant to rescaling prices and strikes")
    P, C = strip(100, ks, 0.5, 0.0, lambda k: max(0.05, 0.3 - 0.3 * math.log(k / 100)))
    if ref["var_swap_strike"](ks, P, C, 100, 0.0, 0.5) <= 0.09:
        fails.append("downward skew does not raise the fair variance above ATM vol squared")
    return fails
