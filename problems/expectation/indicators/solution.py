"""Noodle loops and mixed neighbours: two indicator-variable computations.

Loops. When k strands are left there are 2k loose ends and C(2k, 2) = k(2k - 1) equally likely pairs to tie.
Exactly k of them are the two ends of one strand, so this tie closes a loop with probability 1 / (2k - 1).
Either way one strand disappears (it becomes a loop, or two strands merge), so k runs n, n-1, ..., 1 and

    E[loops] = sum_{k=1..n} 1 / (2k - 1).

Mixed neighbours. With N = b + g people there are N - 1 adjacent slots. A given slot holds a boy then a girl
with probability b/N * g/(N-1), and a girl then a boy with the same probability, so

    E[mixed pairs] = (N - 1) * 2bg / (N (N - 1)) = 2bg / (b + g).

Time O(n) for the loops and O(1) for the line; space O(1).
"""


def expected_loops(n: int) -> float:
    return sum(1.0 / (2 * k - 1) for k in range(n, 0, -1))


def expected_mixed_adjacent(b: int, g: int) -> float:
    if b + g < 2:
        return 0.0
    return 2.0 * b * g / (b + g)
