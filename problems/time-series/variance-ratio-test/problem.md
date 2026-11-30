---
title: Variance Ratio Test
difficulty: Hard
order: 14
minutes: 35
tags: variance ratio, autocorrelation, mean reversion, random walk
refs: Max Dama on Automated Trading, §2.3 (Buy Side: momentum and mean reversion) and §6.2 (Multiple Strategies: spurious correlation and sample size); Palomar, Backtesting Portfolios (annualising a Sharpe ratio assumes i.i.d. returns); Zhou, ch. 5.2 (Martingale and Random walk)
---
If a price is a random walk, the variance of a \(k\)-period return is exactly \(k\) times the variance of a
one-period return. Momentum (positively autocorrelated returns) makes it larger; mean reversion makes it smaller.
The variance ratio turns that into a test you can run on a return history before building either kind of
strategy.

You get one-period log returns \(r_1, \dots, r_T\) (list index 0 holds \(r_1\)) and a horizon \(k \ge 1\). Use
**overlapping** \(k\)-period returns and the Lo-MacKinlay bias corrections, exactly as follows. With
\(\hat\mu = \frac1T\sum_t r_t\):

$$\hat\sigma^2_a = \frac{1}{T-1}\sum_{t=1}^{T}(r_t - \hat\mu)^2, \qquad
\hat\sigma^2_c = \frac{1}{m}\sum_{t=k}^{T}\Big(r_{t-k+1} + \dots + r_t - k\hat\mu\Big)^2, \qquad m = k\,(T - k + 1)\Big(1 - \frac{k}{T}\Big),$$

$$\mathrm{VR}(k) = \frac{\hat\sigma^2_c}{\hat\sigma^2_a}.$$

The sum in \(\hat\sigma^2_c\) runs over all \(T - k + 1\) windows of \(k\) consecutive returns. (\(T\) need not be a
multiple of \(k\).)

```
variance_ratio(returns: list, k: int) -> float
```

Return `None` if \(k \ge T\) (then \(m \le 0\)) or if the returns are all equal.

**Cost.** \(k\) can be a large fraction of \(T\), and the last hidden test has \(T = 250{,}000\) with
\(k = 125{,}000\). Summing each window from scratch is \(O(T k)\) and will time out; the whole call must be
\(O(T)\). The Complexity button grows \(T\) with \(k = T/4\).

### Example
```
variance_ratio([1, -1, 1, -1], 2)                    -> 0.0     # every two-period return is 0: pure reversal
variance_ratio([1, 1, 2, 2], 2)                      -> 2.0
variance_ratio([0.5, -0.2, 0.3, 0.1, -0.4, 0.6], 3)  -> 0.3333333333333333
variance_ratio([0.5, -0.2, 0.3, 0.1, -0.4, 0.6], 1)  -> 1.0     # k = 1 compares a variance with itself
```

In the second, \(\hat\mu = 1.5\), the deviations are \(\pm 0.5\) so \(\hat\sigma^2_a = 1/3\); the three window
deviations are \(-1, 0, 1\) and \(m = 2 \cdot 3 \cdot \tfrac12 = 3\), so \(\hat\sigma^2_c = 2/3\).

### Follow-up: is it significant?
Under the null that the returns are i.i.d. (homoskedastic), \(\mathrm{VR}(k) - 1\) is approximately normal with mean
0 and variance \(\dfrac{2(2k-1)(k-1)}{3kT}\). Return the z-statistic

$$z(k) = \frac{\mathrm{VR}(k) - 1}{\sqrt{2(2k-1)(k-1)/(3kT)}} .$$

```
vr_z_stat(returns: list, k: int) -> float
```

`None` whenever `variance_ratio` is `None`, and for \(k = 1\) (the variance is 0).

```
vr_z_stat([1, -1, 1, -1], 2)                     -> -2.0
vr_z_stat([1, 1, 2, 2], 2)                       -> 2.0
vr_z_stat([0.5, -0.2, 0.3, 0.1, -0.4, 0.6], 3)   -> -1.0954451150103321     # -sqrt(1.2)
```

### Constraints
- \(0 \le T \le 250{,}000\), \(k \ge 1\), \(|r_t| \le 1\). Constant inputs in the tests are integers, so they are
  recognisable exactly.
- Checked to a relative tolerance of \(10^{-6}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Do you understand why variance should scale linearly with horizon under a random walk, and which way momentum
  and mean reversion push the ratio?
- Can you explain the two bias corrections, and compute overlapping window sums in \(O(T)\)?
- Can you connect \(\mathrm{VR}(k)\) to the autocorrelations, and say why the homoskedastic z-statistic is
  over-confident on real returns with volatility clustering?
