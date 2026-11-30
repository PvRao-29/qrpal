"""Independent oracle for entropy and Huffman codes.

- entropy: 50-digit decimal arithmetic in the form H = log2 T - (1/T) sum c log2 c. In doubles this form cancels
  badly (two numbers near log2 T are subtracted); at 50 digits it is exact to far beyond the tolerance. The
  reference uses -sum p log p with log1p for a dominant symbol.
- Huffman lengths: no tree and no heap. A plain list of groups (weight, label, member symbols) is scanned for the
  two smallest (weight, label) pairs at every step, O(n^2), and every member of the two merged groups gets one
  more bit.
- expected length: the two-queue method (sorted leaves, plus a queue of merged weights, which comes out sorted),
  adding up the merged weights: every merge costs its weight once per symbol below it. Exact in integers.
- block rate: the blocks are enumerated with their integer weights and fed to the two-queue method.

check() tests the source coding theorem on the reference (H <= L < H + 1 and H <= L_k / k < H + 1/k), Kraft
equality of the lengths, and that the expected length does not depend on the order of the symbols.
"""
import itertools
import math
from collections import deque
from decimal import Decimal, getcontext
from fractions import Fraction

getcontext().prec = 50
LN2 = Decimal(2).ln()


def entropy_bits(counts):
    pos = [Decimal(c) for c in counts if c > 0]
    T = sum(pos)
    s = sum(c * c.ln() for c in pos)
    return float((T.ln() - s / T) / LN2)


def huffman_lengths(counts):
    groups = [[c, i, [i]] for i, c in enumerate(counts) if c > 0]
    out = [0] * len(counts)
    while len(groups) > 1:
        picked = []
        for _ in range(2):
            j = min(range(len(groups)), key=lambda j: (groups[j][0], groups[j][1]))
            picked.append(groups.pop(j))
        a, b = picked
        for s in a[2] + b[2]:
            out[s] += 1
        groups.append([a[0] + b[0], min(a[1], b[1]), a[2] + b[2]])
    return out


def _merge_cost(weights):
    leaves = deque(sorted(w for w in weights if w > 0))
    merged = deque()
    cost = 0

    def pop():
        if not merged or (leaves and leaves[0] <= merged[0]):
            return leaves.popleft()
        return merged.popleft()

    while len(leaves) + len(merged) > 1:
        w = pop() + pop()
        cost += w
        merged.append(w)
    return cost


def huffman_expected_length(counts):
    return float(Fraction(_merge_cost(counts), sum(counts)))


def block_huffman_rate(counts, k):
    blocks = [math.prod(t) for t in itertools.product(counts, repeat=k)]
    return float(Fraction(_merge_cost(blocks), sum(blocks) * k))


def covers(t):
    return t["call"] != "huffman_lengths" or len(t["args"][0]) <= 2000


def check(ref):
    import random
    rng = random.Random(11)
    fails = []
    for trial in range(60):
        n = rng.randint(2, 40)
        counts = [rng.choice([0, 1, 1, 2, 3, rng.randint(1, 10**6)]) for _ in range(n)]
        if sum(1 for c in counts if c > 0) < 2:
            counts[0], counts[1] = 3, 5
        H = ref["entropy_bits"](counts)
        L = ref["huffman_expected_length"](counts)
        if not (H - 1e-12 <= L < H + 1):
            fails.append(f"H <= L < H + 1 fails: H={H}, L={L}, counts={counts}")
        ls = ref["huffman_lengths"](counts)
        kraft = sum(Fraction(1, 2 ** l) for c, l in zip(counts, ls) if c > 0)
        if kraft != 1 or any(l != 0 for c, l in zip(counts, ls) if c == 0):
            fails.append(f"Kraft sum {kraft} != 1 or zero-count symbol coded, counts={counts}")
        shuffled = counts[:]
        rng.shuffle(shuffled)
        if not math.isclose(ref["huffman_expected_length"](shuffled), L, rel_tol=1e-12):
            fails.append(f"expected length depends on symbol order, counts={counts}")
        if n <= 6:
            for k in (2, 3):
                r = ref["block_huffman_rate"](counts, k)
                if not (H - 1e-12 <= r < H + 1 / k):
                    fails.append(f"H <= L_k/k < H + 1/k fails at k={k}: H={H}, rate={r}, counts={counts}")
    return fails
