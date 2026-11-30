"""Independent oracle for hierarchical-risk-parity, in exact arithmetic.

- Clustering compares correlations instead of distances (d is decreasing in rho), exactly: rho_ij is compared
  through sign(S_ij) S_ij^2 / (S_ii S_jj) in fractions.Fraction, so no square root is ever taken before the
  merge decisions are made. Cluster distances are recomputed from scratch at every step as the largest member
  correlation between the two clusters (no update formula), and the tie rule is applied to the exact values.
  The reported distance is sqrt((1 - rho)/2) evaluated in 40-digit decimals.
- Bisection is done iteratively with a work queue in exact fractions (inverse-variance weights, quadratic forms
  and the split fractions are all rational in the entries of S).

check(ref) verifies two characterisations that do not depend on the tie rule: the merge heights of single
linkage are the edge weights of a minimum spanning tree of the distance graph (Prim's algorithm, sorted), and
every cluster formed is a contiguous block of the returned order."""
import math
import random
from decimal import Decimal, getcontext
from fractions import Fraction as F

getcontext().prec = 40


def _q(x):
    return F(x)


def _rho_key(S, i, j):
    """A number that orders pairs like rho_ij does: sign(S_ij) S_ij^2 / (S_ii S_jj)."""
    v = S[i][j] * S[i][j] / (S[i][i] * S[j][j])
    return v if S[i][j] >= 0 else -v


def _dist(S, i, j):
    k = _rho_key(S, i, j)
    rho = (Decimal(abs(k.numerator)) / Decimal(k.denominator)).sqrt() * (1 if k >= 0 else -1)
    return float(max((1 - rho) / 2, Decimal(0)).sqrt())


def _cluster(cov):
    S = [[_q(v) for v in row] for row in cov]
    n = len(S)
    members = {i: [i] for i in range(n)}
    merges = []
    while len(members) > 1:
        labels = sorted(members)
        best = None
        for x in range(len(labels)):
            for y in range(x + 1, len(labels)):
                a, b = labels[x], labels[y]
                pairs = [(i, j) for i in members[a] for j in members[b]]
                i, j = max(pairs, key=lambda p: _rho_key(S, *p))
                key = (-_rho_key(S, i, j), a, b)
                if best is None or key < best[0]:
                    best = (key, (i, j))
        (_, a, b), (i, j) = best
        merges.append([a, b, _dist(S, i, j)])
        members[a] = members[a] + members.pop(b)
    return merges, members[0], S


def hierarchical_merges(cov):
    return _cluster(cov)[0]


def hrp_order(cov):
    return _cluster(cov)[1]


def hrp_weights(cov):
    _, order, S = _cluster(cov)
    w = {i: F(1) for i in order}
    queue = [order]
    while queue:
        items = queue.pop()
        if len(items) < 2:
            continue
        h = len(items) // 2
        halves = (items[:h], items[h:])
        V = []
        for part in halves:
            inv = [1 / S[i][i] for i in part]
            tot = sum(inv)
            u = [v / tot for v in inv]
            V.append(sum(u[a] * S[i][j] * u[b] for a, i in enumerate(part) for b, j in enumerate(part)))
        frac = (V[1] / (V[0] + V[1]), V[0] / (V[0] + V[1]))
        for part, f in zip(halves, frac):
            for i in part:
                w[i] *= f
            queue.append(part)
    return [float(w[i]) for i in range(len(cov))]


def _mst_weights(cov):
    n = len(cov)
    s = [math.sqrt(cov[i][i]) for i in range(n)]
    d = [[math.sqrt(max((1 - cov[i][j] / (s[i] * s[j])) / 2, 0.0)) for j in range(n)] for i in range(n)]
    seen, best, out = {0}, {j: d[0][j] for j in range(1, n)}, []
    while best:
        j = min(best, key=best.get)
        out.append(best.pop(j))
        seen.add(j)
        for k in best:
            best[k] = min(best[k], d[j][k])
    return sorted(out)


def check(ref):
    rng = random.Random(13)
    fails = []
    for trial in range(25):
        n = rng.randint(2, 12)
        A = [[rng.gauss(0, 0.3) for _ in range(3)] for _ in range(n)]
        cov = [[sum(A[i][k] * A[j][k] for k in range(3)) + (0.05 if i == j else 0.0) for j in range(n)] for i in range(n)]
        merges = ref["hierarchical_merges"](cov)
        heights = sorted(m[2] for m in merges)
        if not all(math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12) for a, b in zip(heights, _mst_weights(cov))):
            fails.append(f"trial {trial}: merge heights are not the minimum spanning tree's edge weights")
        order = ref["hrp_order"](cov)
        pos = {a: k for k, a in enumerate(order)}
        members = {i: {i} for i in range(n)}
        for a, b, _ in merges:
            members[a] |= members.pop(b)
            p = sorted(pos[i] for i in members[a])
            if p != list(range(p[0], p[0] + len(p))):
                fails.append(f"trial {trial}: cluster {sorted(members[a])} is not contiguous in the order")
                break
        w = ref["hrp_weights"](cov)
        if min(w) <= 0 or not math.isclose(sum(w), 1.0, rel_tol=1e-12):
            fails.append(f"trial {trial}: weights not positive or not summing to one")
    return fails
