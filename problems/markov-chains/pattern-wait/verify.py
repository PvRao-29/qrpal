"""Independent oracle for pattern-wait: a matching automaton and an exact linear solve (no Conway leading numbers).

States are the strings that are a proper prefix of some watched pattern; from state s a draw c leads to the longest
suffix of s + c that is a prefix of a pattern, unless s + c ends with a whole pattern, which absorbs. The expected
wait (first-step equations, +1 per draw) and the race's absorption probability are solved exactly in fractions.
"""
from fractions import Fraction as F


def _automaton(patterns, probs):
    prefixes = {""} | {p[:k] for p in patterns for k in range(1, len(p))}
    states = sorted(prefixes, key=lambda s: (len(s), s))
    idx = {s: i for i, s in enumerate(states)}
    trans = []
    for s in states:
        row = []
        for c, pc in probs.items():
            t = s + c
            done = next((p for p in patterns if t.endswith(p)), None)
            if done is not None:
                row.append((F(pc), ("done", done)))
                continue
            while t not in prefixes:
                t = t[1:]
            row.append((F(pc), ("state", idx[t])))
        trans.append(row)
    return states, trans


def _solve(n, trans, const, payoff):
    """x_i = const + sum p * (x_j or payoff(pattern)) over the transitions of state i."""
    A = [[F(0)] * n + [F(const)] for _ in range(n)]
    for i, row in enumerate(trans):
        A[i][i] += 1
        for p, (kind, v) in row:
            if kind == "state":
                A[i][v] -= p
            else:
                A[i][n] += p * payoff(v)
    for c in range(n):
        piv = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        inv = 1 / A[c][c]
        A[c] = [x * inv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [A[i][n] for i in range(n)]


def expected_wait(pattern, probs):
    states, trans = _automaton([pattern], probs)
    return float(_solve(len(states), trans, 1, lambda _: 0)[0])


def prob_first(a, b, probs):
    states, trans = _automaton([a, b], probs)
    return float(_solve(len(states), trans, 0, lambda p: 1 if p == a else 0)[0])
