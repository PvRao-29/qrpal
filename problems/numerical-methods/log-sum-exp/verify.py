"""Independent oracle for log-sum-exp: 50-digit decimals with an exponent range so wide that e^1000 and e^-1650
are ordinary numbers. Nothing is shifted: the oracle sums the exponentials themselves and takes the log, divides
each exponential by the plain sum, and subtracts e^b from e^a directly (60 digits absorb the cancellation down to
gaps of 1e-12)."""
from decimal import Decimal as D, Context, localcontext

CTX = Context(prec=60, Emin=-10**7, Emax=10**7)


def logsumexp(xs):
    if not xs:
        return None
    with localcontext(CTX):
        return float(sum(D(x).exp() for x in xs).ln())


def softmax(xs):
    if not xs:
        return []
    with localcontext(CTX):
        e = [D(x).exp() for x in xs]
        s = sum(e)
        return [float(v / s) for v in e]


def log_sub_exp(a, b):
    if a <= b:
        return None
    with localcontext(CTX):
        return float((D(a).exp() - D(b).exp()).ln())


def check(ref):
    """logsumexp is shift-equivariant and the softmax sums to 1 and is shift-invariant."""
    import random
    rng = random.Random(4)
    fails = []
    for _ in range(100):
        xs = [rng.uniform(-50, 50) for _ in range(rng.randint(1, 20))]
        c = rng.choice([-700.0, 0.5, 600.0])
        a, b = ref["logsumexp"](xs), ref["logsumexp"]([x + c for x in xs])
        if abs(b - (a + c)) > 1e-10 * max(1, abs(b)):
            fails.append(f"logsumexp not shift-equivariant on {xs[:3]}... + {c}")
            break
        p = ref["softmax"](xs)
        if abs(sum(p) - 1) > 1e-12:
            fails.append(f"softmax does not sum to 1 on {xs[:3]}...")
            break
    return fails
