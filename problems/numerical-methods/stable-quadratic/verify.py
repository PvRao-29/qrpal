"""Independent oracle for stable-quadratic: the textbook formula (-b +- sqrt(b^2 - 4ac)) / 2a, which is only
unstable because of rounding, evaluated in 1200-digit decimal arithmetic. Under the stated bounds b^2 / |ac| is at
most about 1e900, so 1200 digits leave every root with hundreds of correct digits; the discriminant is formed
exactly from the binary values of the inputs."""
from decimal import Decimal as D, Context, localcontext

CTX = Context(prec=1200, Emin=-10**6, Emax=10**6)


def quadratic_roots(a, b, c):
    with localcontext(CTX):
        A, B, C = D(a), D(b), D(c)
        if A == 0:
            return None if B == 0 else [float(-C / B)]
        disc = B * B - 4 * A * C
        if disc < 0:
            return []
        r = disc.sqrt()
        roots = [(-B - r) / (2 * A), (-B + r) / (2 * A)]
        return sorted(float(x) for x in roots)


def check(ref):
    """The roots of the reflected polynomial c x^2 + b x + a are the reciprocals; scaling a, b, c by a power of
    two changes nothing."""
    import random
    rng = random.Random(8)
    fails = []
    for _ in range(300):
        a, b, c = (rng.uniform(-1, 1) * 10 ** rng.randint(-40, 40) for _ in range(3))
        r = ref["quadratic_roots"](a, b, c)
        s = ref["quadratic_roots"](a * 2.0 ** 300, b * 2.0 ** 300, c * 2.0 ** 300)
        if r != s:
            fails.append(f"scaling changed the roots of {(a, b, c)}: {r} vs {s}")
            break
        rr = ref["quadratic_roots"](c, b, a)
        if len(r) == 2 and len(rr) == 2:
            inv = sorted(1 / x for x in r)
            if any(abs(x - y) > 1e-13 * abs(y) for x, y in zip(inv, rr)):
                fails.append(f"reciprocal roots disagree for {(a, b, c)}: {inv} vs {rr}")
                break
    return fails
