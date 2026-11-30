"""Independent oracle for counting: the standard library's own implementations, and a DP.

- choose: math.comb (forbidden to the learner, independent of the reference's loop);
- arrangements: the multinomial (sum c)! / prod c! with math.factorial;
- count_sums: a DP over parts, ways[t] = number of ordered sums of the parts so far equal to t, for totals up to
  5000; beyond that, stars and bars through math.comb.
"""
import math


def choose(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def arrangements(counts):
    out = math.factorial(sum(counts))
    for c in counts:
        out //= math.factorial(c)
    return out


def count_sums(total, parts, positive):
    lo = 1 if positive else 0
    if total <= 5000:
        ways = [1] + [0] * total
        for _ in range(parts):
            new = [0] * (total + 1)
            for t, w in enumerate(ways):
                if w:
                    for v in range(lo, total - t + 1):
                        new[t + v] += w
            ways = new
        return ways[total]
    rest = total - lo * parts
    return math.comb(rest + parts - 1, parts - 1) if rest >= 0 else 0
