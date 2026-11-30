"""Independent oracle for log1p-expm1: 60-digit decimal arithmetic, taking each float at its exact binary value.

- log1p(x) = ln(1 + x) with Decimal.ln, where 1 + x is formed exactly (the context has room for every digit);
- expm1(x) = exp(x) - 1 with Decimal.exp, the subtraction done with 60 digits so nothing cancels away;
- compound(r, n) = (1 + r)^n - 1 as exp(n ln(1 + r)) - 1 in decimals.
No math.log1p, math.expm1 or the correction tricks of solution.py are used.
"""
from decimal import Decimal as D, Context, localcontext

CTX = Context(prec=60, Emin=-10**6, Emax=10**6)


def log1p(x):
    with localcontext(CTX):
        X = D(x)
        if abs(X) < D("1e-25"):            # 1 + x would lose x's digits even at 60 digits: use the series
            return float(X - X * X / 2 + X ** 3 / 3)
        return float((1 + X).ln())


def expm1(x):
    with localcontext(CTX):
        X = D(x)
        if abs(X) < D("1e-25"):
            return float(X + X * X / 2 + X ** 3 / 6)
        return float(X.exp() - 1)


def compound(r, n):
    with localcontext(CTX):
        g = D(n) * (D(1) + D(r)).ln()
        return float(g.exp() - 1)


def check(ref):
    """log1p and expm1 are inverse to each other, and both are odd-ish to first order: f(x)/x -> 1 as x -> 0."""
    import random
    rng = random.Random(9)
    fails = []
    for _ in range(300):
        x = rng.choice([1, -1]) * 10 ** rng.uniform(-300, 0)
        y = ref["log1p"](ref["expm1"](x))
        if abs(y - x) > 1e-12 * abs(x):
            fails.append(f"log1p(expm1({x!r})) = {y!r}")
            break
    return fails
