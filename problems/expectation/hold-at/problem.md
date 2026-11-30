---
title: A Turn of Pig
difficulty: Medium
order: 11
minutes: 25
tags: optimal stopping, recursion, dice
refs: Conroy, A Collection of Dice Problems, problem 68
---
In one turn of the dice game Pig you roll a fair six-sided die as often as you like. Your turn total starts at
0. A roll of 2, 3, 4, 5 or 6 is added to the turn total. A roll of **1** ends the turn at once with a score of
0, whatever the total was. If you stop before that happens, you score the turn total.

You decide to play "hold at `hold`": keep rolling while the turn total is below `hold`, and stop as soon as it
is `hold` or more. Return the expected score of the turn.

```
turn_value(hold: int) -> float
```

### Example
```
turn_value(2)  -> 3.3333333333    # 10/3
turn_value(3)  -> 3.8333333333    # 23/6
turn_value(10) -> 6.8737139918
```
Hold at 2 means a single roll: \(\tfrac16(0 + 2 + 3 + 4 + 5 + 6) = \tfrac{10}{3}\). Hold at 3 differs only after
a first roll of 2, when you roll once more and average \(\tfrac16(0 + 4 + 5 + 6 + 7 + 8) = 5\) instead of
keeping 2: \(\tfrac16(0 + 5 + 3 + 4 + 5 + 6) = \tfrac{23}{6}\).

### Follow-up: other dice, and where to hold
Generalise: the die is fair with faces \(1, \dots,\) `sides`, and the single face `bust` ends the turn with
nothing (every other face is added to the total). Return the expected turn score for a given `hold`, and then
the best place to hold.

```
turn_value_general(hold: int, sides: int, bust: int) -> float
best_hold(sides: int, bust: int) -> int
```
`best_hold` returns the **smallest** `hold` \(\ge 1\) that makes the expected turn score as large as possible.

```
turn_value_general(10, 6, 1) -> 6.8737139918    # the ordinary game again
turn_value_general(3, 3, 3)  -> 1.3703703704    # 37/27: faces 1 and 2 score, a 3 busts
best_hold(3, 3)              -> 3
```
Two neighbouring values of `hold` can give exactly the same expected score (for the three-sided die above,
holding at 4 is exactly as good as holding at 3), so decide ties exactly rather than by comparing rounded
floats, or better, find an argument that needs no search.

### Constraints
- \(1 \le\) `hold` \(\le 500\), \(3 \le\) `sides` \(\le 30\), \(1 \le\) `bust` \(\le\) `sides`
- Values are checked to a relative tolerance of \(10^{-9}\); `best_hold` is an integer and must match exactly.

### What the interviewer is probing
- Do you set up a recursion on the turn total and fill it in from `hold` downwards (or push the distribution
  of the total forwards), minding what happens at and above `hold`?
- Can you find the best threshold by weighing what one more roll stands to gain against what it puts at risk?
- Can you explain why two neighbouring thresholds tie, and why looking one roll ahead is enough?
