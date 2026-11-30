"""Independent oracle for k-choice-secretary.

- Small n (<= 6): brute force over the full information the player has. The DP state is the whole sequence of
  relative ranks seen so far and the set of positions accepted; the next relative rank is uniform on {1..m+1}
  (computed by enumeration, not assumed: every permutation of n is generated and grouped by prefix). Any candidate
  may be accepted, leader or not. At the end you win iff the overall best (the last relative-rank-1 arrival) was
  accepted.
- Larger n: a different recursion, one candidate at a time rather than leader to leader. V_m(j, held) is the value
  after deciding on candidate m with j picks left and "held" = whether the current leader was accepted; the next
  candidate is a leader w.p. 1/(m+1). V_n(j, held) = held. Exact fractions up to n = 300, floats beyond.
  thresholds come from the same recursion (and the accept set is checked to be an up-set in m).
"""
from fractions import Fraction
from functools import lru_cache
from itertools import permutations


def _brute(n, k):
    perms = list(permutations(range(n)))
    # count continuations of each prefix of relative ranks
    from collections import defaultdict
    nxt = defaultdict(lambda: defaultdict(int))
    for p in perms:
        rr = []
        for m in range(n):
            nxt[tuple(rr)][sorted(p[:m + 1], reverse=True).index(p[m]) + 1] += 1
            rr.append(sorted(p[:m + 1], reverse=True).index(p[m]) + 1)

    @lru_cache(maxsize=None)
    def V(rr, accepted, left):
        m = len(rr)
        if m == n:
            best = max(i for i, r in enumerate(rr) if r == 1)
            return Fraction(int(best in accepted))
        tot = sum(nxt[rr].values())
        val = Fraction(0)
        for r, cnt in nxt[rr].items():
            new = rr + (r,)
            opts = [V(new, accepted, left)]
            if left > 0:
                opts.append(V(new, accepted | frozenset([m]), left - 1))
            val += Fraction(cnt, tot) * max(opts)
        return val

    return V((), frozenset(), k)


def _step(n, k, one):
    V = {(j, h): one * h for j in range(k + 1) for h in (0, 1)}      # V_n
    accept = {}
    for m in range(n - 1, -1, -1):                                   # candidate m + 1 arrives
        p = m + 1
        new = {}
        for j in range(k + 1):
            take = V[(j - 1, 1)] if j >= 1 else None
            skip = V[(j, 0)]
            if j >= 1:
                accept[(p, j)] = take >= skip
            best_leader = max(skip, take) if j >= 1 else skip
            for h in (0, 1):
                new[(j, h)] = (one * m / p) * V[(j, h)] + (one / p) * best_leader if m > 0 else best_leader
        V = new
    return V[(k, 0)], accept


def win_probability(n, k):
    if n <= 6:
        return float(_brute(n, k))
    val, _ = _step(n, k, Fraction(1) if n <= 300 else 1.0)
    return float(val)


def thresholds(n, k):
    _, acc = _step(n, k, Fraction(1))
    out = []
    for j in range(1, k + 1):
        region = [p for p in range(1, n + 1) if acc[(p, j)]]
        t = region[0]
        assert region == list(range(t, n + 1)), f"accept set not an up-set for n={n}, j={j}"
        out.append(t)
    return out
