---
title: Importance Sampling for a Tail
difficulty: Medium
order: 15
minutes: 25
tags: monte carlo, importance sampling, normal distribution
---
How likely is a six-sigma day, a default in the senior tranche, a loss beyond the 99.97% VaR? Plain Monte Carlo
estimates \(p = P(Z > c)\) by the fraction of draws above \(c\), and for \(c = 6\) a billion draws see about one.
**Importance sampling** draws from a distribution that visits the tail often and corrects with a likelihood
ratio. For a normal tail the natural choice is to shift the mean: draw \(X \sim N(\theta, 1)\) and average

$$\mathbf{1}\{X > c\}\;\frac{\varphi(X)}{\varphi(X - \theta)} = \mathbf{1}\{X > c\}\,e^{-\theta X + \theta^2/2},$$

which is unbiased for \(p\) for every \(\theta\).

### Part 1
Given standard normal draws \(z_1, \dots, z_n\), use \(X_i = \theta + z_i\) and return the estimate. Then return
the **relative variance** of one term of it, \(\operatorname{Var}_\theta(\text{term}) / p^2\), exactly. (With
\(n\) draws the relative standard error is \(\sqrt{r/n}\).)

```
is_estimate(c: float, theta: float, zs: list) -> float
is_relative_variance(c: float, theta: float) -> float
```

### Example
```
is_estimate(0.5, 0.0, [-1.2, 0.3, 0.8, 2.1, -0.4])     -> 0.4        # theta = 0: plain Monte Carlo
is_relative_variance(0.0, 0.0)                         -> 1.0        # p = 1/2: (1 - p)/p
is_relative_variance(3.0, 0.0)                         -> 739.79669468...
is_relative_variance(3.0, 3.0)                         -> 3.38716614...
```

Plain Monte Carlo needs about 74,000 draws for a 10% relative error at three sigma; shifted to the threshold, 340.

### Follow-up: the best shift
Return the \(\theta \ge 0\) that minimises the relative variance, within \(10^{-9}\).

```
optimal_theta(c: float) -> float
```

```
optimal_theta(3.0)    -> 3.15484973...      # slightly beyond the threshold
```

### Constraints
- \(0 \le c \le 8\), \(0 \le \theta \le 12\), up to 2000 draws. At \(c = 8\), \(p \approx 6 \times 10^{-16}\).
- Estimates and relative variances are checked to a relative \(10^{-10}\) and \(10^{-9}\) with **no** absolute
  tolerance, so a tail probability computed as `1 - Phi(c)` (exactly 0 at \(c = 8.3\), wrong long before)
  fails. Use `math.erfc`.
- `optimal_theta` is checked to an absolute \(10^{-9}\). Comparing values of the relative variance only locates its
  minimum to about \(10^{-8}\); use the first-order condition.

### What the interviewer is probing
- Can you write the likelihood ratio for a mean shift, and show the estimator is unbiased?
- Can you compute the second moment in closed form (complete the square) and see why the variance can be
  **worse** than plain Monte Carlo if you shift too far?
- Do you know the rule of thumb (shift to the threshold) and how close it is to the optimum?
- Do you keep tail probabilities as tails (`erfc`), and solve for a minimiser through its derivative?
