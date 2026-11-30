### The idea
Three numbers answer three different questions. The sample standard deviation \(s\) says how spread out the
data are. The standard error \(s/\sqrt n\) says how far the sample mean is likely to be from the true mean. A
z-score says where one observation sits inside the sample. Everything else is the algebra of covariance.

### Derivation
**Why \(n - 1\).** Deviations from the sample mean are smaller than deviations from the true mean \(\mu\),
because \(\bar x\) is the centre that fits these particular points best:

$$\sum (x_i - \bar x)^2 = \sum (x_i - \mu)^2 - n(\bar x - \mu)^2 .$$

Take expectations: \(n\sigma^2 - n \cdot \sigma^2/n = (n - 1)\sigma^2\). Dividing by \(n - 1\) removes the bias.

**Standard error.** For independent draws \(\mathrm{Var}(\bar x) = \frac{1}{n^2}\cdot n\sigma^2 = \sigma^2/n\). Plug in
\(s\): \(\mathrm{se} = s/\sqrt n\).

**Linear combinations.** Variance is covariance with yourself, and covariance is bilinear:

$$\mathrm{Var}(aX + bY) = a^2\,\mathrm{Var}(X) + b^2\,\mathrm{Var}(Y) + 2ab\,\mathrm{Cov}(X, Y).$$

**Correlated average.** The sum of \(n\) terms has \(n\) variances \(\sigma^2\) and \(n(n-1)\) covariances
\(\rho\sigma^2\). Divide by \(n^2\):

$$\mathrm{Var}(\bar X) = \frac{\sigma^2}{n}\big(1 + (n - 1)\rho\big) = \sigma^2\Big(\frac{1 - \rho}{n} + \rho\Big).$$

### Sanity checks
- \(\rho = 0\) gives \(\sigma^2/n\); \(\rho = 1\) gives \(\sigma^2\) (averaging copies does nothing).
- As \(n \to \infty\) the variance tends to \(\rho\sigma^2\), not zero. A hundred signals with pairwise
  correlation 0.5 are barely better than two: 0.505 against 0.75.
- The variance cannot be negative, which forces \(\rho \ge -1/(n-1)\).
- z-scores of any sample have mean 0 and sample variance 1.

### Usual mistakes
- Dividing by \(n\), or quoting \(s\) when the question asks how well the mean is known.
- Forgetting the 2 on the cross term, or its sign: \(\mathrm{Var}(X - Y)\) subtracts \(2\,\mathrm{Cov}\).
- Using \(\sigma^2/n\) for correlated data. With autocorrelated returns the true standard error is larger,
  and the t-statistic you computed is too big.
- Writing \(\mathrm{Var}(aX + b) = a^2\mathrm{Var}(X) + b\). A constant shifts the mean and adds no variance.

### Follow-ups an interviewer asks next
- *How many independent observations is the correlated average worth?* \(n_{\text{eff}} = n/(1 + (n-1)\rho)\),
  which tends to \(1/\rho\).
- *Is \(s\) unbiased for \(\sigma\)?* No. \(s^2\) is unbiased for \(\sigma^2\), and the square root is concave, so
  \(E[s] < \sigma\).
- *Why \(n - 1\) in one sentence?* One degree of freedom was spent estimating the mean.
- *Standard error of a proportion?* The same formula with \(\sigma^2 = p(1-p)\): \(\sqrt{p(1-p)/n}\).
