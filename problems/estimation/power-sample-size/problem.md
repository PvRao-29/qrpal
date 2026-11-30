---
title: How Many Observations?
difficulty: Medium
order: 9
minutes: 20
tags: power, sample size, hypothesis test, normal distribution
---
You will collect \(n\) independent observations with known standard deviation \(\sigma\) and test
\(H_0: \mu = 0\) with the **two-sided** z-test at level \(\alpha\): reject when \(|\bar x|\sqrt n/\sigma \ge z_{1-\alpha/2}\),
the upper \(\alpha/2\) point of the standard normal.

1. Return the test's **power** when the true mean is \(\delta\): the probability of rejecting, counting rejections
   in **both** directions.
2. Return the smallest integer \(n \ge 1\) whose power (as defined in 1, both tails) is at least the target.

```
power_two_sided(delta: float, sigma: float, n: int, alpha: float) -> float
sample_size(delta: float, sigma: float, alpha: float, power: float) -> int
```

`statistics.NormalDist` (standard library) gives \(\Phi\) and its inverse.

### Example
```
power_two_sided(0.0, 1.0, 100, 0.05)   -> 0.05
power_two_sided(1.0, 1.0, 1, 0.05)     -> 0.1700750
sample_size(0.5, 1.0, 0.05, 0.8)       -> 32
sample_size(0.1, 1.0, 0.05, 0.8)       -> 785
```

### Follow-up: two traps
**(a)** A common shortcut picks \(n\) so that the *expected* effect would be just significant: the smallest \(n\)
with \(|\delta|\sqrt n/\sigma \ge z_{1-\alpha/2}\). Return that \(n\) and the power it actually has.

**(b)** Two independent groups of \(n\) observations each (same known \(\sigma\)), testing whether their means differ,
two-sided at level \(\alpha\), when the true difference is \(\delta\). Return the smallest \(n\) **per group** with power at
least the target.

```
significance_n(delta: float, sigma: float, alpha: float) -> list       # [n, power]
sample_size_two_groups(delta: float, sigma: float, alpha: float, power: float) -> int
```

```
significance_n(0.5, 1.0, 0.05)                -> [16, 0.5160053]
sample_size_two_groups(0.5, 1.0, 0.05, 0.8)   -> 63
```

### Constraints
- \(\delta \ne 0\) wherever a sample size is asked for (it may be negative); \(10^{-5} \le |\delta|/\sigma \le 5\);
  \(10^{-10} \le \alpha \le 0.1\); \(\alpha <\) target power \(\le 0.999999\).
- Sample sizes are compared exactly. Some are near \(10^{11}\), and some targets sit just above \(\alpha\): in both
  regimes the far tail moves the answer. No test has the power within \(10^{-12}\) of the target at the answer.
- Powers are checked to a relative tolerance of \(10^{-9}\). At \(\alpha = 10^{-10}\) the number \(1 - \alpha/2\) has
  already lost six of \(\alpha/2\)'s digits, so get the critical value without forming it.

### What the interviewer is probing
- Can you write the power of a test as a probability under the alternative, and invert it to a sample size?
- Do you know where \((z_{1-\alpha/2} + z_{1-\beta})^2\) comes from, and when it is not exactly the answer?
- Do you know that "big enough to be significant if the effect is real" means a coin flip?
