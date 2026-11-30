"""Waiting for a pattern (Conway's leading numbers / the casino martingale).

A fresh gambler arrives before every draw with 1 unit and bets it, at fair odds, that the next draws spell
out the pattern: a win on a symbol of probability q multiplies the stake by 1/q, a loss ends that gambler.
Every bet is fair, so (total paid in) - (total held by gamblers) is a martingale. Paid in by time T is T.
When the pattern has just appeared, the gambler who started j draws ago is still alive exactly when the last
j symbols of the pattern equal its first j symbols, and then holds 1 / P(first j symbols). Hence

    E[T] = sum over j = 1..L with pattern[:j] == pattern[-j:] of 1 / P(pattern[:j]).

Two patterns: write (x : y) for the same sum with "last j symbols of x equal first j symbols of y" and
weights 1 / P(y[:j]). Stopping at the first of a or b and running the casino once for a-bettors and once
for b-bettors gives E[T] twice:

    E[T] = pa (a : a) + pb (b : a) = pa (a : b) + pb (b : b),      pa + pb = 1
    =>  pa = ((b : b) - (b : a)) / ((a : a) - (a : b) + (b : b) - (b : a)).

This needs the stream to end in exactly one of the patterns with nothing longer in play, which is why
neither pattern may occur inside the other.

Time O(L^2) for pattern length L (the string comparisons), space O(L).
"""


def _lead(x: str, y: str, probs: dict) -> float:
    """(x : y): sum of 1 / P(y[:j]) over every j where the last j symbols of x are the first j of y."""
    total, inv = 0.0, 1.0
    for j in range(1, min(len(x), len(y)) + 1):
        inv /= probs[y[j - 1]]
        if x[len(x) - j:] == y[:j]:
            total += inv
    return total


def expected_wait(pattern: str, probs: dict) -> float:
    return _lead(pattern, pattern, probs)


def prob_first(a: str, b: str, probs: dict) -> float:
    aa, ab = _lead(a, a, probs), _lead(a, b, probs)
    bb, ba = _lead(b, b, probs), _lead(b, a, probs)
    return (bb - ba) / ((aa - ab) + (bb - ba))
