### The idea
The top eigenvectors of the correlation matrix are the directions in which stocks move together: the first is
nearly an equal-weight market portfolio, the next ones sector-like spreads. Regressing each stock on those
eigenportfolios strips out the common moves; what is left is idiosyncratic. Summed over time, the residual is like
the spread of a pair, against a synthetic partner made of factors, and an OU fit turns it into a z-score.

### Derivation
- \(C = Z^\top Z/(T-1)\), \(Cv_j = \lambda_jv_j\). Eigenportfolio returns \(F_j = \sum_i v_{ji}r_i/s_i\). Since
  \(r_i/s_i = Z_i + \bar r_i/s_i\), each \(F_j\) is \(Zv_j\) plus a constant, so \(\mathrm{span}(1, F_1..F_k) =
  \mathrm{span}(1, Zv_1..Zv_k)\). OLS residuals are the projection off that span: flipping the sign of \(v_j\), or
  rotating within a repeated eigenvalue's space, changes the coefficients but not the residuals.
- \(k = 0\): the span is the constant, residuals are demeaned returns. \(k = N\): the span contains every \(Z_i\), so
  every residual is zero.
- s-score: OLS of \(X_t\) on \(X_{t-1}\); \(m = a/(1 - b)\), \(\sigma_{eq}^2 = \mathrm{Var}(\zeta)/(1 - b^2)\). The
  intercept in step 4 makes \(\sum_t\varepsilon_t = 0\), so \(X_{T-1} = 0\) and \(s = -m/\sigma_{eq}\).
- Hand example: \(X = (-2, -4, -6, -4, -2, 0)\): \(b = 4/7\), \(a = -8/7\), RSS \(= 120/7\), \(m = -8/3\),
  \(\sigma_{eq}^2 = 56/11\), \(s = (8/3)/\sqrt{56/11} = 1.18\).

### Sanity checks
- Residuals sum to zero for every stock and are uncorrelated with each eigenportfolio in the sample.
- Rescaling a stock's returns rescales its residuals and leaves everyone else's unchanged (the correlation matrix
  does not move).
- With one strong market factor, \(\lambda_1 \approx 1 + (N-1)\bar\rho\).

### Usual mistakes
- Using the covariance matrix with correlation-matrix eigenvectors (or the reverse): the eigenportfolio weights
  need the \(1/s_i\).
- Regressing on the eigenvectors themselves (length \(N\)) instead of the factor return series (length \(T\)).
- Forgetting the intercept, so the residuals carry each stock's average return and \(X_T \ne 0\).
- Taking an eigen-solver's order or sign as meaningful.

### Follow-ups an interviewer asks next
- *How many factors?* Enough to explain a target share of variance, or the eigenvalues above the Marchenko-Pastur
  edge \((1 + \sqrt{N/T})^2\) (see the random matrix problems in High-Dimensional Statistics).
- *Why centre the m's?* The regression intercepts carry a small common drift, so a common variant subtracts the
  cross-sectional average of \(m\) from each before scoring.
- *What is the trading rule?* Open when \(|s|\) is large (a threshold of order 1), close when it has come most of the
  way back, and only for stocks whose fitted mean reversion is fast enough (a half-life well inside the estimation
  window).
