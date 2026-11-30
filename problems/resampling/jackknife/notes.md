### The idea
Each leave-one-out sample is a slightly smaller data set, so the leave-one-out estimates show how the statistic
moves when the data move a little. Two corrections of scale turn that into sampling quantities: the
\(\hat\theta_{(i)}\) differ from each other by about \(1/(n-1)\) of what independent samples would, and a bias of
order \(1/n\) changes by a factor \((n-1)/n\) when one point is dropped. Hence the two factors of \(n - 1\).

### Derivation
**Bias.** If \(E[\hat\theta_n] = \theta + a/n + O(n^{-2})\), then \(E[\bar\theta_{(\cdot)}] = \theta + a/(n-1) + \dots\), and
\((n-1)\big(\bar\theta_{(\cdot)} - \hat\theta\big)\) has expectation \((n-1)\big(\tfrac{a}{n-1} - \tfrac{a}{n}\big) = a/n\): the bias, to
first order. The corrected estimate \(n\hat\theta - (n-1)\bar\theta_{(\cdot)}\) removes it.

**Variance.** For the mean, \(\hat\theta_{(i)} - \bar\theta_{(\cdot)} = (\bar x - x_i)/(n-1)\), so
\(\frac{n-1}{n}\sum_i (\hat\theta_{(i)} - \bar\theta_{(\cdot)})^2 = \frac{1}{n(n-1)}\sum_i (x_i - \bar x)^2 = s^2/n\). The factor is
chosen so that the mean comes out exact; for smooth statistics the jackknife variance then agrees with the
delta method to first order.

**Fast leave-one-out values.** With deviations \(d_i = x_i - \bar x\) and \(SS = \sum d_i^2\): the mean without \(x_i\) is
\(\bar x - d_i/(n-1)\), and the sum of squares without it is \(SS - \frac{n}{n-1}d_i^2\).

**Exact results.** For the plug-in variance the bias estimate is exactly \(-s^2/n\), so the corrected estimate
is \(s^2\). For \(\bar x^2\) it is \(+s^2/n\), and the corrected estimate \(\bar x^2 - s^2/n\) is unbiased for \(\mu^2\).

### Sanity checks
- Constant data: every leave-one-out value equals \(\hat\theta\), bias and se are 0.
- A linear statistic (the mean) has jackknife bias exactly 0.
- Even \(n\): the leave-one-out median is \(x_{(m+1)}\) for half of the points and \(x_{(m)}\) for the other half, so
  the "standard error" is \(\tfrac12(x_{(m+1)} - x_{(m)})\sqrt{n-1}\), a function of one gap.

### Usual mistakes
- Using \(1/n\) or \(1/(n-1)\) in front of the sum of squares instead of \((n-1)/n\): the result is off by a factor
  of about \(n\).
- Computing \(\overline{x^2} - \bar x^2\) for each leave-one-out sample of data near \(10^6\).
- Trusting the jackknife for a median or a quantile. Its variance estimate is not consistent there (it does not
  converge to the true variance as \(n\) grows), because the statistic jumps rather than varies smoothly. The
  bootstrap or the delete-\(d\) jackknife with \(d\) of order \(\sqrt n\) works.

### Follow-ups an interviewer asks next
- *Why not always bias-correct?* The correction removes \(O(1/n)\) bias but adds variance; for a small bias
  relative to the standard error, the MSE can get worse.
- *Jackknife or bootstrap?* The jackknife needs \(n\) evaluations and is deterministic, but it is a linear
  approximation; the bootstrap captures more of the shape of the sampling distribution.
- *How does this relate to leave-one-out cross-validation?* Same leave-one-out fits, used to estimate
  prediction error instead of the statistic's spread.
- *Dependent data?* Leave out blocks instead of points (the block jackknife), or the leave-one-out values
  understate the variance.
