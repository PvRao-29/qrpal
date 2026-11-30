---
title: The Variable You Left Out
difficulty: Medium
order: 7
minutes: 25
tags: omitted variable bias, measurement error, frisch-waugh
refs: MIT Quant Bible, §4.5 (The Econometrics Perspective: omitted variables bias, regression anatomy); Bester, Interview Primer, ch. 3.1.2 (If assumptions don't hold: weak exogeneity)
---
The world works like this:

$$y = b_1 x_1 + b_2 x_2 + \varepsilon,$$

where the noise \(\varepsilon\) has mean zero and is independent of both regressors, \(x_1\) and \(x_2\) have
standard deviations \(s_1\) and \(s_2\), and their correlation is \(\rho\).

You never see \(x_2\) (or you forget it), so you regress \(y\) on \(x_1\) alone, with an intercept. Given unlimited
data, what slope does that "short" regression settle on?

```
short_slope(b1: float, b2: float, rho: float, s1: float, s2: float) -> float
```

"Unlimited data" means the population least-squares slope: the \(b\) that minimises \(E[(y - a - b\,x_1)^2]\).

### Example
```
short_slope(1.0, 2.0, 0.5, 1.0, 3.0)  -> 4.0     # four times the true effect of x1
short_slope(1.0, -2.0, 0.5, 1.0, 1.0) -> 0.0     # a real effect, completely hidden
```

### Follow-up: a noisy regressor
Now the truth has one regressor, \(y = \beta x + \varepsilon\) with \(\mathrm{Var}(x) =\) `var_x`, but your data
record \(\tilde x = x + u\) instead of \(x\). The measurement noise \(u\) has mean zero and variance `var_noise`
and is independent of \(x\) and of \(\varepsilon\). Return the population slope of \(y\) on \(\tilde x\).

```
attenuated_slope(beta: float, var_x: float, var_noise: float) -> float
```

```
attenuated_slope(2.0, 1.0, 1.0) -> 1.0
```

### Follow-up 2: regression anatomy, on data
`X` is a list of \(n\) rows of \(k\) regressors (no column of ones) and `y` the \(n\) responses. Return the
coefficient on column `j` (0-based) in the multiple regression of \(y\) on **all** \(k\) columns plus an
intercept.

```
partial_slope(X: list, y: list, j: int) -> float
```

Try to do it without solving the full regression: regress column \(j\) on the other columns (with an intercept),
keep the residual, and take the simple slope of \(y\) on that residual. The grader only checks the number, so
any correct method passes.

```
X = [[-2, -1], [-1, -1], [0, 0], [1, 1], [2, 1]]
y = [1, 0, 3, -2, 3]
partial_slope(X, y, 0) -> 2.0
partial_slope(X, y, 1) -> -3.0
```
The simple slope of \(y\) on column 0 alone is only 0.2. Here column 1 has slope 0.6 on column 0, and
\(0.2 = 2 + (-3)(0.6)\): the first part of this problem, on data.

### Constraints
- `s1` > 0, `s2` > 0, \(-1 \le \rho \le 1\); `var_x` > 0, `var_noise` \(\ge 0\).
- `partial_slope`: \(1 \le k \le 6\), \(k + 1 < n \le 60\), \(0 \le j < k\). Every design has full column rank
  (with the intercept) and is well conditioned, so there is no `None` case.
- `short_slope` and `attenuated_slope` are checked to a relative tolerance of \(10^{-9}\); `partial_slope` to
  \(10^{-6}\).

### What the interviewer is probing
- Can you get the bias from \(\mathrm{Cov}(y, x_1)/\mathrm{Var}(x_1)\) in two lines, and read off its sign from the
  signs of \(b_2\) and \(\rho\)?
- Do you see measurement error as the same mechanism, and know it pulls the slope towards zero?
- Can you say what "controlling for \(x_2\)" does mechanically: the coefficient on \(x_1\) uses only the part of
  \(x_1\) that \(x_2\) cannot explain?
