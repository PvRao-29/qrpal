---
title: Geometric Series
difficulty: Easy
order: 2
minutes: 10
tags: series, geometric series, discounting
refs: Conroy, A Collection of Dice Problems, Appendix B (Handy Series Formulas); Bester, Interview Primer, Appendix C (Crib sheet)
---
A geometric series multiplies by the same ratio \(r\) at every step. It is behind every "repeat until it works"
expectation and every discounted cash flow, so derive its three standard sums once and keep them.

**First \(n\) terms.** Return \(a + ar + ar^2 + \dots + ar^{n-1}\) (that is \(n\) terms; the sum is 0 for
\(n = 0\)). It must work for every real \(r\), including \(r = 1\).

```
geometric_sum(a: float, r: float, n: int) -> float
```

**All the terms.** Return \(\sum_{k=0}^{\infty} a r^k\), or `None` if the series does not converge
(\(|r| \ge 1\)).

```
geometric_total(a: float, r: float) -> float
```

**Weighted by position.** Return \(\sum_{k=1}^{\infty} k\,r^k = r + 2r^2 + 3r^3 + \dots\), or `None` if
\(|r| \ge 1\).

```
weighted_geometric(r: float) -> float
```

### Example
```
geometric_sum(1, 2, 10)    -> 1023.0     # 1 + 2 + 4 + ... + 512
geometric_sum(3, 1, 7)     -> 21.0
geometric_total(1, 0.5)    -> 2.0        # 1 + 1/2 + 1/4 + ...
geometric_total(1, -1)     -> None
weighted_geometric(0.5)    -> 2.0        # 1/2 + 2/4 + 3/8 + ...
```

### Follow-up: what a stream of payments is worth
Money received \(k\) periods from now is worth \(1/(1+\text{rate})^k\) of its face value today, where `rate` is
the interest rate per period.

An **annuity** pays `payment` at the **end** of each of the next \(n\) periods (the first payment is one period
from now). A **perpetuity** pays `payment` at the end of every period forever. Return their present values:

$$\text{annuity} = \sum_{k=1}^{n} \frac{\text{payment}}{(1+\text{rate})^k}, \qquad
\text{perpetuity} = \sum_{k=1}^{\infty} \frac{\text{payment}}{(1+\text{rate})^k}.$$

```
annuity_pv(payment: float, rate: float, n: int) -> float
perpetuity_pv(payment: float, rate: float) -> float       # None if rate <= 0 (the sum is infinite)
```

```
annuity_pv(100, 0.05, 10) -> 772.1734929...
annuity_pv(100, 0, 10)    -> 1000.0
perpetuity_pv(5, 0.04)    -> 125.0
```

### Constraints
- \(a \ne 0\), \(|r| \le 3\), \(0 \le n \le 60\). `payment` \(> 0\), \(0 \le \text{rate} \le 1\) for the annuity
  (any rate for the perpetuity), \(0 \le n \le 600\).
- Answers are checked to a relative tolerance of \(10^{-9}\). Apart from \(r = 1\) and `rate` \(= 0\) exactly, no
  test puts \(r\) within 0.001 of 1 or a positive rate below \(10^{-4}\), so the closed forms are numerically safe.

### What the interviewer is probing
- Can you derive the finite sum (multiply by \(r\), subtract) instead of half-remembering where the \(n\) goes?
- Do you handle \(r = 1\) and say exactly when the infinite sum exists?
- Do you know the differentiation trick that turns \(\sum r^k\) into \(\sum k r^k\)?
