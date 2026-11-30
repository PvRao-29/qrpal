---
title: The Longest Run
difficulty: Hard
order: 12
minutes: 40
tags: runs, recursion, numerical stability
refs: Conroy, A Collection of Dice Problems, problem 18
---
You make \(n\) independent trials, each a success with probability \(p\). Return the probability that somewhere
among them there is a run of **at least** \(r\) successes in a row.

```
prob_run(n: int, r: int, p: float) -> float
```

### Example
Roll a fair die and call a six a success, so \(p = 1/6\).

```
prob_run(5, 3, 1/6)     -> 0.0123456790...     # 1/81
prob_run(6, 3, 1/6)     -> 0.0162037037...     # 7/432
prob_run(100, 10, 1/6)  -> 1.25690042984e-06   # ten sixes in a row somewhere in a hundred rolls
prob_run(60, 40, 0.1)   -> 1.9e-39
```

Two things make this harder than it looks.

- **The answer is often tiny, and it is checked to a relative tolerance with no absolute floor.** For
  `prob_run(60, 40, 0.1)` you must return \(1.9 \times 10^{-39}\), not `0.0`. Working out the chance of "no
  run" and subtracting it from 1 throws the answer away.
- **The inputs are large.** \(n\) goes up to \(10^5\) with \(r\) in the tens of thousands, so a method that
  costs \(n \times r\) steps will not finish. Aim for work proportional to \(n\).

### Follow-up: how long is the longest run?
Return the expected length of the longest run of consecutive successes in \(n\) trials (the length is 0 when
there is no success at all).

```
expected_longest_run(n: int, p: float) -> float
```

```
expected_longest_run(3, 0.5)   -> 1.375         # HHH: 3; HHT, THH: 2; HTH, HTT, THT, TTH: 1; TTT: 0
expected_longest_run(10, 0.5)  -> 2.798828125   # 1433/512
```

### Constraints
- `prob_run`: \(1 \le n \le 10^5\), \(1 \le r \le 10^5\), \(0 \le p \le 1\). If \(r > n\) the answer is 0.
- `expected_longest_run`: \(1 \le n \le 2000\), \(0 \le p \le 1\).
- Answers are checked to a relative tolerance of \(10^{-9}\) and **no** absolute tolerance. No test has a
  non-zero answer below \(10^{-250}\), so ordinary floats are enough if nothing is cancelled.
- The whole test run has 20 seconds.

### What the interviewer is probing
- Can you find a decomposition (or a state) that turns "a run somewhere" into a recursion, and say exactly why
  each factor in it is there?
- Do you know which floating-point operations are safe? Adding non-negative terms keeps relative accuracy;
  subtracting nearly equal numbers destroys it.
- For the follow-up: do you turn an expectation of a maximum into a sum of tail probabilities instead of
  hunting for its distribution?
