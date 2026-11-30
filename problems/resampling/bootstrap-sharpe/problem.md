---
title: Bootstrapping a Sharpe Ratio
difficulty: Hard
order: 10
minutes: 45
tags: bootstrap, delta method, sharpe ratio, skewness
---
A strategy's per-period Sharpe ratio is estimated from \(n\) returns. How uncertain is it? Compute the answer
two ways and compare them.

**Conventions (this problem only).** \(\widehat{\text{SR}} = \bar r / \hat\sigma\) with the **plug-in** standard deviation
\(\hat\sigma = \sqrt{\frac1n\sum_i (r_i - \bar r)^2}\) (divide by \(n\)), so that \(\widehat{\text{SR}}\) is a smooth function of the first
two sample moments. (The usual \(n - 1\) version is \(\sqrt{(n-1)/n}\) times this.) No risk-free rate, no annualisation.

**(1) Bootstrap.** `resamples[b]` is a list of \(n\) indices into `returns` (drawn with replacement for you).
Compute \(\widehat{\text{SR}}^*_b\) on each resample, with the same conventions, and return
`[sr, bias, se]`: \(\widehat{\text{SR}}\), the bootstrap bias \(\frac1B\sum_b \widehat{\text{SR}}^*_b - \widehat{\text{SR}}\), and the bootstrap
standard error, the sample standard deviation of the \(B\) values (**divisor \(B - 1\)**).

```
bootstrap_sharpe_se(returns: list, resamples: list) -> list
```

**(2) Delta method.** Derive the large-\(n\) standard error of \(\widehat{\text{SR}}\) for iid returns by linearising it in the
sample moments; it depends on the true Sharpe ratio, skewness and kurtosis. Return it evaluated at the
**plug-in** estimates: \(\widehat{\text{SR}}\), skewness \(m_3/m_2^{3/2}\) and kurtosis \(m_4/m_2^2\) (raw kurtosis, 3 for a normal),
where \(m_k = \frac1n\sum_i (r_i - \bar r)^k\).

```
delta_sharpe_se(returns: list) -> float
```

Both return `None` if there are fewer than two returns or they are all equal. No resample in the tests has all
its values equal.

### Example
```
delta_sharpe_se([0.02, -0.01, 0.03, 0.0, 0.01])     -> 0.4663690
delta_sharpe_se([0.0, 2.0])                         -> 0.7071068
bootstrap_sharpe_se([0, 2, 4], [[0, 1, 2], [0, 0, 1], [1, 2, 2]])  -> [1.2247449, 0.5977170, 1.5059712]
```
In the first line \(\bar r = 0.01\), \(m_2 = 0.0002\), \(m_3 = 0\), \(m_4 = 6.8 \times 10^{-8}\), so \(\widehat{\text{SR}} = 0.7071\), skewness 0 and
kurtosis 1.7. In the last, the three resamples are the data, \((0, 0, 2)\) and \((2, 4, 4)\).

### Follow-up: is A better than B?
Two strategies' returns `r1`, `r2` on the same \(n\) dates. Return `[diff, se_delta, se_boot]`: the difference
\(\widehat{\text{SR}}_1 - \widehat{\text{SR}}_2\), its delta-method standard error (linearise both Sharpe ratios jointly, keeping their
covariance, and evaluate at the plug-in moments of the pair), and its bootstrap standard error from the given
resamples, applying **each index list to both series** (divisor \(B - 1\)). Return `None` if either series has no
spread or there are fewer than two dates.

```
sharpe_difference(r1: list, r2: list, resamples: list) -> list
```

```
sharpe_difference(r, r, resamples) -> [0.0, 0.0, 0.0]      # any series against itself
```

### Constraints
- \(1 \le n \le 1000\), \(1 \le B \le 500\).
- One test is a numerical stress case: returns at a level of 0.05 with spread \(2 \times 10^{-7}\). There
  \(\overline{r^2} - \bar r^2\) has no correct digits; compute moments from deviations.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you derive the Sharpe ratio's standard error, and say why negative skewness and fat tails make it
  larger for a positive Sharpe ratio?
- Do you know what the bootstrap assumes here (iid returns) and what it costs you if returns are autocorrelated
  or volatility clusters?
- For two strategies, do you resample dates jointly, and can you explain why a high correlation makes a small
  Sharpe difference significant?
