### The idea
A regression coefficient is a covariance divided by a variance. Leave a variable out and \(x_1\) is credited
with its own effect plus the effect of whatever it helps predict. Measurement error and "controlling for" are
the same calculation seen from two other sides.

### Derivation
**Short regression.** The noise is independent of \(x_1\), so

$$\mathrm{Cov}(y, x_1) = b_1 \mathrm{Var}(x_1) + b_2 \mathrm{Cov}(x_1, x_2), \qquad
\text{slope} = b_1 + b_2\,\frac{\mathrm{Cov}(x_1, x_2)}{\mathrm{Var}(x_1)} = b_1 + b_2\,\rho\,\frac{s_2}{s_1}.$$

The factor \(\delta = \rho s_2/s_1\) is the slope of \(x_2\) on \(x_1\): short = long + (effect of omitted)
\(\times\) (omitted regressed on included).

**Noisy regressor.** \(\mathrm{Cov}(y, x + u) = \beta\,\mathrm{Var}(x)\) and
\(\mathrm{Var}(x + u) = \sigma_x^2 + \sigma_u^2\), so

$$\text{slope} = \beta\,\frac{\sigma_x^2}{\sigma_x^2 + \sigma_u^2}.$$

It is omitted-variable bias with \(-\beta u\) as the omitted term: \(y = \beta\tilde x - \beta u + \varepsilon\).

**Anatomy (Frisch-Waugh-Lovell).** Split \(x_j = \hat x_j + r_j\), with \(\hat x_j\) the fit from the other
columns and \(r_j\) the residual. \(r_j\) is orthogonal to every other column and to the full-regression
residual, so taking the inner product of \(y = A\hat\beta + e\) with \(r_j\) leaves

$$\hat\beta_j = \frac{r_j^\top y}{r_j^\top r_j}.$$

### Sanity checks
- \(\rho = 0\) or \(b_2 = 0\): no bias. Otherwise the bias has the sign of \(b_2 \rho\).
- \(b_1 = 1\), \(b_2 = -2\), \(\rho = 0.5\), equal spreads: the slope is exactly 0.
- Noise variance equal to signal variance halves the slope. Attenuation shrinks, never flips the sign.
- Orthogonal columns: partial slope = simple slope.

### Usual mistakes
- Writing \(b_1 + b_2 \rho\) and dropping \(s_2/s_1\).
- Claiming noise in \(y\) biases the slope. It only widens the standard error.
- Residualising column \(j\) without an intercept in the first-stage regression.
- Believing an omitted variable is harmless because it is "small": what matters is \(b_2 \delta\).

### Follow-ups an interviewer asks next
- Omit a relevant variable that is uncorrelated with \(x_1\)? (No bias; larger residual variance, so a larger
  standard error.)
- Add an irrelevant variable? (No bias; the variance of the others rises if it is correlated with them.)
- How do you undo attenuation? (An instrument, or divide by the reliability ratio if you know the noise
  variance, or average repeated measurements.)
- With several regressors, does noise in one still bias only towards zero? (Its own coefficient, yes; the
  others can move in either direction.)
