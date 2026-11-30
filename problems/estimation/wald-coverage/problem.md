---
title: Does 95% Mean 95%?
difficulty: Hard
order: 12
minutes: 45
tags: coverage, confidence interval, binomial, numerical stability
refs: MIT Quant Bible, §3.2 (Confidence Intervals)
---
The **Wald interval** for a binomial proportion, from \(k\) successes in \(n\) trials, is
\(\big[\hat p - z\sqrt{\hat p(1-\hat p)/n},\ \hat p + z\sqrt{\hat p(1-\hat p)/n}\big]\) with \(\hat p = k/n\) (closed, not clipped;
it is a single point when \(k = 0\) or \(k = n\)). Its nominal level is that of \(z\): 95% for \(z = 1.96\).

Its true **coverage** at a given \(p\) is the probability, when \(k \sim \text{Binomial}(n, p)\), that the interval contains
\(p\). Compute it exactly, as a sum over the outcomes, not by simulation.

Then find the **worst coverage** over a range of \(p\): the infimum of the coverage over \(p \in [p_{lo}, p_{hi}]\). The
coverage jumps as \(p\) crosses an interval endpoint, so the infimum need not be attained; return it anyway.

```
wald_coverage(n: int, p: float, z: float) -> float
worst_wald_coverage(n: int, z: float, p_lo: float, p_hi: float) -> float
```

### Example
```
wald_coverage(10, 0.5, 1.96)            -> 0.890625      # outcomes 3..7 cover 1/2
wald_coverage(100, 0.05, 1.96)          -> 0.8774628
wald_coverage(1, 0.3, 1.96)             -> 0.0
worst_wald_coverage(10, 1.96, 0.1, 0.9) -> 0.6496866
```

### Follow-up: the score interval
Return the exact coverage of the **score** (Wilson) interval: \(p\) is covered by outcome \(k\) when
\(|\hat p - p| \le z\sqrt{p(1-p)/n}\).

```
score_coverage(n: int, p: float, z: float) -> float
```

```
score_coverage(10, 0.5, 1.96)    -> 0.9785156
score_coverage(100, 0.05, 1.96)  -> 0.9658912
```

### Constraints
- `wald_coverage` and `score_coverage`: \(1 \le n \le 2 \times 10^5\), \(0 < p < 1\) (as close to 0 or 1 as \(10^{-9}\)),
  \(1 \le z \le 3\). `worst_wald_coverage`: \(n \le 1000\), \(0 < p_{lo} < p_{hi} < 1\).
- Some coverages are as small as \(10^{-4}\) and must be right to the relative tolerance; binomial coefficients of
  \(n = 10^5\) overflow a double, and differences of `lgamma` values near \(10^6\) keep only about nine digits.
- No test puts \(p\) within \(10^{-9}\) of an interval endpoint. Answers are checked to a relative tolerance of
  \(10^{-9}\).

### What the interviewer is probing
- Can you turn "coverage" into an exact finite sum, and see which outcomes cover a given \(p\) (a run of integers)?
- Can you reason about a piecewise-smooth function with jumps, and locate its infimum without a grid?
- Do you know that the Wald interval undercovers, badly near 0 and 1, and what to use instead?
