"""Independent oracle for necklaces and bracelets.

- Brute force when k^n <= 2 * 10^5 (or the multiset permutations number at most that): every colouring is mapped to
  its canonical form (lexicographically smallest rotation, or rotation/reflection) and the forms are counted.
- Otherwise Burnside's lemma with the group written out element by element: each of the n rotations (and n
  reflections) is an explicit permutation of the positions, its cycles are found by walking it (n <= 300; beyond
  that a rotation's cycle count is taken as gcd(n, r), still summing over every element rather than over divisors),
  and k^cycles is averaged over the group. For fixed counts, a rotation with cycles of length L fixes the
  multinomial (n/L)! / prod (c_i/L)! colourings when L divides every count, else none.
"""
import itertools
import math
from collections import Counter


def _canon(word, flip):
    n = len(word)
    rots = [word[i:] + word[:i] for i in range(n)]
    if flip:
        rev = word[::-1]
        rots += [rev[i:] + rev[:i] for i in range(n)]
    return min(rots)


def _cycles(perm):
    seen, c = [False] * len(perm), 0
    for i in range(len(perm)):
        if not seen[i]:
            c += 1
            j = i
            while not seen[j]:
                seen[j] = True
                j = perm[j]
    return c


def _group_cycles(n, flip):
    out = []
    for r in range(n):
        out.append(_cycles([(i + r) % n for i in range(n)]) if n <= 300 else math.gcd(n, r))
    if flip:
        for r in range(n):
            out.append(_cycles([(r - i) % n for i in range(n)]) if n <= 300 else
                       (n + 1) // 2 if n % 2 else (n // 2 + 1 if r % 2 == 0 else n // 2))
    return out


def _count(n, k, flip):
    if k ** n <= 2 * 10 ** 5:
        return len({_canon(w, flip) for w in itertools.product(range(k), repeat=n)})
    cyc = _group_cycles(n, flip)
    return sum(k ** c for c in cyc) // len(cyc)


def necklaces(n, k):
    return _count(n, k, False)


def bracelets(n, k):
    return _count(n, k, True)


def necklaces_with_counts(counts):
    n = sum(counts)
    word = [i for i, c in enumerate(counts) for _ in range(c)]
    if math.factorial(n) // math.prod(math.factorial(c) for c in counts) <= 2 * 10 ** 5:
        forms = set()
        for w in set(itertools.permutations(word)) if n <= 9 else _multiset_perms(counts):
            forms.add(_canon(tuple(w), False))
        return len(forms)
    total = 0
    for r in range(n):
        g = math.gcd(n, r)                        # cycles, each of length n / g
        L = n // g
        if all(c % L == 0 for c in counts):
            out, used = 1, 0
            for c in counts:
                used += c // L
                out *= math.comb(used, c // L)
            total += out
    return total // n


def _multiset_perms(counts):
    n = sum(counts)
    cur = []
    left = list(counts)

    def rec():
        if len(cur) == n:
            yield tuple(cur)
            return
        for i, c in enumerate(left):
            if c:
                left[i] -= 1
                cur.append(i)
                yield from rec()
                cur.pop()
                left[i] += 1
    yield from rec()


def check(ref):
    fails = []
    for n in range(1, 13):
        for k in range(1, 4):
            if ref["bracelets"](n, k) > ref["necklaces"](n, k):
                fails.append(f"more bracelets than necklaces at {(n, k)}")
        # summing the fixed-count necklaces over all count vectors gives all necklaces
        tot = sum(ref["necklaces_with_counts"]([c, n - c]) for c in range(n + 1))
        if tot != ref["necklaces"](n, 2):
            fails.append(f"necklaces_with_counts does not sum to necklaces({n}, 2)")
    return fails
