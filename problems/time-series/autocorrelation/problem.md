---
title: Autocorrelation and the Root-Time Rule
difficulty: Medium
order: 6
minutes: 25
tags: autocorrelation, variance ratio, volatility scaling
refs: Palomar, Backtesting Portfolios (annualising a Sharpe ratio assumes i.i.d. returns); Bester, Interview Primer, question 18 (AR(1)); Max Dama on Automated Trading, §4.8 (Toolbox)
---
Do today's returns tell you anything about tomorrow's? The first diagnostic is the sample autocorrelation. For a
series \(x_0, \dots, x_{n-1}\) with overall mean \(\bar x\), use the standard estimator

$$r(\ell) = \frac{\sum_{t=\ell}^{n-1} (x_t - \bar x)(x_{t-\ell} - \bar x)}{\sum_{t=0}^{n-1} (x_t - \bar x)^2}.$$

Note the conventions: **one** mean, taken over the whole series, and the **full-sample** sum of squares in the
denominator (\(n\) terms), although the numerator only has \(n - \ell\) terms.

```
autocorr(xs: list, lag: int) -> float
```

Return `None` if `lag >= n` (this covers the empty list) or if all the values are equal (zero denominator).

### Example
```
autocorr([1, 2, 3, 4, 5], 1)   -> 0.4      # deviations -2..2; numerator 2 + 0 + 0 + 2 = 4; denominator 10
autocorr([1, 2, 3, 4, 5], 2)   -> -0.1
autocorr([1, -1, 1, -1], 1)    -> -0.75    # not -1: three products over four squares
autocorr([3, 1, 2], 0)         -> 1.0
```

### Follow-up: why it matters for risk
Suppose one-period returns \(r_1, r_2, \dots\) each have variance \(v\), and the correlation between returns \(j\)
periods apart is \(\rho^{\,j}\) (the AR(1) pattern), so \(\mathrm{Corr}(r_i, r_j) = \rho^{|i-j|}\). The \(k\)-period
return is the sum \(r_1 + \dots + r_k\).

```
variance_ratio(rho: float, k: int) -> float
annualised_vol(daily_vol: float, rho: float, k: int) -> float
```

- `variance_ratio` is \(\dfrac{\mathrm{Var}(r_1 + \dots + r_k)}{k\,v}\): how far the variance of the \(k\)-period
  return is from the "variance grows linearly with time" rule.
- `annualised_vol` is the standard deviation of the \(k\)-period return when each one-period return has standard
  deviation `daily_vol` (with \(k = 252\) this is the honest annualised volatility of daily returns).

```
variance_ratio(0.0, 10)          -> 1.0                    # uncorrelated: the root-time rule is exact
variance_ratio(0.3, 2)           -> 1.3
variance_ratio(0.5, 3)           -> 1.8333333333333333
annualised_vol(0.01, 0.0, 252)   -> 0.15874507866387544    # 0.01 * sqrt(252)
annualised_vol(0.01, 0.1, 252)   -> 0.1754289276088049     # about 10.5% more than root-time says
```

### Constraints
- `autocorr`: \(0 \le n \le 2000\), \(\text{lag} \ge 0\), \(|x_t| \le 1000\). Checked to a relative tolerance of
  \(10^{-6}\) (absolute \(10^{-9}\) near zero). Constant inputs in the tests are integers.
- Follow-up: \(-0.99 \le \rho \le 0.99\), \(1 \le k \le 5000\), and `daily_vol` is positive. Checked to a relative
  tolerance of \(10^{-9}\); an exact \(O(k)\) sum or a closed form both pass.

### What the interviewer is probing
- Do you know the estimator's conventions (overall mean, full denominator) and why it is not the same as
  correlating the two shifted halves?
- Can you expand the variance of a sum into its covariances and count how many pairs sit at each lag?
- Can you say which way the root-time rule errs for momentum versus mean-reverting returns, and what that does to
  an annualised Sharpe ratio?
