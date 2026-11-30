"""Independent oracle for Dupire local volatility, in exact rational arithmetic.

No difference formulas: at every interior node the quadratic in K through the three neighbouring quotes (same
maturity) and the quadratic in T through the three neighbouring maturities (same strike) are found by solving
3x3 Vandermonde systems by Gaussian elimination over fractions.Fraction (inputs at their exact binary values), and
differentiated symbolically; the Dupire ratio is formed exactly, e^{...} never appears, and only the final square
root is taken in 40-digit decimals. check() tests the reference on a flat-vol surface built on a fine grid: the
local vol must be within 1e-3 of the implied vol everywhere."""
import math
from fractions import Fraction as Fr
from decimal import Decimal, localcontext, Context


def _quad(xs, ys):
    A = [[Fr(1), x, x * x, y] for x, y in zip(xs, ys)]
    for c in range(3):
        p = next(i for i in range(c, 3) if A[i][c] != 0)
        A[c], A[p] = A[p], A[c]
        for i in range(3):
            if i != c and A[i][c] != 0:
                f = A[i][c] / A[c][c]
                A[i] = [a - f * b for a, b in zip(A[i], A[c])]
    return [A[i][3] / A[i][i] for i in range(3)]


def local_vol_grid(strikes, maturities, prices, r, q):
    K = [Fr(k) for k in strikes]
    Tm = [Fr(t) for t in maturities]
    C = [[Fr(c) for c in row] for row in prices]
    r, q = Fr(r), Fr(q)
    out = []
    for j in range(1, len(Tm) - 1):
        row = []
        for i in range(1, len(K) - 1):
            a0, a1, a2 = _quad(K[i - 1:i + 2], C[j][i - 1:i + 2])
            CK, CKK = a1 + 2 * a2 * K[i], 2 * a2
            b0, b1, b2 = _quad(Tm[j - 1:j + 2], [C[j - 1][i], C[j][i], C[j + 1][i]])
            CT = b1 + 2 * b2 * Tm[j]
            num = CT + (r - q) * K[i] * CK + q * C[j][i]
            den = K[i] * K[i] * CKK / 2
            if den <= 0 or num < 0:
                row.append(None)
                continue
            v = num / den
            with localcontext(Context(prec=40)):
                row.append(float((Decimal(v.numerator) / Decimal(v.denominator)).sqrt()))
        out.append(row)
    return out


def check(ref):
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))

    def call(K, T):
        sd = 0.3 * math.sqrt(T)
        d1 = (math.log(100 / K) + 0.02 * T) / sd + sd / 2
        return 100 * math.exp(-0.01 * T) * N(d1) - K * math.exp(-0.03 * T) * N(d1 - sd)
    ks = [60 + i for i in range(81)]
    ts = [0.25 + 0.02 * j for j in range(40)]
    g = ref["local_vol_grid"](ks, ts, [[call(k, t) for k in ks] for t in ts], 0.03, 0.01)
    worst = max(abs(v - 0.3) for row in g for v in row)
    return [] if worst < 1e-3 else [f"flat 30% surface gives local vols up to {worst} away from 0.3"]
