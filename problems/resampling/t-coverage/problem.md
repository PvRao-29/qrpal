---
title: Slutsky's Promise at Small n
difficulty: Medium
order: 4
minutes: 25
tags: slutsky, t-statistic, coverage, numerical integration
---
An analyst reports a 95% interval for a mean return as \(\bar x \pm 1.96\, s/\sqrt n\), with \(s\) the sample standard
deviation (divide by \(n - 1\)). The justification is asymptotic: by the CLT \(\sqrt n(\bar x - \mu)/\sigma \to N(0, 1)\),
and since \(s \to \sigma\) in probability, Slutsky's theorem lets \(s\) replace \(\sigma\) without changing the limit.
How good is that at the \(n\) you actually have?

Assume the data are **exactly normal**, \(n\) independent draws from \(N(\mu, \sigma^2)\). Then
\(T = \sqrt n(\bar x - \mu)/s\) has exactly the Student \(t\) distribution with \(\nu = n - 1\) degrees of freedom,
whose density is proportional to \((1 + t^2/\nu)^{-(\nu+1)/2}\). Return the **exact coverage** of
\(\bar x \pm z\, s/\sqrt n\): the probability that it contains \(\mu\). Compute it, don't simulate it. Return `None` for
\(n < 2\).

```
normal_interval_coverage(n: int, z: float) -> float
```

Then return the multiplier \(c\) that gives **exact** coverage `level`, so that \(\bar x \pm c\, s/\sqrt n\) is a true
`level` interval (the two-sided Student \(t\) critical value). Return `None` for \(n < 2\).

```
t_critical(n: int, level: float) -> float
```

### Example
```
normal_interval_coverage(2, 1.96)     -> 0.6996571     # two observations: about 70%, not 95%
normal_interval_coverage(10, 1.96)    -> 0.9183556
normal_interval_coverage(10000, 1.96) -> 0.9499765
t_critical(10, 0.95)                  -> 2.2621572
t_critical(2, 0.95)                   -> 12.7062047
```

### Follow-up: when does the promise hold?
Return the smallest \(n \ge 2\) at which the coverage of \(\bar x \pm z\, s/\sqrt n\) is at least `target`. Return `None`
if no \(n\) is large enough. (Coverage increases with \(n\).)

```
min_n_for_coverage(z: float, target: float) -> int
```

```
min_n_for_coverage(1.96, 0.90)  -> 7
min_n_for_coverage(1.96, 0.94)  -> 30
min_n_for_coverage(1.96, 0.951) -> None
```

### Constraints
- `normal_interval_coverage`: \(1 \le n \le 10^6\), \(0.1 \le z \le 4\).
- `t_critical`: \(1 \le n \le 10^5\), \(0.5 \le\) `level` \(\le 0.999\).
- `min_n_for_coverage`: \(0.5 \le z \le 3\), every answer that is not `None` is at most \(10^5\), and the coverage at
  the answer and one before it is at least \(10^{-11}\) from `target`. Some answers are in the tens of thousands:
  trying \(n = 2, 3, 4, \dots\) with an \(O(n)\) evaluation each is too slow.
- The degrees of freedom are always a whole number, which gives you a way to compute the \(t\) distribution
  function without special-function libraries. `math.erf`, `math.atan` and `math.lgamma` are available.
- Answers are checked to a relative tolerance of \(10^{-9}\); the follow-up must be the exact integer.

### What the interviewer is probing
- Can you turn "coverage" into a probability about a pivot, and name its exact distribution under normality?
- Do you know what Slutsky's theorem does and does not say: it gives the limit, not the rate, and nothing at
  \(n = 5\).
- Can you compute a distribution function accurately when no library is allowed: a closed form for integer
  degrees of freedom, a quadrature, or a continued fraction, and invert it with a safeguarded root finder?
- For data that are *not* normal, what changes? (Skewness enters the coverage at order \(1/\sqrt n\) for one-sided
  intervals; see the Edgeworth problem.)
