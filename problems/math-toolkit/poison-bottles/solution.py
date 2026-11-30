"""Poisoned bottle: count the outcomes.

Each tester ends the experiment in one of rounds + 1 states: showed poison in round 1, 2, ..., rounds, or never.
So the whole experiment has at most (rounds + 1)^testers distinguishable outcomes, and you cannot tell apart
more bottles than outcomes.

The bound is reached: number the bottles in base (rounds + 1) with one digit per tester. Tester i drinks, in
round d, from every bottle whose i-th digit is d (digit 0: never). If the poisoned bottle has digits
(d_1, ..., d_t), tester i shows poison in round d_i or not at all, so the outcome spells out the bottle's label.

max_bottles = (rounds + 1)^testers;  min_testers = the smallest t with (rounds + 1)^t >= bottles.
Use integer arithmetic: a floating-point logarithm is off by one near exact powers.

Balance scale with a known-heavier coin: each weighing has three outcomes (left, right, balanced) and splitting
the suspects into three near-equal groups reaches the bound, so the answer is the smallest w with 3^w >= coins.

Time O(log bottles), space O(1).
"""


def _digits_needed(count, base):
    """Smallest t with base^t >= count."""
    t, reach = 0, 1
    while reach < count:
        reach *= base
        t += 1
    return t


def max_bottles(testers: int, rounds: int) -> int:
    return (rounds + 1) ** testers


def min_testers(bottles: int, rounds: int) -> int:
    return _digits_needed(bottles, rounds + 1)


def min_weighings(coins: int) -> int:
    return _digits_needed(coins, 3)
