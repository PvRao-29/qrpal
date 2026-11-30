"""Independent oracle for correlated-equilibrium.

- ce_optimum: solves the DUAL linear program, by a separate two-phase simplex on equality form (surplus and
  artificial variables, phase 1 then phase 2), not the reference's single-phase primal method:
      min t  subject to  sum_r lambda_r G_r(i, j) + t >= c_ij for every cell,  lambda >= 0,
  where G_r is the r-th incentive constraint written as "<= 0". The dual solution is then checked exactly: lambda >= 0
  and every cell inequality holds. By weak duality its t is an upper bound on every correlated equilibrium's
  objective, so agreement with the reference (whose distribution check() verifies to be a correlated equilibrium
  attaining its value) proves both optimal.
- is_correlated_equilibrium: from the definition with conditional distributions: for every recommendation made with
  positive probability, the expected payoff of obeying under the conditional law of the other's recommendation is
  compared with every deviation.

check(): for random games, the reference's optimal distribution is a correlated equilibrium with the claimed value;
for 2x2 games the value also matches primal vertex enumeration; and the welfare optimum is at least the welfare of
every pure Nash equilibrium.
"""
from fractions import Fraction
from itertools import combinations, product
import random


def _q(x):
    return Fraction(repr(x)) if isinstance(x, float) else Fraction(x)


def _G(A, B):
    m, n = len(A), len(A[0])
    G = []
    for i, i2 in product(range(m), repeat=2):
        if i != i2:
            G.append({(i, j): _q(A[i2][j]) - _q(A[i][j]) for j in range(n)})
    for j, j2 in product(range(n), repeat=2):
        if j != j2:
            G.append({(i, j): _q(B[i][j2]) - _q(B[i][j]) for i in range(m)})
    return G


def is_correlated_equilibrium(A, B, P):
    m, n = len(A), len(A[0])
    tol = 1e-9
    if any(P[i][j] < -tol for i in range(m) for j in range(n)) or abs(sum(map(sum, P)) - 1) > tol:
        return False
    for i in range(m):                                       # row player told i
        w = [P[i][j] for j in range(n)]
        obey = sum(wj * A[i][j] for j, wj in enumerate(w))
        if any(sum(wj * A[k][j] for j, wj in enumerate(w)) - obey > tol for k in range(m)):
            return False
    for j in range(n):
        w = [P[i][j] for i in range(m)]
        obey = sum(wi * B[i][j] for i, wi in enumerate(w))
        if any(sum(wi * B[i][k] for i, wi in enumerate(w)) - obey > tol for k in range(n)):
            return False
    return True


def _two_phase_min(Aeq, beq, cost):
    """min cost.x s.t. Aeq x = beq (beq >= 0), x >= 0, by the two-phase simplex. Returns x."""
    rows, cols = len(Aeq), len(cost)
    # columns: x (cols) then artificials (rows)
    T = [list(Aeq[r]) + [Fraction(int(r == k)) for k in range(rows)] + [beq[r]] for r in range(rows)]
    basis = [cols + r for r in range(rows)]

    def run(objective, allowed):
        while True:
            # reduced costs: objective_j - sum over basic rows
            red = [objective[j] - sum(objective[basis[r]] * T[r][j] for r in range(rows)) for j in range(cols + rows)]
            e = next((j for j in allowed if red[j] < 0), None)
            if e is None:
                return
            best = None
            for r in range(rows):
                if T[r][e] > 0:
                    ratio = T[r][-1] / T[r][e]
                    if best is None or ratio < best[0] or (ratio == best[0] and basis[r] < basis[best[1]]):
                        best = (ratio, r)
            if best is None:
                raise ValueError("unbounded")
            r = best[1]
            T[r] = [v / T[r][e] for v in T[r]]
            for k in range(rows):
                if k != r and T[k][e] != 0:
                    f = T[k][e]
                    T[k] = [x - f * y for x, y in zip(T[k], T[r])]
            basis[r] = e

    phase1 = [Fraction(0)] * cols + [Fraction(1)] * rows
    run(phase1, range(cols + rows))
    assert all(T[r][-1] == 0 for r in range(rows) if basis[r] >= cols), "infeasible"
    for r in range(rows):                                     # drive zero-level artificials out of the basis
        if basis[r] >= cols:
            e = next((j for j in range(cols) if T[r][j] != 0), None)
            if e is not None:
                T[r] = [v / T[r][e] for v in T[r]]
                for k in range(rows):
                    if k != r and T[k][e] != 0:
                        f = T[k][e]
                        T[k] = [x - f * y for x, y in zip(T[k], T[r])]
                basis[r] = e
    run(list(cost) + [Fraction(0)] * rows, range(cols))
    x = [Fraction(0)] * cols
    for r, j in enumerate(basis):
        if j < cols:
            x[j] = T[r][-1]
    return x


def ce_optimum(A, B, w1, w2):
    m, n = len(A), len(A[0])
    cells = [(i, j) for i in range(m) for j in range(n)]
    c = {(i, j): _q(w1) * _q(A[i][j]) + _q(w2) * _q(B[i][j]) for i, j in cells}
    lo = min(c.values())
    G = _G(A, B)
    R = len(G)
    # variables: lambda (R), s (t = lo + s), surplus e (one per cell); rows: cells
    Aeq, beq = [], []
    for cell in cells:
        row = [G[r].get(cell, Fraction(0)) for r in range(R)] + [Fraction(1)]
        row += [Fraction(-int(cell == other)) for other in cells]
        Aeq.append(row)
        beq.append(c[cell] - lo)
    cost = [Fraction(0)] * R + [Fraction(1)] + [Fraction(0)] * len(cells)
    x = _two_phase_min(Aeq, beq, cost)
    lam, s = x[:R], x[R]
    t = lo + s
    assert all(v >= 0 for v in lam) and s >= 0
    assert all(sum(lam[r] * G[r].get(cell, 0) for r in range(R)) + t >= c[cell] for cell in cells), "dual infeasible"
    return float(t)


def _vertex_enum_2x2(A, B, w1, w2):
    cells = [(0, 0), (0, 1), (1, 0), (1, 1)]
    G = _G(A, B)
    ineq = [[g.get(c, Fraction(0)) for c in cells] for g in G] + [[Fraction(-int(k == l)) for l in range(4)] for k in range(4)]
    best = None
    for rows in combinations(range(len(ineq)), 3):
        M = [ineq[r] for r in rows] + [[Fraction(1)] * 4]
        rhs = [Fraction(0)] * 3 + [Fraction(1)]
        a = [M[r] + [rhs[r]] for r in range(4)]
        ok = True
        for i in range(4):
            p = next((r for r in range(i, 4) if a[r][i] != 0), None)
            if p is None:
                ok = False
                break
            a[i], a[p] = a[p], a[i]
            for r in range(4):
                if r != i and a[r][i] != 0:
                    f = a[r][i] / a[i][i]
                    a[r] = [x - f * y for x, y in zip(a[r], a[i])]
        if not ok:
            continue
        p = [a[i][4] / a[i][i] for i in range(4)]
        if all(sum(g * v for g, v in zip(row, p)) <= 0 for row in ineq):
            val = sum(p[k] * (_q(w1) * A[c[0]][c[1]] + _q(w2) * B[c[0]][c[1]]) for k, c in enumerate(cells))
            best = val if best is None else max(best, val)
    return best


def check(ref):
    rng = random.Random(13)
    fails = []
    for _ in range(25):
        m, n = rng.randint(1, 3), rng.randint(1, 3)
        A = [[rng.randint(-5, 9) for _ in range(n)] for _ in range(m)]
        B = [[rng.randint(-5, 9) for _ in range(n)] for _ in range(m)]
        w1, w2 = rng.choice([(1, 1), (1, 0), (0, 1), (-1, -1), (2, -1)])
        val, p = ref["_ce_lp"](A, B, w1, w2)
        P = [[float(p[i * n + j]) for j in range(n)] for i in range(m)]
        if not is_correlated_equilibrium(A, B, P):
            fails.append(f"reference distribution is not a correlated equilibrium for {A}, {B}")
        got = sum(P[i][j] * (w1 * A[i][j] + w2 * B[i][j]) for i in range(m) for j in range(n))
        if abs(got - float(val)) > 1e-9:
            fails.append(f"reference distribution does not attain its value {float(val)} (gets {got})")
        if m == n == 2:
            v = _vertex_enum_2x2(A, B, w1, w2)
            if v is None or abs(float(v) - float(val)) > 1e-9:
                fails.append(f"2x2 vertex enumeration gives {v}, reference {float(val)} for {A}, {B}, w={w1, w2}")
        if (w1, w2) == (1, 1):
            for i in range(m):
                for j in range(n):
                    if all(A[i][j] >= A[k][j] for k in range(m)) and all(B[i][j] >= B[i][k] for k in range(n)):
                        if A[i][j] + B[i][j] > float(val) + 1e-9:
                            fails.append(f"pure Nash ({i}, {j}) beats the welfare optimum in {A}, {B}")
    return fails
