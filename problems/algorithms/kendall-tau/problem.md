---
title: Kendall's Tau
difficulty: Hard
order: 13
minutes: 40
tags: divide and conquer, rank correlation, merge sort
refs: MIT Quant Bible, §5.1 (Spearman rank correlation as the alternative to Pearson); Bester, Interview Primer, question 26 (merge sort)
---
You have a signal value and the return that followed it, for \(n\) observations. Pearson correlation is thrown
around by a handful of extreme returns; a **rank** correlation asks only whether a larger signal tends to go with
a larger return. Kendall's tau is the most direct one: take every pair of observations and ask whether they are
ordered the same way by both variables.

A pair \(i \ne j\) is **concordant** if \((x_i - x_j)(y_i - y_j) > 0\) and **discordant** if it is \(< 0\). With \(C\)
concordant and \(D\) discordant pairs,

$$\tau = \frac{C - D}{\binom{n}{2}} .$$

```
kendall_tau(x: list, y: list) -> float
```

In this part no value repeats within `x` and none repeats within `y`. Return `None` if there are fewer than two
observations. There are \(n(n-1)/2\) pairs, and \(n\) is 100,000: you need \(O(n \log n)\).

### Example
```
kendall_tau([1, 2, 3, 4, 5], [3, 1, 2, 5, 4]) -> 0.4
```
The discordant pairs are the ones whose \(y\) values are out of order: (3, 1), (3, 2) and (5, 4). So \(D = 3\),
\(C = 7\) and \(\tau = 4/10\).

### Follow-up: ties (tau-b)
Real signals are bucketed and real returns are rounded, so values repeat. A pair tied in \(x\) or in \(y\) is
neither concordant nor discordant. Tau-b rescales for the pairs that could not be ordered:

$$\tau_b = \frac{C - D}{\sqrt{(n_0 - n_1)(n_0 - n_2)}}, \qquad n_0 = \binom{n}{2},$$

where \(n_1\) is the number of pairs with \(x_i = x_j\) and \(n_2\) the number of pairs with \(y_i = y_j\) (a pair
tied in both is counted in each).

```
kendall_tau_b(x: list, y: list) -> float
```

Return `None` if \(n < 2\) or if the denominator is zero (one of the variables is constant). Without ties this is
the same number as `kendall_tau`.

```
kendall_tau_b([1, 1, 2, 3], [1, 2, 2, 3]) -> 0.8
# pairs: 4 concordant, 0 discordant, one tied in x only, one tied in y only;  4 / sqrt((6 - 1)(6 - 1))
```

### Constraints
- `len(x) == len(y)`, up to 100,000; values are integers or floats.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) near zero).
- Looping over all pairs is about \(5 \times 10^9\) steps on the largest tests and will not finish.

### What the interviewer is probing
- Can you reduce "count discordant pairs" to a classical counting problem on one sequence?
- Do you know how a merge sort counts as it merges, and why the merge step sees every out-of-order pair exactly
  once?
- With ties: can you get \(C - D\) without ever enumerating pairs, by counting the tied pairs of each kind and
  choosing the sort order so that ties do not pollute the count?
