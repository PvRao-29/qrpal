---
title: Median or Mean?
difficulty: Medium
order: 6
minutes: 20
tags: asymptotic relative efficiency, robust statistics, estimation, order statistics
---
For a sample from a distribution symmetric about \(m\), both the sample mean and the sample median estimate
\(m\) without bias. Which is more precise depends on the shape. The **asymptotic relative efficiency** of the
median with respect to the mean is the limit of

$$\frac{\mathrm{Var}(\text{sample mean})}{\mathrm{Var}(\text{sample median})} \quad \text{as } n \to \infty,$$

the ratio of the sample sizes the mean and the median need for the same precision. Above 1, the median wins.

For a density \(f\) with variance \(\sigma^2\), the sample median of \(n\) points has asymptotic variance
\(\frac{1}{4nf(m)^2}\). Use it for two families.

1. A **contaminated normal**: with probability \(1 - \varepsilon\) a draw is \(N(0, 1)\), with probability
   \(\varepsilon\) it is \(N(0, k^2)\).
2. A **Student t** with \(\nu\) degrees of freedom, density \(\frac{\Gamma(\frac{\nu+1}{2})}{\sqrt{\nu\pi}\,\Gamma(\frac{\nu}{2})}\big(1 + \frac{t^2}{\nu}\big)^{-\frac{\nu+1}{2}}\)
   and variance \(\frac{\nu}{\nu - 2}\) for \(\nu > 2\). Return `None` when \(\nu \le 2\) (the mean's variance is
   infinite).

```
are_contaminated(eps: float, k: float) -> float
are_student_t(nu: float) -> float
```

### Example
```
are_contaminated(0.0, 3.0)   -> 0.6366198     # 2/pi: at the normal the mean wins
are_contaminated(0.1, 3.0)   -> 0.9982198     # 10% of draws three times wider: nearly even
are_student_t(3)             -> 1.6211389     # 16/pi^2
are_student_t(2)             -> None
```

### Follow-up: when does the median win?
For a given width ratio \(k\), return the smallest contamination \(\varepsilon \in (0, 1)\) at which the median is at
least as efficient as the mean (ARE \(\ge 1\)), or `None` if there is none.

```
breakeven_contamination(k: float) -> float
```

```
breakeven_contamination(3.0) -> 0.1005920
breakeven_contamination(2.0) -> None
```

### Constraints
- \(0 \le \varepsilon < 1\), \(0.01 \le k \le 10^4\); \(\nu\) between 1 and \(10^{12}\) (not necessarily an integer).
- Some tests have \(\nu\) in the millions to trillions. `math.lgamma` of half of that is a number near \(10^{8}\)
  or more, and the difference of two of them has lost most of its digits; the answer still has to be right to
  the tolerance.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you explain where \(1/(4nf(m)^2)\) comes from, and turn it into an efficiency?
- Do you know the reference numbers (\(2/\pi\) at the normal, above 1 for a \(t_3\)) and what drives them: the
  height of the peak against the weight of the tails?
- Can you say which estimator you would use for fat-tailed returns, and why a little contamination changes the
  answer?
