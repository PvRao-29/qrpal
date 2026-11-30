---
title: Threes
difficulty: Hard
order: 14
minutes: 45
tags: optimal stopping, dynamic programming, dice
refs: Conroy, A Collection of Dice Problems, problem 67
---
In the dice game Threes you want the **lowest** total you can get. You start with `dice` fair six-sided dice
in hand and roll them all. After every roll you must set aside **at least one** of the dice just rolled, and you
may set aside more, up to all of them. Dice set aside are final. You then roll the dice still in hand, and so
on, until every die has been set aside.

Your total is the sum of the faces set aside, except that a **3 counts as zero**. Every other face counts its
value. So the best possible total is 0 (all threes) and the worst is six times the number of dice.

Return the expected total when you play to make it as small as possible.

```
threes_value(dice: int) -> float
```

### Example
```
threes_value(1) -> 3.0             # no choice: (1 + 2 + 0 + 4 + 5 + 6) / 6
threes_value(2) -> 4.3888888889    # 79/18
threes_value(5) -> 6.2539785259    # the game is usually played with five dice
```
With two dice you must keep one, and it should be the one that counts less. The other die may be kept or
rolled again on its own, which costs 3 on average, so keep it if it counts less than 3: a 3, a 1 or a 2.
Averaging over the 36 rolls gives \(\tfrac{79}{18}\).

A sample game with five dice: you roll 3-1-6-4-3 and keep the two threes (total 0). The other three dice come
up 2-2-5; you keep one 2 (total 2). The last two come up 3-6; you keep the 3 and roll the 6 again, getting a 1.
Final total 3.

### Follow-up: which dice do you keep?
Given the roll you have just made (all the dice that were in hand, in any order), return the faces you should
set aside under optimal play, in increasing order of face.

```
best_keep(roll: list[int]) -> list[int]
```

```
best_keep([6, 5])          -> [5]             # one die must go; roll the 6 again
best_keep([4, 3, 6, 3, 5]) -> [3, 3]
best_keep([3, 3, 2, 2])    -> [2, 2, 3, 3]    # keep everything
best_keep([3, 2, 2, 2])    -> [3]             # roll all three 2s again
```
If two choices were exactly as good you would return the one that sets aside fewer dice, but for the rolls
tested the best choice is unique, and it beats the runner-up by more than 0.15 in expected total.

### Stretch: a bigger hand
(Optional; the stretch tests run only on Submit.) The same `threes_value`, for up to 15 dice. There are
\(6^{15} \approx 4.7 \times 10^{11}\) ordered rolls of 15 dice, far too many to list, so you need a way of
averaging over rolls that does not visit them one by one.

### Constraints
- Main tests and follow-up: \(1 \le\) `dice` \(\le 7\); `roll` has 1 to 7 faces, each from 1 to 6.
- Stretch: \(8 \le\) `dice` \(\le 15\).
- Values are checked to a relative tolerance of \(10^{-9}\); `best_keep` must match exactly.
- The whole test run has 20 seconds. Listing every ordered roll is fine for 7 dice if you compute each hand
  size once and remember it.

### What the interviewer is probing
- Do you see that dice already set aside are sunk, so the state is just the number of dice still in hand?
- Do you price each option against the value of the smaller game it leaves, not against one die's average of
  3? (When is a 1 or a 2 worth keeping?)
- Can you organise the average over rolls: sorted rolls, each counted with the number of orders that produce
  it?
