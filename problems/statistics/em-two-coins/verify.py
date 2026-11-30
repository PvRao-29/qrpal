"""Independent oracle for the two-coin EM: Bayes' rule with plain probabilities, no logarithms, in decimal
arithmetic with 50 significant digits and an exponent range wide enough that theta^5000 never underflows.
It shares no numerical trick with solution.py (which works in log space), so agreement checks both the
algebra of the E and M steps and the handling of extreme likelihood ratios."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=50, Emin=-10**8, Emax=10**8)


def _em(heads, flips, theta_a, theta_b, weight_a, iterations, fit_weight):
    with localcontext(CTX):
        a, b, w = Decimal(theta_a), Decimal(theta_b), Decimal(weight_a)
        wb = 1 - w
        for _ in range(iterations):
            ra, rb = [], []
            for h, n in zip(heads, flips):
                pa = w * a ** h * (1 - a) ** (n - h)
                pb = wb * b ** h * (1 - b) ** (n - h)
                ra.append(pa / (pa + pb))
                rb.append(pb / (pa + pb))          # not 1 - ra: in 50 digits that would round to 0 as well
            a = sum(r * h for r, h in zip(ra, heads)) / sum(r * n for r, n in zip(ra, flips))
            b = sum(r * h for r, h in zip(rb, heads)) / sum(r * n for r, n in zip(rb, flips))
            if fit_weight:
                w, wb = sum(ra) / len(ra), sum(rb) / len(rb)   # B's weight on its own, not 1 - w
        return float(a), float(b), float(w)


def em_two_coins(heads, flips, theta_a, theta_b, iterations):
    a, b, _ = _em(heads, flips, theta_a, theta_b, 0.5, iterations, False)
    return [a, b]


def em_two_coins_weighted(heads, flips, theta_a, theta_b, weight_a, iterations):
    return list(_em(heads, flips, theta_a, theta_b, weight_a, iterations, True))


def em_log_likelihood(heads, flips, theta_a, theta_b):
    with localcontext(CTX):
        a, b, total = Decimal(theta_a), Decimal(theta_b), Decimal(0)
        for h, n in zip(heads, flips):
            c = Decimal(math.comb(n, h))
            total += (c * (a ** h * (1 - a) ** (n - h) + b ** h * (1 - b) ** (n - h)) / 2).ln()
        return float(total)


def check(ref):
    """Invariants of EM on the reference: the observed log-likelihood never decreases, and swapping the coins'
    starting values swaps the answers."""
    import random
    rng = random.Random(3)
    fails = []
    for trial in range(20):
        n = [rng.randint(5, 3000) for _ in range(rng.randint(2, 12))]
        h = [rng.randint(0, k) for k in n]
        a, b = rng.uniform(0.05, 0.95), rng.uniform(0.05, 0.95)
        prev = ref["em_log_likelihood"](h, n, a, b)
        for it in range(1, 6):
            x, y = ref["em_two_coins"](h, n, a, b, it)
            cur = ref["em_log_likelihood"](h, n, x, y)
            if cur < prev - 1e-7 * abs(prev):
                fails.append(f"log-likelihood fell at iteration {it} (trial {trial}): {prev} -> {cur}")
                break
            prev = cur
        x, y = ref["em_two_coins"](h, n, a, b, 3)
        y2, x2 = ref["em_two_coins"](h, n, b, a, 3)
        if not (math.isclose(x, x2, rel_tol=1e-9, abs_tol=1e-12) and math.isclose(y, y2, rel_tol=1e-9, abs_tol=1e-12)):
            fails.append(f"swapping the starting values does not swap the answers (trial {trial})")
    return fails
