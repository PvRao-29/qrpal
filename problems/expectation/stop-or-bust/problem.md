---
title: Stop Before You Bust
difficulty: Medium
order: 10
minutes: 25
tags: optimal stopping, backward induction, dynamic programming
refs: Conroy, A Collection of Dice Problems, problem 74; Zhou, ch. 5.3 (Dynamic dice game)
---
You roll a fair die with faces \(1, 2, \dots, s\) as often as you like, adding each roll to a running total
that starts at 0. Before every roll, including the first, you may **stop** and be paid your current total in
dollars. But if a roll takes the total **above** `limit`, you bust: the game ends and you are paid nothing.
(A total exactly equal to `limit` is fine.)

What is the game worth if you play to maximise your expected payout?

```
bust_game_value(limit: int, sides: int) -> float
```

### Example
```
bust_game_value(4, 6)  -> 1.75
bust_game_value(6, 6)  -> 4.0833333333    # 49/12
bust_game_value(10, 6) -> 6.9987997257    # 40817/5832
```
Take `limit = 4` with a d6. At a total of 3, rolling again is worth \(\tfrac16 \cdot 4\) (only a 1 survives), so
you stop; at 2 it is worth \(\tfrac16(3 + 4)\), so you stop. At 1 it is worth \(\tfrac16(2 + 3 + 4) = 1.5 > 1\),
so you roll. From 0 the first roll lands on 1 (worth 1.5), 2, 3 or 4, or busts:
\(\tfrac16(1.5 + 2 + 3 + 4) = 1.75\).

### Follow-up: where do you stop?
The best strategy always has the form "roll while the total is below \(k\), stop once it is \(k\) or more".
Return the smallest total \(k\) at which stopping is optimal. If stopping and rolling are worth exactly the
same at some total, **stop** (a tie counts as stopping).

```
stick_threshold(limit: int, sides: int) -> int
```

```
stick_threshold(4, 6)  -> 2
stick_threshold(10, 6) -> 6
stick_threshold(5, 6)  -> 2     # a tie: at 2, rolling is worth (3 + 4 + 5) / 6 = 2 exactly
```
Ties are exact coincidences between rational numbers, so be careful if you compare floats: use integers or
`fractions.Fraction`, or arrange the comparison so that it is exact.

### Constraints
- \(1 \le\) `limit` \(\le 5000\), \(1 \le\) `sides` \(\le 100\)
- The value is checked to a relative tolerance of \(10^{-9}\); the threshold is an integer and must match exactly.

### What the interviewer is probing
- Do you define the value of each total and fill it in from the limit downwards?
- Can you find the stopping rule by comparing "stop now" with "one more roll", and say why looking one roll
  ahead is enough here?
- Do you know how the answer behaves for a large limit without running the recursion?
