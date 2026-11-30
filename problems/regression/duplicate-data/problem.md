---
title: You Stacked the Data Twice
difficulty: Medium
order: 3
minutes: 15
tags: ols, standard errors, degrees of freedom
refs: MIT Quant Bible, §4.4 (Brainteasers about Regression); Bester, Interview Primer, ch. 3.1.2 (If assumptions don't hold: independence of errors)
---
You ran an OLS regression on \(n\) observations with \(p\) estimated coefficients (the intercept counts). For one
of the coefficients the output showed an estimate `beta` and a standard error `se`, the textbook one:
\(\hat\sigma^2 (X^\top X)^{-1}\) with \(\hat\sigma^2 = \mathrm{RSS}/(n - p)\).

Then a join goes wrong. The file now holds `copies` identical copies of the whole data set stacked on top of each
other: \(\text{copies} \times n\) rows, every original row appearing `copies` times (`copies = 1` is the original
file). You rerun the **same** regression on the stacked file. The software has no idea the rows repeat. What does
it print for that coefficient now?

```
after_duplication(beta: float, se: float, n: int, p: int, copies: int) -> list   # [beta_new, se_new, t_new]
```

`t_new` is the reported t-statistic, `beta_new / se_new`. The answer must be exact for every \(n\), not a
large-sample approximation.

### Example
A straight-line fit (\(p = 2\)) to \(n = 5\) points gave slope 0.6 with standard error 0.2828427, so \(t = 2.12\).
The same points entered twice:

```
after_duplication(0.6, 0.2828427, 5, 2, 2) -> [0.6, 0.173205, 3.464102]
```

No new information arrived, yet the two-sided p-value went from 0.12 (on 3 degrees of freedom) to below 0.01
(on 8).

### Follow-up: what else moves?
Decide what the stacked regression reports for \(R^2\), given the original \(R^2\):

```
r2_after_duplication(r2: float, copies: int) -> float
```

and implement adjusted \(R^2\) so you can compare before and after (call it with \(n\), then with
\(\text{copies} \times n\)):

```
adjusted_r2(r2: float, n: int, p: int) -> float     # 1 - (1 - R^2) (n - 1) / (n - p)
```

```
adjusted_r2(0.6, 5, 2) -> 0.466667
```

### Constraints
- \(1 \le p < n \le 10^6\), `copies` is an integer \(\ge 1\), `se` > 0, \(0 \le\) `r2` \(\le 1\).
- \(p\) includes the intercept everywhere, also in `adjusted_r2`.
- Answers are checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you see from \((X^\top X)^{-1} X^\top y\) which quantities are ratios of sums and so cannot move?
- Do you know exactly where the sample size enters the standard error, including the degrees-of-freedom
  correction, rather than waving at "\(\sqrt m\)"?
- Do you connect this to real data problems: overlapping returns, autocorrelated residuals, repeated
  measurements, where the row count overstates the information?
