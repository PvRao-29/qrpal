---
title: The Locomotive Problem
difficulty: Medium
order: 2
minutes: 20
tags: estimation, maximum likelihood, bias, order statistics
refs: Mosteller, problem 41 (The locomotive problem); Zhou, ch. 4.6 (Order statistics: Expected value of max and min)
---
A railway numbers its locomotives \(1, 2, \dots, N\), and you do not know \(N\). You note the serial numbers
of \(k\) different locomotives; assume every set of \(k\) of them was equally likely to be the one you saw
(sampling without replacement). How many locomotives does the railway own?

Return two estimates of \(N\), in this order:

1. the **maximum-likelihood** estimate;
2. the **unbiased** estimate that depends on the sample only through its largest serial number (and \(k\)).
   There is exactly one such estimator: its expected value equals \(N\) for every \(N \ge k\).

```
estimate_n(serials: list) -> list      # [mle, unbiased]
```

### Example
```
estimate_n([60])             -> [60, 119.0]
estimate_n([19, 40, 42, 60]) -> [60, 74.0]
```

Seeing more locomotives with the same maximum pulls the unbiased estimate down toward the maximum.

### Follow-up: the continuous version
Now the data are \(n\) independent draws from the uniform distribution on \((0, \theta)\) with \(\theta\)
unknown.

```
expected_sample_max(n: int, theta: float) -> float     # E[largest of the n draws]
unbiased_theta(xs: list) -> float                      # c * max(xs), with c chosen so the estimate is unbiased
```

```
expected_sample_max(9, 10.0)    -> 9.0
unbiased_theta([0.2, 0.9, 0.5]) -> 1.2
```

### Constraints
- `serials` holds \(k \ge 1\) distinct positive integers in any order; the largest is at most \(10^6\).
- \(1 \le n \le 1000\), \(\theta > 0\), and `xs` holds \(n \ge 1\) positive numbers.
- The maximum-likelihood estimate is an integer; the other answers are checked to a relative tolerance of
  \(10^{-9}\).

### What the interviewer is probing
- Can you write down the likelihood of the sample as a function of \(N\) and see where it peaks?
- Can you find the distribution (or just the mean) of the sample maximum, and turn it into a bias correction?
- Do you understand that "unbiased" and "smallest error" are different goals, and can you compare the two
  estimators by mean squared error?
