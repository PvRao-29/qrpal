"""Independent oracle for subtraction-game, without the mex rule.

grundy: by the definition of a Grundy value as an equivalence class, g(n) is the unique k such that the sum
"heap n + a Nim heap of k" is a loss for the player to move. The oracle fills a win/loss table over pairs (n, k)
straight from the rules of play (a position is lost iff every move leads to a won one) and reads off the k.
For Nim it searches the same table with the Nim rules.

winning_move: when the game tree is small (product of (heap + 1) <= 250,000), a memoised win/loss search over
whole positions (tuples of heaps), with no Grundy values at all; the first move in the stated order that leads to a
lost position is returned. Larger positions use the oracle's own Grundy table and the XOR rule.
"""
from functools import lru_cache
import sys


def _opts(h, moves):
    return range(1, h + 1) if moves is None else sorted(s for s in moves if s <= h)


def _loss_table(N, K, moves):
    """lost[n][k]: heap n plus a Nim heap k is lost for the player to move."""
    lost = [[False] * (K + 1) for _ in range(N + 1)]
    for n in range(N + 1):
        for k in range(K + 1):
            reach_lost = any(lost[n - s][k] for s in _opts(n, moves)) or any(lost[n][j] for j in range(k))
            lost[n][k] = not reach_lost
    return lost


def _grundy_list(N, moves):
    K = N if moves is None else len(moves)          # g(n) <= number of options
    lost = _loss_table(N, K, moves)
    return [next(k for k in range(K + 1) if lost[n][k]) for n in range(N + 1)]


def grundy(n, moves):
    if moves is None:
        lost = _loss_table(n, n, None) if n <= 60 else None
        return next(k for k in range(n + 1) if lost[n][k]) if lost else n
    return _grundy_list(n, moves)[n]


def winning_move(heaps, moves):
    size = 1
    for h in heaps:
        size *= h + 1
    if size <= 250000:
        sys.setrecursionlimit(10000)

        @lru_cache(maxsize=None)
        def lost(state):
            return not any(lost(state[:i] + (state[i] - s,) + state[i + 1:])
                           for i, h in enumerate(state) for s in _opts(h, moves))

        st = tuple(heaps)
        for i, h in enumerate(st):
            for s in _opts(h, moves):
                if lost(st[:i] + (h - s,) + st[i + 1:]):
                    return [i, s]
        return None
    g = _grundy_list(max(heaps), moves)
    x = 0
    for h in heaps:
        x ^= g[h]
    if x == 0:
        return None
    for i, h in enumerate(heaps):
        for s in _opts(h, moves):
            if g[h - s] == g[h] ^ x:
                return [i, s]
