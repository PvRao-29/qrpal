---
title: The Probabilistic Sharpe Ratio
difficulty: Hard
order: 15
minutes: 35
tags: sharpe ratio, standard error, skewness, track record
refs: Palomar, Backtesting Portfolios (Backtesting Statistics: Efficiency statistics names the probabilistic and deflated Sharpe ratios without formulas; see the references in that section)
---
A Sharpe ratio computed from data is an estimate, and its error depends on more than the length of the record.
Let \(\widehat{\text{SR}}\) be the **per-period** Sharpe ratio (not annualised) estimated from \(T\) returns whose
skewness is \(\gamma_3\) and whose kurtosis is \(\gamma_4\) (the plain kurtosis, 3 for a normal distribution, not the
excess). For large \(T\) the estimate is approximately normal around the true Sharpe ratio, with standard
deviation

$$\sigma_{\widehat{\text{SR}}} \approx \sqrt{\frac{1 - \gamma_3\,\widehat{\text{SR}} + \dfrac{\gamma_4 - 1}{4}\,\widehat{\text{SR}}^2}{T - 1}}.$$

Take this formula as given. The **probabilistic Sharpe ratio** against a benchmark \(\text{SR}^*\) is the
normal distribution function evaluated at the estimate's distance from the benchmark, in standard errors:

$$\text{PSR}(\text{SR}^*) = \Phi\!\left(\frac{\widehat{\text{SR}} - \text{SR}^*}{\sigma_{\widehat{\text{SR}}}}\right),$$

with \(\Phi\) the standard normal distribution function. Read it as a confidence level: one minus the
one-sided p-value for testing "true Sharpe \(\le \text{SR}^*\)". It is often quoted as "the probability that the
true Sharpe ratio exceeds the benchmark", but that is a statement about an unknown parameter and needs a prior;
with a flat prior and the normal approximation the two numbers coincide. The standard error above also assumes
returns that are independent over time. Write three functions.

```
sharpe_std_error(sr: float, skew: float, kurt: float, t: float) -> float
psr(sr: float, benchmark_sr: float, skew: float, kurt: float, t: float) -> float
psr_from_returns(returns: list, benchmark_sr: float) -> float
```

`psr_from_returns` estimates everything from the data, with these exact conventions (\(n\) returns, mean \(\bar r\)):

- \(\widehat{\text{SR}} = \bar r / s\), where \(s\) is the **sample** standard deviation (divide by \(n - 1\)), as
  everywhere else in this topic.
- Skewness and kurtosis use the **population** central moments \(m_k = \frac1n \sum_i (r_i - \bar r)^k\) (divide by
  \(n\)): \(\gamma_3 = m_3 / m_2^{3/2}\) and \(\gamma_4 = m_4 / m_2^2\).
- \(T = n\).

Return `None` if there are fewer than 2 returns or all the returns are equal.

### Example
```
sharpe_std_error(0.1, 0.0, 3.0, 253)  -> 0.06315136...    # sqrt(1.005 / 252)
sharpe_std_error(0.1, -2.0, 9.0, 253) -> 0.06957923...    # sqrt(1.22 / 252)
psr(0.1, 0.0, 0.0, 3.0, 253)          -> 0.94334588...
psr(0.1, 0.0, -2.0, 9.0, 253)         -> 0.92467089...    # same Sharpe, less certain
psr(0.1, 0.1, 0.0, 3.0, 253)          -> 0.5

psr_from_returns([0.02, -0.01, 0.03, 0.0, 0.01], 0.0) -> 0.88930411...
```
In the last line \(\bar r = 0.01\) and the deviations are 0.01, -0.02, 0.02, -0.01, 0, so \(m_2 = 0.0002\),
\(m_3 = 0\), \(m_4 = 6.8 \times 10^{-8}\), giving \(\gamma_3 = 0\) and \(\gamma_4 = 1.7\). The sample variance is
\(0.00025\), so \(\widehat{\text{SR}} = 0.6325\). The standard error is \(\sqrt{(1 + 0.175 \times 0.4)/4} = 0.5172\) and
\(\Phi(0.6325 / 0.5172) = 0.8893\).

### Follow-up: how long a track record?
Suppose the estimates \(\widehat{\text{SR}}\), \(\gamma_3\) and \(\gamma_4\) stay exactly as they are while the record
gets longer. Derive the number of observations \(T\) at which the PSR against `benchmark_sr` reaches \(\Phi(z)\)
(for example \(z = 1.645\) for 95% confidence) and return it as a float, without rounding. Return `None` if
`sr <= benchmark_sr`: no record is long enough.

```
min_track_record(sr: float, benchmark_sr: float, skew: float, kurt: float, z: float) -> float
```

```
min_track_record(0.1, 0.0, 0.0, 3.0, 1.645)  -> 272.9555125
min_track_record(0.1, 0.0, -2.0, 9.0, 1.645) -> 331.13505
```

### Constraints
- Everything is per period. An annualised Sharpe ratio of 1 on daily data is \(1/\sqrt{252} \approx 0.063\) per
  day; converting is the caller's job.
- `t` \(\ge 2\) and need not be a whole number; `z` \(> 0\); \(2 \le n \le 10^4\) in the data tests.
- `kurt` \(\ge 1 +\) `skew`\(^2\) always holds for a real distribution, and it keeps the quantity under the square
  root from going negative. In the tests that quantity is at least 0.05.
- All answers are checked to a relative tolerance of \(10^{-9}\). `math.erf` and `math.erfc` are available.

### What the interviewer is probing
- Do you treat a Sharpe ratio as an estimate with a standard error, and know what makes the error larger?
- Are you careful with moment conventions: which standard deviation, which kurtosis, per period or per year?
- Can you turn the same formula around to answer "how long before I believe this?"
