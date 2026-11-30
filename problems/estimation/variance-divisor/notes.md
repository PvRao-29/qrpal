### The idea
Every estimator of the form \(SS/d\) is the same statistic rescaled, so its bias and variance follow from just
two numbers, \(E[SS]\) and \(\mathrm{Var}(SS)\). Bias wants \(d = n - 1\); variance wants \(d\) as large as possible;
the MSE is a quadratic in \(1/d\) and its minimum sits a little above \(n - 1\). Shrinking an unbiased estimator
towards zero buys variance with bias, and for a variance estimate the trade is worth it.

### Derivation
\(E[SS] = (n-1)\sigma^2\) for any iid sample. For the variance, the standard result for \(s^2 = SS/(n-1)\) is

$$\mathrm{Var}(s^2) = \frac1n\Big(\mu_4 - \frac{n-3}{n-1}\sigma^4\Big), \qquad \mu_4 = \kappa\sigma^4,$$

so \(\mathrm{Var}(SS) = (n-1)\sigma^4\big((n-1)\kappa - (n-3)\big)/n\), which is \(2(n-1)\sigma^4\) for normal data
(\(\kappa = 3\), where \(SS/\sigma^2 \sim \chi^2_{n-1}\)). Then

$$\text{bias} = \sigma^2\,\frac{n-1-d}{d}, \qquad \text{variance} = \frac{\mathrm{Var}(SS)}{d^2}, \qquad \text{MSE} = \text{bias}^2 + \text{variance}.$$

Write \(u = 1/d\): MSE \(= E[SS^2]u^2 - 2\sigma^2E[SS]u + \sigma^4\), minimised at
\(d^* = E[SS^2]/(\sigma^2E[SS]) = (n-1)\big(1 + \mathrm{Var}(SS)/E[SS]^2\big)\). With the formula above,
\(d^* = (n-1) + \big((n-1)\kappa - (n-3)\big)/n\): \(n + 1\) for normal data.

### Sanity checks
- Normal, \(n = 10\): MSE is \(2/9 = 0.222\) at \(d = 9\), \(0.19\) at \(d = 10\), \(2/11 = 0.182\) at \(d = 11\).
  The minimum MSE is always \(2\sigma^4/(n+1)\).
- A fair coin flip (\(\pm1\)) has \(\kappa = 1\), the smallest possible: \(d^* = n - 1 + 2/n\), almost unbiased.
- Heavy tails (\(\kappa = 9\), \(n = 20\)): \(d^* = 26.7\). The fatter the tails, the noisier \(SS\), the more it
  pays to shrink.
- \(n = 1\): \(SS = 0\) whatever the data, so every divisor gives MSE \(\sigma^4\).

### Usual mistakes
- Believing \(n - 1\) is "the right answer" for every purpose. It is the unbiased one; the MLE divides by \(n\);
  the minimum-MSE one divides by \(n + 1\) (normal data only).
- Using \(\mathrm{Var}(s^2) = 2\sigma^4/(n-1)\) for non-normal data. Returns have kurtosis far above 3, and the true
  variance of the sample variance is much larger.
- Writing the bias as \(\sigma^2((n-1)/d - 1)\): at \(n = 10^{12}\) the subtraction keeps four digits.
- Confusing kurtosis (3 for a normal) with excess kurtosis (0 for a normal).

### Follow-ups an interviewer asks next
- *And for the standard deviation?* \(s\) is biased low even with \(n - 1\) (Jensen: \(E[s] \le \sigma\)); for normal
  data \(E[s] = c_4\sigma\) with \(c_4 \approx 1 - 1/(4n)\).
- *Why not always use the minimum-MSE divisor?* It depends on the kurtosis, which you do not know, and a biased
  estimate breaks the usual t-statistics and intervals.
- *Where else does this trade-off appear?* Ridge regression and every shrinkage estimator: a little bias in
  exchange for a lot of variance.
- *How many observations for a 10% standard error on a variance?* \(\mathrm{se}(s^2)/\sigma^2 \approx \sqrt{(\kappa - 1)/n}\):
  200 for normal data, far more for fat-tailed returns.
