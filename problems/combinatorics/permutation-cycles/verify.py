"""Independent oracle for cycles and records of a random permutation.

- n <= 8: every permutation is listed; cycles are found by walking them, records by scanning, cycle lengths read off.
- Larger n, distribution: the records representation. The indicators "position i is a record" are independent
  Bernoulli(1/i) (whether the largest of the first i values sits last does not depend on the relative order of the
  first i - 1), so the distribution is a convolution of n two-point laws, computed in 60-digit decimal arithmetic
  with an unbounded exponent range (no underflow), n <= 600. Mean and variance from that distribution by direct
  summation.
- Longest cycle at most m: exact integer counts a_n = sum_{j=1}^{min(m,n)} (n-1)!/(n-j)! a_{n-j} (the cycle through
  element n has j elements, the other j - 1 chosen in order), divided by n! in exact rationals, n <= 1000; and for
  m >= n/2 at any n, 1 - sum_{L=m+1}^{n} 1/L (at most one cycle can be longer than m, and a cycle of length L > n/2
  occurs with probability 1/L), summed with math.fsum.
"""
import itertools
import math
from decimal import Decimal, Context, localcontext
from fractions import Fraction


def _brute(n):
    cyc, rec, longest = {}, {}, []
    for p in itertools.permutations(range(n)):
        seen, c, lens = [False] * n, 0, []
        for i in range(n):
            if not seen[i]:
                c += 1
                j, L = i, 0
                while not seen[j]:
                    seen[j] = True
                    j = p[j]
                    L += 1
                lens.append(L)
        r, best = 0, -1
        for v in p:
            if v > best:
                r += 1
                best = v
        cyc[c] = cyc.get(c, 0) + 1
        rec[r] = rec.get(r, 0) + 1
        longest.append(max(lens) if lens else 0)
    return cyc, rec, longest


def _dist(n):
    with localcontext(Context(prec=60, Emin=-10 ** 6, Emax=10 ** 6)):
        d = [Decimal(1)]
        for i in range(1, n + 1):
            p = Decimal(1) / i
            q = 1 - p
            new = [Decimal(0)] * (len(d) + 1)
            for k, v in enumerate(d):
                new[k] += v * q
                new[k + 1] += v * p
            d = new
        return d


def prob_k_cycles(n, k):
    if n <= 8:
        return _brute(n)[0].get(k, 0) / math.factorial(n)
    if k < 0 or k > n:
        return 0.0
    return float(_dist(n)[k])


def prob_k_records(n, k):
    if n <= 8:
        return _brute(n)[1].get(k, 0) / math.factorial(n)
    if k < 0 or k > n:
        return 0.0
    return float(_dist(n)[k])


def cycle_mean_var(n):
    if n <= 8:
        cyc = _brute(n)[0]
        N = math.factorial(n)
        m = Fraction(sum(k * v for k, v in cyc.items()), N)
        var = Fraction(sum(k * k * v for k, v in cyc.items()), N) - m * m
        return [float(m), float(var)]
    d = _dist(n)
    with localcontext(Context(prec=60)):
        m = sum(k * v for k, v in enumerate(d))
        var = sum((k - m) ** 2 * v for k, v in enumerate(d))
        return [float(m), float(var)]


def prob_longest_at_most(n, m):
    if n == 0:
        return 1.0
    if n <= 8:
        lg = _brute(n)[2]
        return sum(1 for L in lg if L <= m) / len(lg)
    if 2 * m >= n:
        return 1.0 - math.fsum(1.0 / L for L in range(m + 1, n + 1))
    a = [1] + [0] * n
    for s in range(1, n + 1):
        tot, fall = 0, 1                   # fall = (s-1)! / (s-j)!
        for j in range(1, min(m, s) + 1):
            tot += fall * a[s - j]
            fall *= s - j
        a[s] = tot
    return float(Fraction(a[n], math.factorial(n)))


def covers(t):
    n = t["args"][0]
    if t["call"] == "prob_longest_at_most":
        return n <= 1000 or 2 * t["args"][1] >= n
    return n <= 600
