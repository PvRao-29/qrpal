---
title: Roll Again?
difficulty: Medium
order: 4
minutes: 20
tags: optimal stopping, backward induction, fixed point
refs: Conroy, A Collection of Dice Problems, problem 14; Max Dama on Automated Trading, §3.2; Zhou, ch. 5.3 (Dice game)
---
A fair die has faces \(1, 2, \dots, s\). You may roll it up to `rolls` times. After each roll you either
**stop** and are paid the face showing, in dollars, or throw that result away and roll again. If you reach the
last allowed roll you must keep it.

Playing to maximise your expected payout, what is the game worth?

```
game_value(sides: int, rolls: int) -> float
```

### Example
```
game_value(6, 1) -> 3.5
game_value(6, 2) -> 4.25
game_value(6, 3) -> 4.6666666667    # 14/3
```
With two rolls of a d6, the second roll is worth 3.5 on average, so you keep a first roll of 4, 5 or 6 and
re-roll otherwise: \(\tfrac16(4 + 5 + 6) + \tfrac36 \cdot 3.5 = 4.25\).

### Follow-up: pay per re-roll
Now there is no limit on the number of rolls, but re-rolling costs money. The first roll is free. After any
roll you may stop and collect the face showing, or pay `cost` dollars to discard it and roll again; the fee is
paid every time you re-roll. Your result is the face you finally keep minus all the fees you paid.

Return the expected result under optimal play.

```
value_with_fee(sides: int, cost: float) -> float
```

```
value_with_fee(6, 1)   -> 4.0
value_with_fee(6, 5)   -> 3.5              # the fee is too high to ever re-roll
value_with_fee(100, 1) -> 87.3571428571    # 1223/14
```

### Constraints
- \(1 \le\) `sides` \(\le 1000\), \(1 \le\) `rolls` \(\le 1000\), `cost` \(> 0\)
- Answers are checked to a relative tolerance of \(10^{-9}\). Both parts have exact answers (a finite recursion
  for the first, an exact solution of the stopping equation for the second); a simulation or a loosely
  converged iteration will not pass.

### What the interviewer is probing
- Do you work backwards from the last roll, using the value of "what happens if I re-roll" as the threshold?
- Do you see that the threshold moves as rolls run out, instead of always comparing with the die's mean?
- With no horizon, can you write the value as the solution of an equation in itself, and solve it?
