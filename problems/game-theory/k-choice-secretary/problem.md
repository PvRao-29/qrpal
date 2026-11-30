---
title: The Secretary Problem with k Picks
difficulty: Medium
order: 12
minutes: 25
tags: optimal stopping, backward induction, dynamic programming
---
\(n\) candidates arrive one at a time in a uniformly random order; no two are equally good. When a candidate
arrives you learn only how they rank among those seen so far, and you must accept or reject on the spot (a rejected
candidate is gone). You may accept up to \(k\) candidates in all, and you **win** if the best of all \(n\) is among
the ones you accepted.

```
win_probability(n: int, k: int) -> float     # P(win) under the best strategy
thresholds(n: int, k: int) -> list           # [t_1, ..., t_k]
```

Call a candidate a **leader** if they are better than everyone before them (the first candidate is a leader). Only
leaders are worth accepting, and the best strategy has the form: with \(j\) acceptances left, accept a leader at
position \(m\) (1-based) exactly when \(m \ge t_j\). `thresholds` returns \(t_j\) for \(j = 1, \dots, k\): the smallest
position at which accepting a leader is **at least as good** as passing, with \(j\) acceptances left.

### Example
```
win_probability(3, 1)    -> 0.5
win_probability(4, 1)    -> 0.4583333333       # 11/24
win_probability(3, 2)    -> 0.8333333333       # 5/6
win_probability(5, 5)    -> 1.0
thresholds(4, 1)         -> [2]
thresholds(2, 1)         -> [1]                # a tie at position 1: accepting counts as at least as good
```
With \(n = 3\) and two picks: accept the first candidate, then accept the next leader. The best candidate is
missed only when it comes last and the second candidate was a leader too (so both picks were used): the order
(worst, middle, best), one order in six.

### Constraints
- `win_probability`: \(1 \le n \le 10^4\), \(1 \le k \le 10\); checked to a relative tolerance of \(10^{-9}\).
- `thresholds`: \(1 \le n \le 300\), \(1 \le k \le 5\); exact integers. Ties between accepting and passing are exact
  coincidences of rational numbers: decide them exactly.

### What the interviewer is probing
- Can you set up a dynamic programme over (position, acceptances left, whether the current leader is held) and see
  why the history beyond that does not matter?
- Do you use the fact that the relative rank of each new arrival is independent of the past, and that a leader at
  position \(m\) is the overall best with probability \(m/n\)?
- Can you explain why more picks lower the thresholds, and what happens as \(n \to \infty\)?
