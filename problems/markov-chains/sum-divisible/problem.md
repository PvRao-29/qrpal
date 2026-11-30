---
title: Running Sum Divisible by n
difficulty: Medium
order: 5
minutes: 20
tags: markov chain, modular arithmetic, first-step analysis
refs: Conroy, A Collection of Dice Problems, problem 35
---
You roll a fair die with faces \(1, 2, \dots, s\) again and again and keep a running sum. You stop the first time
the sum is a multiple of \(n\). The sum starts at 0, but that does not count: you must roll at least once.

How many rolls do you expect to make? Work it out for a few small cases, find the pattern, and prove it.

```
expected_rolls_until_divisible(n: int, sides: int) -> float
```

### Example
```
expected_rolls_until_divisible(2, 6) -> 2.0     # every roll leaves the sum even with probability 1/2
expected_rolls_until_divisible(3, 6) -> 3.0     # faces 1..6 cover the residues mod 3 evenly, same argument
```
For \(n = 4\) the faces of a d6 are no longer spread evenly over the residues, the shortcut is gone, and you
need equations.

### Follow-up: in the middle of the game
The answer to the first part hides how uneven the game is along the way. Suppose the running sum is currently
congruent to \(r\) modulo \(n\), with \(r \ne 0\). Return the expected number of **further** rolls until the sum
is a multiple of \(n\).

```
expected_from_residue(n: int, sides: int, r: int) -> float
```

```
expected_from_residue(4, 6, 1) -> 3.92      # 98/25
expected_from_residue(4, 6, 2) -> 3.36      # 84/25
expected_from_residue(4, 6, 3) -> 3.44      # 86/25
expected_from_residue(7, 1, 3) -> 4.0       # a one-sided die adds 1 every roll
```

### Constraints
- \(1 \le n \le 60\), \(1 \le\) sides \(\le 100\). For the follow-up \(n \ge 2\) and \(1 \le r \le n - 1\).
- Face 1 is always on the die, so every residue can be reached from every other and both answers are finite for
  every input.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you reduce the unbounded sum to a finite state (the residue mod \(n\)) and write first-step equations?
- After computing two or three cases, do you look for the reason behind the pattern instead of just reporting it?
- Do you notice that the starting position is special: it behaves like residue 0, but residue 0 is also where
  you stop?
