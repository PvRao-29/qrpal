---
title: Drop Dead
difficulty: Medium
order: 8
minutes: 20
tags: first-step analysis, recursion, dice
refs: Conroy, A Collection of Dice Problems, problem 66
---
You start with `dice` fair six-sided dice and a score of 0. On each throw you roll every die you still have.

- If **no** die shows a 2 or a 5, add the total of the dice just thrown to your score. You keep all the dice
  and throw again.
- If **any** die shows a 2 or a 5, the throw scores nothing. Every die showing a 2 or a 5 is dead and is put
  away for good; you throw again with the dice that are left.

The game ends when the last die is dead. Return the expected final score.

```
expected_score(dice: int) -> float
```

### Example
```
expected_score(1) -> 7.0
expected_score(2) -> 11.2             # 56/5
expected_score(5) -> 16.0646622024    # the game is usually played with five dice
```
With one die, a throw ends the game with probability \(\tfrac13\). Otherwise it shows 1, 3, 4 or 6, which
average 3.5, and you are back where you started: \(x = \tfrac23(3.5 + x)\), so \(x = 7\).

A sample game with three dice: 4-6-1 scores 11; 3-5-5 scores nothing and two dice die; the last die then
shows 6, 3 and 2, adding 9. Final score 20.

### Follow-up: other dice, other deadly faces
Now the dice are fair with faces \(1, \dots,\) `sides`, and `dead` lists the faces that kill a die (in the usual
game `sides = 6` and `dead = [2, 5]`). The rules are otherwise the same.

```
expected_score_general(dice: int, sides: int, dead: list[int]) -> float
```

```
expected_score_general(5, 6, [2, 5])             -> 16.0646622024
expected_score_general(1, 6, [6])                -> 15.0
expected_score_general(2, 2, [2])                -> 1.3333333333    # two-sided dice: a 1 is safe, a 2 is dead
expected_score_general(2, 6, [1, 2, 3, 4, 5, 6]) -> 0.0             # nothing can ever be scored
```

### Constraints
- \(1 \le\) `dice` \(\le 40\), \(1 \le\) `sides` \(\le 20\)
- `dead` holds between 1 and `sides` distinct faces, so the game always ends.
- Answers are checked to a relative tolerance of \(10^{-9}\): solve the expectation exactly, do not simulate.

### What the interviewer is probing
- Do you pick the right state (how many dice are still alive) and see that a throw either returns you to the
  same state or moves you to a smaller one?
- Can you handle a state that refers to itself, by solving for it?
- Can you say, without computing, why going from five dice to fifty barely changes the answer?
