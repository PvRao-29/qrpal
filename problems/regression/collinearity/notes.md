### The idea
A coefficient is estimated from the part of its regressor that the other regressors cannot reproduce
(Frisch-Waugh). Collinearity leaves little of that part, so the estimate is noisy. The VIF is how much variance
that costs.

### Derivation
Let \(r_j\) be the residual of \(x_j\) on the other columns and an intercept. Then
\(\hat\beta_j = r_j^\top y / r_j^\top r_j\), and \(r_j^\top r_j = S_{jj}(1 - R_j^2)\) with
\(S_{jj} = \sum_i (x_{ij} - \bar x_j)^2\). So

$$\mathrm{Var}(\hat\beta_j) = \frac{\sigma^2}{S_{jj}\,(1 - R_j^2)} = \frac{\sigma^2}{S_{jj}} \times \mathrm{VIF}_j.$$

Shortcut: \(\mathrm{VIF}_j\) is the \(j\)-th diagonal entry of the inverse of the regressors' correlation matrix.

Two standardised regressors: the centred cross-product matrix and its inverse are

$$n\begin{pmatrix} 1 & \rho \\ \rho & 1 \end{pmatrix}, \qquad
\frac{1}{n(1 - \rho^2)}\begin{pmatrix} 1 & -\rho \\ -\rho & 1 \end{pmatrix}.$$

So \(\mathrm{se}(\hat\beta_1) = \sigma/\sqrt{n(1 - \rho^2)}\), inflated by \(1/\sqrt{1 - \rho^2}\), and
\(\mathrm{Corr}(\hat\beta_1, \hat\beta_2) = -\rho\). For combinations:

$$\mathrm{Var}(\hat\beta_1 + \hat\beta_2) = \frac{2\sigma^2}{n(1 + \rho)}, \qquad
\mathrm{Var}(\hat\beta_1 - \hat\beta_2) = \frac{2\sigma^2}{n(1 - \rho)}.$$

As \(\rho \to 1\) the sum stays well determined; the difference is what blows up.

### Sanity checks
- Inflation: \(\rho = 0.6 \to 1.25\), \(0.8 \to 1.67\), \(0.9 \to 2.29\), \(0.99 \to 7.1\). It is mild until
  \(\rho\) is very high.
- The rule of thumb "VIF above 10" means \(R_j^2 > 0.9\), a standard error \(\sqrt{10} \approx 3.2\) times larger.
- Positive \(\rho\) gives negatively correlated estimates: overshoot one and the other undershoots.

### What it breaks and what it does not
- Intact: unbiasedness, Gauss-Markov, fitted values, \(R^2\), the joint F-test, predictions where the regressors
  keep moving together.
- Broken: individual standard errors, the stability of signs and sizes across samples, numerical conditioning.
- Remedies: drop one (risking omitted-variable bias), combine them (sum, spread, principal components), ridge
  (a little bias for much less variance), or find data where they move apart.

### Usual mistakes
- "Collinearity biases the coefficients." It does not.
- Using the VIF itself, not its square root, as the multiplier on the standard error.
- Looking only at pairwise correlations: a column can be nearly a combination of several others.
- Leaving the intercept out of the auxiliary regressions.

### Follow-ups an interviewer asks next
- Both t-stats are small but the F-test rejects. How? (The confidence region is a thin tilted ellipse: each
  axis interval contains 0, the ellipse does not contain the origin.)
- What does ridge do here? (Shrinks hardest along the low-variance direction \(x_1 - x_2\), pulling the two
  coefficients towards each other.)
- Perfect collinearity? (\(A^\top A\) is singular; coefficients are not unique but fitted values are.)
- Does centring help? (Only against collinearity with the intercept, as with \(x\) and \(x^2\).)
