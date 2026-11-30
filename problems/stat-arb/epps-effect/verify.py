"""Independent oracle for the Epps effect: decomposition by print lags instead of by latent steps.

For a sampling interval (t, t + k], let L1 be each asset's lag from t back to its last print (P(L1 >= m) = q^m) and
L2 its lag from t + k back to its last print, truncated at k (L2 < k means it printed inside the interval). The
shared latent steps number min(k - La2, k - Lb2) + min(La1, Lb1) when both printed inside, else 0, and the two lags
are independent (disjoint windows). So E = P(both print) E[min(La1, Lb1)] + sum_m (k - m) P(max(La2, Lb2) = m),
with P(max <= m) = (1 - qa^(m+1))(1 - qb^(m+1)), and E[min(La1, Lb1)] summed term by term as sum_{m>=1} P(min >= m)
until the terms vanish. All in 40-digit decimals. sampling_for scans k = 1, 2, ... keeping k F(k-1) - sum m dF(m).
check() simulates the print processes (seeded) and compares the average shared-step count, and the average
interval length of one asset (which must be k), with the reference.
"""
from decimal import Decimal as D, localcontext


def _d(x):
    return D(repr(float(x)))


def _emin(qa, qb):
    q, term, tot = qa * qb, qa * qb, D(0)
    while term > D(10) ** -45:
        tot += term
        term *= q
    return tot


def expected_overlap(pa, pb, k):
    return float(_exact_overlap(pa, pb, k))


def epps_correlation(rho, pa, pb, k):
    with localcontext() as c:
        c.prec = 40
        return float(_d(rho) * _exact_overlap(pa, pb, k) / k)


def _exact_overlap(pa, pb, k):
    with localcontext() as c:
        c.prec = 40
        qa, qb = 1 - _d(pa), 1 - _d(pb)
        F = lambda m: (1 - qa ** (m + 1)) * (1 - qb ** (m + 1)) if m >= 0 else D(0)
        body = sum((k - m) * (F(m) - F(m - 1)) for m in range(k))
        return F(k - 1) * _emin(qa, qb) + body


def sampling_for(pa, pb, frac):
    with localcontext() as c:
        c.prec = 40
        qa, qb = 1 - _d(pa), 1 - _d(pb)
        em, f = _emin(qa, qb), _d(frac)
        ma, mb = qa, qb                     # qa^(m+1), qb^(m+1) for the current m
        prev_F, weighted = D(0), D(0)       # F(m-1), sum_{m' < m} m' dF(m')
        for k in range(1, 10 ** 7):
            m = k - 1
            Fm = (1 - ma) * (1 - mb)
            weighted += m * (Fm - prev_F)
            prev_F = Fm
            ma *= qa
            mb *= qb
            e = Fm * em + k * Fm - weighted
            if e >= f * k:
                return k
        return None


def check(ref):
    import random
    rng = random.Random(81)
    fails = []
    for pa, pb, k in ((0.3, 0.1, 5), (0.5, 0.5, 1), (0.05, 0.2, 20), (0.8, 0.02, 3)):
        steps = 400000
        last_a = last_b = None
        A, B = [], []
        for u in range(steps):
            if rng.random() < pa:
                last_a = u
            if rng.random() < pb:
                last_b = u
            A.append(last_a)
            B.append(last_b)
        tot = tot_a = n = 0
        for t in range(2000, steps - k, k):
            a1, a2, b1, b2 = A[t], A[t + k], B[t], B[t + k]
            tot += max(0, min(a2, b2) - max(a1, b1))
            tot_a += a2 - a1
            n += 1
        want = ref["expected_overlap"](pa, pb, k)
        if abs(tot / n - want) > 0.03 * want + 0.01:
            fails.append(f"simulated overlap {tot / n} vs expected_overlap {want} at ({pa}, {pb}, {k})")
        if abs(tot_a / n - k) > 0.03 * k:
            fails.append(f"simulated interval length {tot_a / n} is not k = {k}")
    return fails
