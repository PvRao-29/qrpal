---
title: Regression to the Mean
difficulty: Easy
order: 4
minutes: 10
tags: regression to the mean, correlation, conditional distribution
refs: Bester, Interview Primer, ch. 3.2 (Simple linear regression); MIT Quant Bible, §4.5 (The Econometrics Perspective: regression and the conditional expectation function)
---
Two quantities \(X\) and \(Y\) (this year's and next year's performance of a fund, a midterm and a final mark, a
signal and the return that follows it) have means \(m_x, m_y\), standard deviations \(s_x, s_y\) and correlation
\(\rho\). You observe \(X = x\). Return the least-squares prediction of \(Y\): the value on the line
\(a + b\,x\) whose coefficients minimise \(E\big[(Y - a - bX)^2\big]\).

```
predict(mx: float, sx: float, my: float, sy: float, rho: float, x: float) -> float
```

### Example
Midterm marks have mean 70 and standard deviation 10, final marks have mean 65 and standard deviation 15, and
the correlation between them is 0.6.

```
predict(70, 10, 65, 15, 0.6, 90) -> 83.0     # 2 sd above on the midterm, only 1.2 sd above on the final
predict(70, 10, 65, 15, 0.6, 70) -> 65.0     # an average midterm predicts an average final
```

### Follow-up: in standard units, and as a probability
Measure both variables as z-scores (distance from the mean in standard deviations). Return the predicted
z-score of \(Y\) when \(X\) is \(z\) standard deviations from its mean:

```
expected_z(rho: float, z: float) -> float
```

Now assume \((X, Y)\) is **bivariate normal**. Then the prediction error \(Y - \hat Y\) is itself normal, has mean
zero and is independent of \(X\); its variance is for you to work out. Return the probability that \(Y\) ends up
above its own mean, given that \(X\) was \(z\) standard deviations from its mean:

```
prob_y_above_mean(rho: float, z: float) -> float      # P(Y > my | X = mx + z * sx)
```

```
expected_z(0.6, 2.0)        -> 1.2
prob_y_above_mean(0.6, 2.0) -> 0.933193     # Phi(1.5)
prob_y_above_mean(0.0, 2.0) -> 0.5          # X tells you nothing
```

The standard normal cdf is \(\Phi(t) =\) `0.5 * (1 + math.erf(t / math.sqrt(2)))`.

Degenerate cases for `prob_y_above_mean`, when \(\rho = \pm 1\) and there is no scatter around the line at all:
- \(Y\)'s z-score is then exactly \(\rho z\), so return `1.0` if \(\rho z > 0\) and `0.0` if \(\rho z < 0\).
- If also \(z = 0\), \(Y\) sits exactly on its mean. The probability of "strictly above" is 0, yet for every
  \(|\rho| < 1\), however close to 1, the answer at \(z = 0\) is \(\tfrac12\). Return `None` for this one case.

### Constraints
- `sx` > 0, `sy` > 0, \(-1 \le \rho \le 1\); \(|z| \le 6\).
- The degenerate cases use exactly \(\rho = \pm 1\) and exactly \(z = 0\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) near zero).

### What the interviewer is probing
- Do you predict with slope \(\rho\,s_y/s_x\), so that an extreme \(x\) maps to a **less** extreme \(y\), instead
  of carrying the z-score over unchanged?
- Can you explain why this is not a force pulling things to the average, and why it runs just as well from
  \(Y\) back to \(X\)?
- Do you know how much uncertainty is left after conditioning: a fraction \(1 - \rho^2\) of the variance?
