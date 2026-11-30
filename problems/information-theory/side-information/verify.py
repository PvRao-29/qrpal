"""Independent oracle for the value of side information, in 50-digit decimals.

- mutual_information_bits: H(X) + H(Y) - H(X, Y) from the normalised table (the reference sums p log(p / (px py))).
- side_info_gain: no use of the identity being taught. The best fully invested bets are found numerically, by
  water-filling (b_x = max(0, p_x / lambda) with lambda bisected so that the bets sum to 1), once for the marginal
  and once for every conditional p(. | y); the two doubling rates are computed from their definition and
  subtracted.
- misinformed_gain: the doubling rate of the believed bets by its definition, minus the numerically optimised
  no-signal rate.

check() tests properties on the reference: symmetry I(X;Y) = I(Y;X), zero for product tables, the data-processing
inequality (passing Y through a noisy channel never increases the gain), invariance of the gain to the odds, and
that betting the true conditionals attains the gain while any other belief does no better.
"""
import math
from decimal import Decimal as D, getcontext

getcontext().prec = 50
LN2 = D(2).ln()


def _table(joint):
    P = [[D(v) for v in r] for r in joint]
    tot = sum(sum(r) for r in P)
    P = [[v / tot for v in r] for r in P]
    px = [sum(r) for r in P]
    py = [sum(P[x][y] for x in range(len(P))) for y in range(len(P[0]))]
    return P, px, py


def _H(ps):
    return -sum(p * p.ln() for p in ps if p > 0) / LN2


def mutual_information_bits(joint):
    P, px, py = _table(joint)
    return float(_H(px) + _H(py) - _H([v for r in P for v in r]))


def _best_rate(p, O):
    """max over fully invested bets of sum p log2(b o), found by water-filling with a bisected multiplier."""
    lo, hi = D("1e-40"), D(10) ** 6
    for _ in range(300):
        mid = (lo * hi).sqrt()
        if sum(pi / mid for pi in p) > 1:
            lo = mid
        else:
            hi = mid
    lam = (lo + hi) / 2
    b = [pi / lam for pi in p]
    return sum(pi * (bi * oi).ln() for pi, bi, oi in zip(p, b, O) if pi > 0) / LN2


def side_info_gain(joint, odds):
    P, px, py = _table(joint)
    O = [D(o) for o in odds]
    with_y = sum(py[y] * _best_rate([P[x][y] / py[y] for x in range(len(px))], O)
                 for y in range(len(py)) if py[y] > 0)
    return float(with_y - _best_rate(px, O))


def misinformed_gain(joint, odds, belief):
    P, px, py = _table(joint)
    O = [D(o) for o in odds]
    w = D(0)
    for x in range(len(px)):
        for y in range(len(py)):
            if P[x][y] > 0:
                q = D(belief[y][x])
                if q <= 0:
                    return None
                w += P[x][y] * (q * O[x]).ln()
    return float(w / LN2 - _best_rate(px, O))


TOLERANCE = {"rtol": 1e-9, "atol": 1e-12}


def check(ref):
    import random
    rng = random.Random(21)
    fails = []
    mi, gain, mis = ref["mutual_information_bits"], ref["side_info_gain"], ref["misinformed_gain"]
    for _ in range(100):
        nx, ny = rng.randint(1, 5), rng.randint(1, 5)
        J = [[rng.choice([0, rng.random()]) + 0.001 * (x == y) for y in range(ny)] for x in range(nx)]
        if sum(map(sum, J)) == 0:
            J[0][0] = 1.0
        odds = [rng.uniform(1.1, 10) for _ in range(nx)]
        v = mi(J)
        Jt = [[J[x][y] for x in range(nx)] for y in range(ny)]
        if not math.isclose(v, mi(Jt), rel_tol=1e-9, abs_tol=1e-12):
            fails.append("I(X;Y) != I(Y;X)")
        if v < -1e-12:
            fails.append(f"negative mutual information {v}")
        a, b = [rng.random() for _ in range(nx)], [rng.random() for _ in range(ny)]
        if abs(mi([[ai * bj for bj in b] for ai in a])) > 1e-12:
            fails.append("independent table has nonzero information")
        g = gain(J, odds)
        if not math.isclose(g, gain(J, [o * rng.uniform(0.5, 3) for o in odds]), rel_tol=1e-9, abs_tol=1e-12):
            fails.append("side information gain depends on the odds")
        nz = rng.randint(1, 4)
        K = [[rng.random() for _ in range(nz)] for _ in range(ny)]
        K = [[k / sum(r) for k in r] for r in K]
        Jz = [[sum(J[x][y] * K[y][z] for y in range(ny)) for z in range(nz)] for x in range(nx)]
        if gain(Jz, odds) > g + 1e-12:
            fails.append("garbling the signal increased its value (data processing)")
        tot = sum(map(sum, J))
        cond = []
        for y in range(ny):
            col = sum(J[x][y] for x in range(nx))
            cond.append([J[x][y] / col if col > 0 else 1 / nx for x in range(nx)])
        if not math.isclose(mis(J, odds, cond), g, rel_tol=1e-9, abs_tol=1e-12):
            fails.append("betting the true conditionals does not attain the gain")
        other = [[c * rng.uniform(0.5, 1.5) + 0.01 for c in r] for r in cond]
        other = [[c / sum(r) for c in r] for r in other]
        m2 = mis(J, odds, other)
        if m2 is not None and m2 > g + 1e-12:
            fails.append("a wrong belief beat the true conditionals")
    return fails
