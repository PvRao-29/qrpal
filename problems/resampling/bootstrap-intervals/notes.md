### The idea
All three intervals read the same bootstrap distribution, but they make different bets about how it relates to
the sampling distribution of \(\hat\theta\). The percentile interval takes the bootstrap distribution *as* the
distribution of the estimate. The basic interval takes the bootstrap *errors* \(\theta^* - \hat\theta\) as a stand-in
for the real errors \(\hat\theta - \theta\). BCa assumes that some unknown monotone transform makes things normal,
with a median bias and a standard error that changes with the parameter, and estimates both corrections from
the data.

### Derivation
**Basic.** If \(\theta^* - \hat\theta\) has the same law as \(\hat\theta - \theta\), then with probability \(1 - \alpha\)
\(Q(\alpha/2) - \hat\theta \le \hat\theta - \theta \le Q(1 - \alpha/2) - \hat\theta\), so

$$\theta \in \big[\,2\hat\theta - Q(1 - \alpha/2),\ \ 2\hat\theta - Q(\alpha/2)\,\big],$$

the percentile interval reflected about \(\hat\theta\). A right-skewed bootstrap distribution gives a basic
interval stretched to the *left*.

**BCa.** Suppose \(\phi = m(\theta)\) for a monotone \(m\) satisfies \(\hat\phi \sim N(\phi - z_0\sigma_\phi, \sigma_\phi^2)\) with
\(\sigma_\phi = 1 + a\phi\). Inverting this model gives the adjusted levels
\(\alpha_j = \Phi\big(z_0 + (z_0 + z_j)/(1 - a(z_0 + z_j))\big)\). Since \(m\) is monotone, quantiles of \(\theta^*\) map to
quantiles of \(\phi^*\), so \(m\) never has to be known. \(z_0\) is read off as the normal quantile of the fraction of
\(\theta^*\) below \(\hat\theta\) (0 if the bootstrap distribution is median-unbiased), and \(a\) is a sixth of the skewness of
the jackknife influence values.

### Sanity checks
- \(z_0 = a = 0\): BCa is the percentile interval.
- A symmetric bootstrap distribution centred at \(\hat\theta\): percentile and basic coincide.
- The worked example: \(p_0 = 0.4\) gives \(z_0 = -0.253\) (fewer than half the resample means fall below \(\hat\theta\)), so
  BCa reads lower quantiles than the percentile interval and both ends move down: \([2.30, 6.11]\) against
  \([2.38, 6.46]\). The data are right-skewed (the 10), so \(a > 0\).
- Percentile and BCa intervals are transformation-respecting: the interval for \(\log\theta\) is the log of the
  interval for \(\theta\). The basic interval is not.

### Usual mistakes
- Swapping the basic interval's endpoints (\(2\hat\theta - Q(\alpha/2)\) is the **upper** end).
- Using a different quantile rule from the one specified; with \(B = 10\) the choice changes the answer a lot.
- Counting \(\theta^*_b \le \hat\theta\) instead of \(<\) in \(z_0\).
- Getting the sign of \(d_i\) wrong in the acceleration: \(d_i = \bar\theta_{(\cdot)} - \hat\theta_{(i)}\), so a right-skewed
  statistic has \(a > 0\).
- Using a different set of resamples for each interval, so that their differences are partly Monte Carlo noise.

### Follow-ups an interviewer asks next
- *Which would you use?* BCa or bootstrap-\(t\) for skewed statistics; both have coverage error \(O(1/n)\) against
  \(O(1/\sqrt n)\) for percentile and basic, one-sided.
- *How large should \(B\) be?* At least 1,000 for a 95% interval; BCa's adjusted levels can land far in a tail,
  where few resamples live.
- *What does the bootstrap-\(t\) interval do?* Studentise each resample by its own standard error and read
  quantiles of \((\theta^* - \hat\theta)/\text{se}^*\); it needs a standard error per resample (often a nested bootstrap).
- *When do all three fail?* Small \(n\) with a statistic the bootstrap gets wrong (the maximum), or dependent data
  resampled as if independent.
