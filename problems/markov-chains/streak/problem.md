---
title: Waiting for a Streak
difficulty: Medium
order: 3
minutes: 20
tags: markov chain, first-step analysis, expectation
refs: Conroy, A Collection of Dice Problems, problem 2; Zhou, ch. 5.1 (Markov chain)
---
You repeat independent trials, each a success with probability \(p\). How many trials do you expect to make
until you have seen \(k\) successes **in a row**?

Derive the answer for general \(p\) and \(k\), then return it.

```
expected_trials(p: float, k: int) -> float
```

### Example
A fair die, and "success" means rolling a six, so \(p = 1/6\).

```
expected_trials(1/6, 1) -> 6.0     # just a geometric wait
expected_trials(1/6, 2) -> 42.0    # two sixes in a row
expected_trials(0.5, 3) -> 14.0    # HHH with a fair coin
```

### Follow-up: any face will do
Now roll a fair \(n\)-sided die until **any** face has come up \(k\) times in a row (for \(k = 2\): until a roll
repeats the one before it). Return the expected number of rolls.

```
expected_rolls_any_face(n: int, k: int) -> float
```

```
expected_rolls_any_face(6, 2) -> 7.0
expected_rolls_any_face(2, 3) -> 7.0    # HHH or TTT
```

### Constraints
- \(0 < p \le 1\), \(1 \le k \le 40\), \(1 \le n \le 100\)
- Answers are checked to a relative tolerance of \(10^{-9}\), so use a closed form or an exact recursion, not a
  simulation. With \(p = 1\) the answer is exactly \(k\).

### What the interviewer is probing
- Do you set up states ("current streak length") and condition on the next trial, instead of guessing?
- Can you explain why 42 is so much larger than \(6 \times 6 = 36\)?
- Do you see that the follow-up is the same chain with a free first roll, rather than starting over?
