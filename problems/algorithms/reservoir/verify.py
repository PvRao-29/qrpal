"""Independent oracle for reservoir sampling.

- reservoir: the stated procedure replayed over a full copy of the stream;
- inclusion probability and expected replacements: enumerate every sequence of slot choices (item t >= k draws
  j uniformly from 0..t, all (k+1)(k+2)...n sequences equally likely) and count, exactly; covers n <= 8.
"""
from fractions import Fraction as F
from itertools import product


def reservoir(stream, k, uniforms):
    slots = list(stream[:k])
    for i in range(k, len(stream)):
        j = int(uniforms[i] * (i + 1))
        if j < k:
            slots[j] = stream[i]
    return slots


def _enumerate(n, k):
    ranges = [range(t + 1) for t in range(k, n)]
    total, inside, repl = 0, [0] * n, 0
    for draws in product(*ranges):
        slots = list(range(min(k, n)))
        r = 0
        for t, j in zip(range(k, n), draws):
            if j < k:
                slots[j] = t
                r += 1
        total += 1
        repl += r
        for s in slots:
            inside[s] += 1
    return total, inside, repl


def inclusion_probability(n, k, i):
    total, inside, _ = _enumerate(n, k)
    return float(F(inside[i], total))


def expected_replacements(n, k):
    total, _, repl = _enumerate(n, k)
    return float(F(repl, total))


def covers(t):
    return t["call"] == "reservoir" or t["args"][0] <= 8
