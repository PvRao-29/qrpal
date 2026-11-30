---
title: Never Land on a Multiple
difficulty: Hard
order: 13
minutes: 45
tags: optimal stopping, backward induction, dice
refs: Conroy, A Collection of Dice Problems, problem 75
---
You roll a fair six-sided die as often as you like, adding each roll to a running total that starts at 0.
Before every roll, including the first, you may **stop** and be paid your current total in dollars. But if the
total after any roll is a positive multiple of \(m\) (that is \(m, 2m, 3m, \dots\)), the game ends at once and
you are paid nothing.

Playing to maximise the expected payout, what is the game worth?

```
game_value(m: int) -> float
```

### Example
```
game_value(6)  -> 7.2214516231
game_value(10) -> 13.2171185904
```
Take \(m = 10\). At a total of 3 no roll can land on 10, so rolling costs nothing. At 7, a roll of 3 would lose
everything. And however high the total is, you are free to try to jump the next multiple as well.

That is the difficulty. Backward induction needs a last position to start from, and this game has none: the
total is unbounded. Before computing anything, find a total beyond which you can **prove** what the right
decision is, by bounding what continuing could possibly be worth. Then work backwards from there.

### Follow-up: stop or roll?
Return `True` if stopping is a best choice at the given total and `False` if rolling is strictly better (if the
two are worth exactly the same, stop). Judge the position on its own: it does not matter whether good play
would ever reach it.

```
should_stop(m: int, total: int) -> bool
```

```
should_stop(10, 3)       -> False    # a free roll
should_stop(10, 24)      -> True
should_stop(10, 27)      -> False    # stop at 24 but roll at 27: be ready to explain why
should_stop(10, 34)      -> True
should_stop(10, 1000003) -> False
```

### Constraints
- \(6 \le m \le 40\)
- In the follow-up \(1 \le\) `total` \(\le 10^9\), and `total` is never a multiple of \(m\).
- The value is checked to a relative tolerance of \(10^{-9}\).
- The follow-up is only tested at totals where stopping and rolling differ by at least 0.3 in expected payout,
  so ordinary floating-point arithmetic decides them safely.

### What the interviewer is probing
- Do you notice that the recursion has no boundary, and supply one with an argument instead of cutting the
  table off at some large number and hoping?
- Do you separate the rolls that are free from the rolls that carry risk, and bound what a risky roll can be
  worth?
- Do you test the cut-off (the answer must not move when you push it out), and can you explain why the totals
  at which you stop do not form one interval?
