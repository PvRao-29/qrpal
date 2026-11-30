---
title: Scoring a Forecast
difficulty: Easy
order: 1
minutes: 10
tags: mean squared error, r-squared, out-of-sample
refs: MIT Quant Bible, §4.1 (Least Squares and Nearest Neighbors: the residual sum of squares); Bester, Interview Primer, ch. 3.2 (Simple linear regression: R-squared); Max Dama on Automated Trading, §4.9 (Machine Learning)
---
A model has produced forecasts `pred` for outcomes `y` (two lists of the same length \(n \ge 1\)). Before you can
say whether the model is any good you need a score. Implement the three everyone quotes:

$$\mathrm{MSE} = \frac1n \sum_{i} (y_i - \hat y_i)^2, \qquad
\mathrm{MAE} = \frac1n \sum_{i} |y_i - \hat y_i|, \qquad
R^2 = 1 - \frac{\sum_i (y_i - \hat y_i)^2}{\sum_i (y_i - \bar y)^2},$$

where \(\hat y_i\) is `pred[i]` and \(\bar y\) is the mean of `y` itself.

```
mse(y: list, pred: list) -> float
mae(y: list, pred: list) -> float
r2_score(y: list, pred: list) -> float
```

\(R^2\) compares the model's squared error with the squared error of the best constant forecast, \(\bar y\). If
every entry of `y` is the same number the denominator is zero and \(R^2\) is undefined: return `None`.

### Example
```
y = [1, 2, 3, 4]      pred = [1.5, 1.5, 3.5, 3.5]

mse(y, pred)      -> 0.25
mae(y, pred)      -> 0.5
r2_score(y, pred) -> 0.8          # 1 - 1/5

r2_score([1, 2, 3], [2, 2, 2]) -> 0.0      # forecasting the mean scores exactly zero
r2_score([1, 2, 3], [3, 2, 1]) -> -3.0     # worse than the mean: negative
r2_score([5, 5, 5], [4, 5, 6]) -> None
```

### Follow-up: out-of-sample R-squared
On data the model has not seen, the honest comparison is with a forecast that was also fixed in advance. Take a
single number `benchmark` (typically the mean of the **training** targets, or simply 0 for returns) and compare the
model's squared error on the test set with the benchmark's:

$$R^2_{\text{oos}} = 1 - \frac{\sum_i (y_i - \hat y_i)^2}{\sum_i (y_i - \text{benchmark})^2} .$$

```
oos_r2(y_test: list, pred: list, benchmark: float) -> float
```

Return `None` if the denominator is zero (every test outcome equals the benchmark).

```
oos_r2([1, 2, 3], [1.5, 2, 2.5], 0) -> 0.964286      # 1 - 0.5/14
oos_r2([1, 2, 3], [1.5, 2, 2.5], 2) -> 0.75          # the benchmark happens to equal the test mean

# four daily returns, a forecast for each, and the benchmark "always forecast zero"
oos_r2([0.01, -0.02, 0.015, -0.005], [0.02, 0.01, -0.01, 0.01], 0) -> -1.466667
```

### Constraints
- \(1 \le n \le 200\). `y` and `pred` always have the same length.
- No degrees-of-freedom corrections anywhere: divide by \(n\), not \(n - 1\).
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Do you know what each score is measured against, and that \(R^2\) is not "a number between 0 and 1"?
- Can you say which constant forecast minimises the MSE and which minimises the MAE, and therefore how each score
  treats one large miss?
- Do you see why the in-sample \(R^2\) of a regression cannot go down when a feature is added, while the
  out-of-sample one can, and usually does when the feature is noise?
- Would you recognise that an out-of-sample \(R^2\) of half a percent on daily returns can be a good result?
