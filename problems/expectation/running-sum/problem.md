---
title: Running Total
difficulty: Medium
order: 9
minutes: 25
tags: recursion, renewal, dice
refs: Conroy, A Collection of Dice Problems, problems 34, 36 and 37
---
You roll a fair die with faces \(1, 2, \dots, s\) over and over and keep a running total, which starts at 0.

How many rolls do you expect to make until the total is **at least** \(n\)?

```
expected_rolls_to_reach(n: int, sides: int) -> float
```

### Example
```
expected_rolls_to_reach(1, 6)  -> 1.0
expected_rolls_to_reach(2, 6)  -> 1.1666666667    # 7/6: a second roll is needed only after a 1
expected_rolls_to_reach(7, 6)  -> 2.5216263717
expected_rolls_to_reach(10, 6) -> 3.3236937292
```

### Follow-up: landing exactly on a number
The total jumps forward by the amount of each roll, so it skips over some numbers. Return the probability that
the running total is **exactly** \(x\) after some roll.

```
prob_sum_hits(x: int, sides: int) -> float
```

```
prob_sum_hits(1, 6)  -> 0.1666666667    # only by rolling a 1 first
prob_sum_hits(2, 6)  -> 0.1944444444    # 7/36: a 2, or a 1 followed by a 1
prob_sum_hits(7, 6)  -> 0.2536043953
prob_sum_hits(10, 6) -> 0.2892884610
```
What does this probability approach as \(x\) grows? You should be able to say without computing anything.

### Constraints
- \(1 \le n, x \le 10^4\), \(1 \le\) `sides` \(\le 100\)
- Answers are checked to a relative tolerance of \(10^{-9}\), so use an exact recursion. Approximations such as
  \(n\) divided by the average roll are close for large \(n\) but will not pass.

### What the interviewer is probing
- Do you condition on the first roll (or the last one) to get a recursion, and get the boundary cases right?
- Can you predict the large-\(n\) behaviour: roughly \(n / E[\text{roll}]\) rolls, plus a constant for the overshoot?
- Can you argue the limit of the hitting probability from "how often does the total land on any given number"?
