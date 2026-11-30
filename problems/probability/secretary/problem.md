---
title: The Best of n, Seen One at a Time
difficulty: Hard
order: 13
minutes: 40
tags: optimal stopping, symmetry, backward induction
refs: Mosteller, problem 47 (Choosing the largest dowry) and problem 48 (Choosing the largest random number)
---
\(n\) candidates arrive one at a time, in an order that is uniformly random among all \(n!\) orders. No two are
equally good. When a candidate arrives you learn only how they compare with the candidates you have already
seen, and you must accept or reject on the spot. A rejected candidate is gone for good, and accepting ends the
process. You win only if you accept **the best of all \(n\)**.

You play a cutoff rule with parameter \(r\): reject the first \(r - 1\) candidates whatever they are, then
accept the first candidate who is better than **every** candidate before them. If no such candidate ever turns
up, you accept nobody and lose. (With \(r = 1\) you accept the first candidate.)

```
success_prob(n: int, r: int) -> float    # P(you win) with cutoff r
best_cutoff(n: int) -> list              # [r, P(you win)] for the best r; the smallest such r if several tie
```

### Example
```
success_prob(3, 2)   -> 0.5          # of the 6 orders, 132, 213 and 231 win (3 = best)
success_prob(10, 1)  -> 0.1          # taking the first candidate is a blind guess
success_prob(4, 2)   -> 0.45833...   # 11/24
best_cutoff(3)       -> [2, 0.5]
best_cutoff(100)     -> [38, 0.37104...]
```

### Follow-up: when you can see the values
Now you are shown \(n\) independent Uniform(0, 1) numbers one at a time. After each one you either keep it, which
ends the game and pays you that number, or discard it for good. If you discard the first \(n - 1\) you must keep
the last. This time the goal is to maximise the **expected value** of the number you keep.

The best rule is a list of thresholds: keep the current number exactly when it is at least the threshold for
its position.

```
stopping_value(n: int) -> float    # expected value of the number you keep under the best rule
thresholds(n: int) -> list         # the n thresholds in order of arrival; the last one is 0.0
```

```
stopping_value(1) -> 0.5
stopping_value(2) -> 0.625
thresholds(3)     -> [0.625, 0.5, 0.0]
```

### Constraints
- `success_prob` and `best_cutoff`: \(1 \le r \le n \le 10^5\). `stopping_value`: \(1 \le n \le 10^5\).
  `thresholds`: \(1 \le n \le 1000\).
- Answers are checked to a relative tolerance of \(10^{-9}\), and the \(r\) returned by `best_cutoff` must be
  exact. No test is a knife edge: at the best \(r\) the success probability beats both neighbours by more than
  \(5 \times 10^{-10}\) (apart from the tie at \(n = 2\)), so ordinary floats can tell them apart.
- The tests include `best_cutoff(40000)`: evaluating every \(r\) from scratch is too slow.

### What the interviewer is probing
- Can you compute the success probability by conditioning on where the best candidate sits, and say in one
  sentence when the rule is still waiting at that moment?
- Do you find the best cutoff from the difference between neighbouring values of \(r\), and see where \(1/e\)
  comes from?
- In the follow-up, do you work backwards from the last draw and compare each number with the value of the
  game that remains, rather than with a fixed benchmark?
