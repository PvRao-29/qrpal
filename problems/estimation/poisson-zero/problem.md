---
title: Improving a Crude Estimator
difficulty: Medium
order: 7
minutes: 25
tags: rao-blackwell, sufficient statistic, cramer-rao bound, poisson, numerical stability
---
You count events in \(n\) independent equal intervals: \(X_1, \dots, X_n \sim \text{Poisson}(\lambda)\). You want
the probability that an interval has **no** events, \(e^{-\lambda}\).

A crude unbiased estimator is \(1\{X_1 = 0\}\): look at the first interval only. It throws away almost everything.
**Rao-Blackwellise** it: replace it by its conditional expectation given the sufficient statistic
\(T = \sum X_i\). Return that estimate for a given sample.

```
rb_zero(xs: list) -> float
```

Then return the exact variances, as functions of \(\lambda\) and \(n\), of the crude estimator and of the
Rao-Blackwellised one, and the Cramér-Rao lower bound for unbiased estimators of \(e^{-\lambda}\) from \(n\)
observations.

```
zero_estimator_variances(lam: float, n: int) -> list    # [crude, rao_blackwell, cramer_rao]
```

Return `None` from `rb_zero` for an empty sample.

### Example
```
rb_zero([1, 0])                    -> 0.5
rb_zero([2, 1, 0, 3])              -> 0.1779785       # (3/4)^6
zero_estimator_variances(2.0, 10)  -> [0.1170196, 0.0040551, 0.0036631]
```

### Follow-up: any count
Return the Rao-Blackwellised estimate of \(P(X = k) = e^{-\lambda}\lambda^k/k!\), starting from \(1\{X_1 = k\}\).
Return `None` for an empty sample.

```
rb_pk(xs: list, k: int) -> float
```

```
rb_pk([2, 1, 0, 3], 1)   -> 0.3559570
rb_pk([1, 0, 2], 4)      -> 0.0
```

### Constraints
- Up to 1000 observations, totals up to \(10^6\); \(10^{-10} \le \lambda \le 300\) and \(1 \le n \le 10^{12}\) in
  `zero_estimator_variances`.
- Some variances involve \(1 - e^{-\lambda}\) at \(\lambda = 10^{-10}\) or \(e^{\lambda/n} - 1\) at \(n = 10^{9}\) and more,
  and some estimates involve binomial coefficients with tens of thousands of digits. Both must come out right.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you know what Rao-Blackwell does, and can you compute a conditional distribution given a sufficient statistic?
- Can you get exact variances from a probability generating function, and compare them with the Cramér-Rao bound?
- Do you know why the result is the best unbiased estimator (completeness), and that the plug-in \(e^{-\bar x}\) is
  biased?
