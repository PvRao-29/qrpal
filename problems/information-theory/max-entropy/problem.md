---
title: Maximum Entropy with a Known Mean
difficulty: Medium
order: 8
minutes: 20
tags: maximum entropy, exponential tilting, root finding
---
All you know about a quantity that takes the values \(0, 1, \dots, n\) (the number of fills in a minute, the number
of up-ticks in \(n\) trades) is its mean \(m\). The **maximum-entropy** principle picks, among all distributions
consistent with what you know, the one with the largest entropy \(H(p) = -\sum_k p_k \ln p_k\): the least committal
one. Find it:

$$\max_{p}\; -\sum_{k=0}^{n} p_k\ln p_k \quad\text{subject to}\quad \sum_k p_k = 1,\quad \sum_k k\,p_k = m,\quad p_k \ge 0.$$

Derive its form with Lagrange multipliers, then compute it. There is a one-dimensional equation to solve
numerically; say why it has exactly one root.

```
maxent_mean(n: int, m: float) -> list          # [p_0, p_1, ..., p_n]
```

### Example
```
maxent_mean(1, 0.3)  -> [0.7, 0.3]
maxent_mean(2, 1.0)  -> [0.3333333, 0.3333333, 0.3333333]
maxent_mean(2, 0.5)  -> [0.6162041, 0.2675919, 0.1162041]
maxent_mean(3, 3.0)  -> [0.0, 0.0, 0.0, 1.0]
```

### Follow-up: tilting scenarios toward a view
A risk model holds \(N\) historical scenarios with returns `values[j]` and prior weights `prior[j]` (positive,
summing to 1). You want new weights \(p\) whose expected return is your view \(m\), changing the prior as little as
possible in relative entropy:

$$\min_p\; D(p\,\|\,\text{prior}) = \sum_j p_j \ln\frac{p_j}{\text{prior}_j} \quad\text{subject to}\quad \sum_j p_j = 1,\quad \sum_j p_j\,\text{values}_j = m.$$

Return the weights, or `None` if no weights can have mean \(m\). If \(m\) equals the smallest (largest) value,
the only feasible weights sit on the scenarios with that value: return the prior's weights on them, renormalised.
(The first part is the special case of a uniform prior.)

```
tilt_to_mean(values: list, prior: list, m: float) -> list
```
```
tilt_to_mean([-1, 1], [0.5, 0.5], 0.2)                    -> [0.4, 0.6]
tilt_to_mean([-1, 0, 2], [0.2, 0.5, 0.3], 0.5)            -> [0.1783213, 0.4825180, 0.3391607]
tilt_to_mean([1, 3, 3, 2], [0.1, 0.2, 0.3, 0.4], 3.0)    -> [0.0, 0.4, 0.6, 0.0]
```

### Constraints
- \(0 \le n \le 1000\), \(0 \le m \le n\). Follow-up: \(1 \le N \le 250\), values within \(\pm 10\), any \(m\).
- Every probability is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).
- Some tests put \(m\) within \(10^{-6}\) of an end of the range, with \(n\) up to 1000. Compute the weights so that
  nothing overflows, and the mean so that it keeps its relative accuracy when it is tiny: measure it from the
  nearer end of the range.

### What the interviewer is probing
- Can you derive the exponential-family form from the Lagrangian, and recognise the distribution you get on
  \(\{0, 1, 2, \dots\}\) (and on \([0, \infty)\))?
- Do you see why the mean is a monotone function of the multiplier (its derivative is a variance), so the
  constraint has one solution and bisection is safe?
- Can you explain minimum relative entropy as "the smallest change to a prior that fits a view", and what it does
  to the tails of a return distribution?
