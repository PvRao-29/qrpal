---
title: How Many Simulations?
difficulty: Easy
order: 2
minutes: 10
tags: monte carlo, standard error, sample size
---
You estimate a probability \(p\) (the chance an option finishes in the money, a strategy's chance of a 20%
drawdown) by simulation: run \(n\) independent paths and report the fraction \(\hat p\) that hit. Your error bar is
the usual normal one, \(z\) standard errors of \(\hat p\), where the standard error uses the **true** \(p\):

$$\text{half-width}(n) = z\sqrt{\frac{p(1-p)}{n}}.$$

Return the **smallest** number of paths \(n \ge 1\) whose half-width is at most `eps`.

```
sims_needed(p: float, eps: float, z: float) -> int
```

Rare events are judged on a relative scale. Return the smallest \(n \ge 1\) whose half-width is at most
`rel` \(\times\, p\). Return `None` when \(p = 0\) (no relative precision is possible).

```
sims_needed_relative(p: float, rel: float, z: float) -> int
```

### Example
```
sims_needed(0.5, 0.25, 2.0)            -> 16          # 4 * 0.25 / 0.0625 exactly
sims_needed(0.3, 0.01, 1.96)           -> 8068        # the bound is 8067.36
sims_needed_relative(0.001, 0.1, 1.96) -> 383776      # rare event: about z^2 / (p rel^2)
sims_needed(1.0, 0.01, 1.96)           -> 1           # nothing to estimate
```

### Follow-up: common random numbers
You want the **difference** between two prices, \(\theta_1 - \theta_2\), each estimated as an average over \(n\)
paths; one path's payoff has standard deviation \(\sigma_1\) under the first model and \(\sigma_2\) under the
second. Run the two models on independent random numbers and the difference has per-path variance
\(\sigma_1^2 + \sigma_2^2\). Run them on the **same** random numbers and the two payoffs on a path have correlation
\(\rho\). Return `[n_independent, n_common]`: the smallest \(n \ge 1\) for which \(z\) standard errors of the
estimated difference are at most `eps`, in each case.

```
sims_needed_difference(sd1: float, sd2: float, rho: float, eps: float, z: float) -> list
```

```
sims_needed_difference(1.0, 1.0, 0.9, 0.03, 2.5)  -> [13889, 1389]
```

### Constraints
- \(0 \le p \le 1\); `eps`, `rel`, \(z > 0\); \(\sigma_1, \sigma_2 \ge 0\); \(-1 \le \rho \le 1\).
- Every answer in the tests is at most \(10^{12}\). Apart from cases where the bound on \(n\) is exactly a whole
  number in binary floating point (such as the first example), the bound is at least 0.01 away from a whole
  number, so the rounding of a direct computation never decides the answer.
- Answers are exact integers (and `None`).

### What the interviewer is probing
- Do you know that Monte Carlo error falls like \(1/\sqrt n\), so one more digit costs a hundred times the paths?
- Do you see that a rare event needs about \(z^2/(p\,\text{rel}^2)\) paths, that is, many multiples of \(1/p\)?
- Can you say why reusing random numbers makes a difference of two simulated prices cheap, and when it does not
  help (\(\rho \le 0\))?
