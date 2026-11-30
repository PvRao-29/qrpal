### The idea
Mean squared error is bias squared plus variance. Multiplying an unbiased estimate by \(c < 1\) creates a bias of
\((c - 1)\mu\) but multiplies the variance by \(c^2\). Just below \(c = 1\) the variance saving is first order in
\(1 - c\) while the squared bias is second order, so a little shrinkage always pays.

### Derivation
\(E[c\bar x] = c\mu\) and \(\operatorname{Var}(c\bar x) = c^2 \sigma^2 / n\), so

$$\mathrm{MSE}(c) = (1 - c)^2 \mu^2 + c^2\, \frac{\sigma^2}{n}.$$

Setting the derivative \(-2(1 - c)\mu^2 + 2c\,\sigma^2/n\) to zero:

$$c^\ast = \frac{\mu^2}{\mu^2 + \sigma^2 / n} = \frac{s}{1 + s}, \qquad s = \frac{n \mu^2}{\sigma^2}, \qquad
\mathrm{MSE}(c^\ast) = c^\ast\, \frac{\sigma^2}{n} < \frac{\sigma^2}{n}.$$

\(s\) is the squared signal-to-noise ratio of the sample (the square of the "true" t-statistic).

**Ridge.** \(\hat b_j / (1 + \lambda)\) has bias \(-\lambda \beta_j / (1 + \lambda)\) and variance
\(\sigma^2 / (1 + \lambda)^2\). Summing over \(j\):

$$\mathrm{MSE}(\lambda) = \frac{\lambda^2 \lVert \beta \rVert^2 + p\,\sigma^2}{(1 + \lambda)^2}, \qquad
\frac{d}{d\lambda} = \frac{2\,(\lambda \lVert \beta \rVert^2 - p\,\sigma^2)}{(1 + \lambda)^3}
\;\Longrightarrow\; \lambda^\ast = \frac{p\,\sigma^2}{\lVert \beta \rVert^2}.$$

This is the first result again: \(1/(1 + \lambda^\ast) = \lVert\beta\rVert^2 / (\lVert\beta\rVert^2 + p\sigma^2)\).

### Sanity checks
- \(c = 1\) gives \(\sigma^2/n\); \(c = 0\) gives \(\mu^2\). \(c^\ast \to 1\) as \(n \to \infty\) and \(c^\ast \to 0\) as \(\mu \to 0\).
- The slope of the MSE at \(c = 1\) is \(2\sigma^2/n > 0\): stepping below 1 always helps.
- A number to remember: a daily mean return of 5 bp with 1% daily volatility is an annual Sharpe ratio near 0.8.
  With one year of data \(s = 0.63\) and \(c^\ast \approx 0.39\). The sample mean deserves less than half its face value.
- \(\lambda = 0\) gives \(p\sigma^2\); \(\lambda \to \infty\) gives \(\lVert\beta\rVert^2\).

### Usual mistakes
- "Unbiased is best", so \(c = 1\).
- Not squaring the bias, dropping the \(1/n\), or treating \(\sigma\) as a variance.
- Losing the factor \(p\) in \(\lambda^\ast\): one penalty is shared by all coefficients.
- Returning a number when \(\beta = 0\). The MSE \(p\sigma^2/(1+\lambda)^2\) decreases for ever.

### Follow-ups an interviewer asks next
- Can you use \(c^\ast\) directly? (No, it depends on the unknown \(\mu\). Cross-validation sidesteps this by
  picking the shrinkage that predicts held-out data best.)
- What is the James-Stein estimator? (A data-driven version: for \(p \ge 3\) means, the factor
  \(1 - (p - 2)\sigma^2 / \lVert \hat b \rVert^2\) estimates \(c^\ast\) and beats the unshrunk estimate for every \(\beta\).)
- The Bayesian reading? (With prior \(\mu \sim N(0, \tau^2)\) the posterior mean shrinks by
  \(\tau^2 / (\tau^2 + \sigma^2/n)\): the same formula with \(\tau^2\) in place of \(\mu^2\).)
- Where does this appear in trading? (Shrinking return forecasts towards zero, and sample covariance matrices
  towards a simple target such as a multiple of the identity.)
