---
title: Gambler's Ruin
difficulty: Medium
order: 4
minutes: 25
tags: random walk, first-step analysis, martingale, numerical stability
refs: Zhou, ch. 4.3 and ch. 5.1 (Gambler's ruin problem), ch. 5.2 (Drunk man); Bester, Interview Primer, question 38; Mosteller, problems 35-37 (The cliff-hanger, Gambler's ruin, Bold play vs. cautious play); Conroy, A Collection of Dice Problems, problem 60
---
A token sits on the integers \(0, 1, \dots, n\) and starts at \(i\). At every step it moves up by one with
probability \(p\) and down by one with probability \(1 - p\), independently of everything before. It stops the
first time it stands on \(0\) (ruin) or on \(n\) (win).

Derive, for general \(i\), \(n\) and \(p\), the probability that it stops at \(n\).

```
win_prob(i: int, n: int, p: float) -> float
```

### Example
```
win_prob(1, 3, 2/3)    -> 0.571428...   # 4/7
win_prob(17, 100, 0.5) -> 0.17
win_prob(5, 10, 0.45)  -> 0.268282...   # a 45% game from the middle
```

### Follow-up: how long does it last?
Return the expected number of steps until the token stops.

```
expected_duration(i: int, n: int, p: float) -> float
```

```
expected_duration(17, 100, 0.5) -> 1411.0
expected_duration(1, 3, 2/3)    -> 2.142857...   # 15/7
```

### Conventions
- If \(i = 0\) or \(i = n\) the token has already stopped: `win_prob` is 0 or 1 and the duration is 0.
- \(p = 0\) and \(p = 1\) are allowed; the walk is then deterministic.
- \(p = 1/2\) is tested for both functions.
- For the follow-up, so are values of \(p\) within \(10^{-9}\) of \(1/2\). There the answer still differs from
  the fair one by more than the tolerance, while the textbook expression for \(p \ne 1/2\) subtracts two nearly
  equal numbers and has almost no correct digits left. Compute the duration in a way that survives.

### Constraints
- \(1 \le n \le 100\), \(0 \le i \le n\), \(0 \le p \le 1\)
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you turn "condition on the first step" into a recurrence with two boundary conditions and actually solve it,
  or find the martingale that makes the answer one line?
- Do you treat \(p = 1/2\) as its own case and know both fair answers without deriving them?
- Numerical sense: what happens to your duration formula as \(p \to 1/2\), and what would you compute instead?
