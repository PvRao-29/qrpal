"""Independent oracle for transfer entropy.

- transfer_entropy: the definition, sum over observed (y+, y-history, x-history) of
  p(y+, yk, xl) log2[ p(y+ | yk, xl) / p(y+ | yk) ], with every conditional probability an exact ratio of counts
  (fractions) and the logarithms in 40-digit decimals. The histories are built as strings of the window, not
  tuples, and the samples are listed by their end index. The reference combines four plug-in entropies instead.
- lead_lag: the difference of two such sums.
- gaussian_transfer_entropy: the stationary covariance as the series S = sum_j A^j Q (A')^j in 40-digit decimals
  (not a linear solve), the 3 x 3 covariance of (Y_{t+1}, Y_t, X_t) built from it, and the conditional mutual
  information from four Gaussian log-determinants:
      I(Y+; X | Y) = 1/2 log [ det S(Y+, Y) det S(Y, X) / (det S(Y) det S(Y+, Y, X)) ].
  No variance-ratio shortcut.

check() tests properties on the reference: TE >= 0; relabelling the symbols of either series leaves it unchanged;
a source that is a copy of the target's own past (x = y) transfers nothing; when y simply repeats x one step later
TE equals the plug-in conditional entropy H(Y+ | Y-history); and the Gaussian TE is 0 in a direction with no
coupling.
"""
import math
from collections import Counter
from decimal import Decimal as D, getcontext
from fractions import Fraction

getcontext().prec = 40
LN2 = D(2).ln()


def _dlog(fr):
    return (D(fr.numerator) / D(fr.denominator)).ln()


def transfer_entropy(x, y, k, l):
    n = len(y)
    m = max(k, l)
    if n - m < 1:
        return None
    rows = []
    for end in range(m, n):                     # end = t + 1, the index of the predicted value
        hy = ",".join(map(str, y[end - k:end]))
        hx = ",".join(map(str, x[end - l:end]))
        rows.append((y[end], hy, hx))
    N = len(rows)
    c3 = Counter(rows)
    c_yx = Counter((hy, hx) for _, hy, hx in rows)
    c_py = Counter((v, hy) for v, hy, _ in rows)
    c_y = Counter(hy for _, hy, _ in rows)
    tot = D(0)
    for (v, hy, hx), c in c3.items():
        ratio = Fraction(c, c_yx[(hy, hx)]) / Fraction(c_py[(v, hy)], c_y[hy])
        tot += D(c) / N * _dlog(ratio)
    return float(tot / LN2)


def lead_lag(x, y, k):
    a, b = transfer_entropy(x, y, k, k), transfer_entropy(y, x, k, k)
    return None if a is None or b is None else a - b


def _mat(A, B):
    return [[sum(A[i][r] * B[r][j] for r in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _det(M):
    if len(M) == 1:
        return M[0][0]
    if len(M) == 2:
        return M[0][0] * M[1][1] - M[0][1] * M[1][0]
    return sum((-1) ** j * M[0][j] * _det([row[:j] + row[j + 1:] for row in M[1:]]) for j in range(len(M)))


def _cmi(S3):
    """I(V0; V2 | V1) for a normal vector (V0, V1, V2) with covariance S3, in bits."""
    sub = lambda idx: [[S3[i][j] for j in idx] for i in idx]
    num = _det(sub([0, 1])) * _det(sub([1, 2]))
    den = _det(sub([1])) * _det(S3)
    return float((num / den).ln() / 2 / LN2)


def gaussian_transfer_entropy(A, Q):
    Ad = [[D(v) for v in r] for r in A]
    At = [[Ad[j][i] for j in range(2)] for i in range(2)]
    term = [[D(v) for v in r] for r in Q]
    S = [[D(0)] * 2 for _ in range(2)]
    for _ in range(5000):
        S = [[S[i][j] + term[i][j] for j in range(2)] for i in range(2)]
        term = _mat(_mat(Ad, term), At)
        if max(abs(v) for r in term for v in r) < D("1e-45"):
            break
    AS = _mat(Ad, S)                 # Cov(Z_{t+1}, Z_t) = A S
    sxx, sxy, syy = S[0][0], S[0][1], S[1][1]
    # (Y_{t+1}, Y_t, X_t)
    cy = AS[1]                       # Cov(Y_{t+1}, (X_t, Y_t))
    Sy = [[syy, cy[1], cy[0]], [cy[1], syy, sxy], [cy[0], sxy, sxx]]
    cx = AS[0]                       # Cov(X_{t+1}, (X_t, Y_t))
    Sx = [[sxx, cx[0], cx[1]], [cx[0], sxx, sxy], [cx[1], sxy, syy]]
    return [_cmi(Sy), _cmi(Sx)]


TOLERANCE = {"rtol": 1e-9, "atol": 1e-12}


def check(ref):
    import random
    rng = random.Random(19)
    fails = []
    te = ref["transfer_entropy"]
    for _ in range(40):
        n = rng.randint(5, 300)
        x = [rng.randrange(3) for _ in range(n)]
        y = [x[t - 1] if t and rng.random() < 0.5 else rng.randrange(2) for t in range(n)]
        k, l = rng.randint(1, 2), rng.randint(1, 2)
        v = te(x, y, k, l)
        if v is None or v < 0:
            fails.append(f"TE {v} is negative or missing")
            continue
        relx = [{0: 7, 1: -2, 2: 5}[s] for s in x]
        rely = [1 - s for s in y]
        if not math.isclose(te(relx, rely, k, l), v, rel_tol=1e-9, abs_tol=1e-12):
            fails.append("relabelling symbols changed TE")
        if abs(te(y, y, k, k)) > 1e-12:
            fails.append("a series transfers information to itself")
        yy = [0] + x[:-1]                           # y_{t+1} = x_t exactly
        rows = [(yy[e], tuple(yy[e - k:e])) for e in range(k, n)]
        N = len(rows)
        c2, c1 = Counter(rows), Counter(h for _, h in rows)
        hcond = -sum(c / N * math.log2(c / c1[h]) for (_, h), c in c2.items())
        if not math.isclose(te(x, yy, k, 1), hcond, rel_tol=1e-9, abs_tol=1e-12):
            fails.append("a perfect one-step lead does not transfer H(Y+ | Y-history)")
    g = ref["gaussian_transfer_entropy"]
    for _ in range(30):
        a, d = rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9)
        c = rng.uniform(-1, 1)
        r = g([[a, 0.0], [c, d]], [[1.0, 0.3], [0.3, 2.0]])
        if abs(r[1]) > 1e-15 or r[0] < 0:
            fails.append(f"Y does not drive X here, yet TE Y->X = {r[1]}")
    return fails
