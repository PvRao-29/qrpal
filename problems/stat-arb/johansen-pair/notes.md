### The idea
If the pair is cointegrated, the changes \(\Delta Y_t\) respond to how far yesterday's levels were from equilibrium:
\(\Pi = \alpha\beta^\top\) has rank 1, with \(\beta^\top Y\) the stationary spread and \(\alpha\) the speeds at which each
price corrects. Maximum likelihood for a reduced-rank regression reduces to canonical correlation analysis between
\(\Delta Y_t\) and \(Y_{t-1}\) (after removing the constant): the largest squared canonical correlation measures the
strongest error-correction, and its direction is \(\beta\).

### Derivation
- Concentrate out \(\mu\): regress both \(\Delta Y_t\) and \(Y_{t-1}\) on a constant (demean) to get \(R_0, R_1\).
- For a given \(\beta\), \(\alpha\) is OLS and the residual covariance is \(S_{00} - S_{01}\beta(\beta^\top S_{11}\beta)^{-1}\beta^\top S_{10}\).
  Its determinant is minimised by solving \(|\lambda S_{11} - S_{10}S_{00}^{-1}S_{01}| = 0\), i.e. the eigenvalues of
  \(S_{11}^{-1}S_{10}S_{00}^{-1}S_{01}\), and the maximised log-likelihood is
  \(-\tfrac T2\sum_{i\le r}\log(1 - \lambda_i)\) plus a constant.
- Likelihood ratio of rank \(r\) against rank 2: \(-T\sum_{i>r}\log(1-\lambda_i)\), the trace statistic.
- Whitening with \(S_{00} = L_0L_0^\top\), \(S_{11} = L_1L_1^\top\) turns the matrix into \(C^\top C\) with
  \(C = L_0^{-1}S_{01}L_1^{-\top}\): symmetric PSD, eigenvalues in \([0, 1)\) (squared correlations).
- 2 by 2: \(\lambda = (\mathrm{tr} \pm \sqrt{\mathrm{tr}^2 - 4\det})/2\); compute the smaller as \(\det/\lambda_1\) to avoid
  cancellation, and \(\log(1 - \lambda)\) with `log1p`. Eigenvector from either row of \((M - \lambda_1I)v = 0\).

### Sanity checks
- Swapping \(y\) and \(x\) permutes the coordinates: same \(\lambda\)s, hedge ratio \(1/b\).
- Rescaling a series leaves the \(\lambda\)s unchanged (canonical correlations are scale-free) and rescales \(b\).
- Two independent random walks give small \(\lambda\)s and a trace statistic usually below 15.5; a fast-reverting spread
  gives \(\lambda_1\) of 0.3 to 0.5 and a statistic in the hundreds.

### Usual mistakes
- Using levels at \(t\) instead of \(t-1\) in \(R_1\), or forgetting to demean both blocks when there is a constant.
- Reading \(\lambda\) as a correlation (it is a squared one) or using \(\log\lambda\).
- Comparing the trace statistic with \(\chi^2\) quantiles: under the null it has a Dickey-Fuller-type distribution,
  with its own tables, which depend on how the constant enters.
- Normalising the eigenvector on the wrong coordinate.

### Follow-ups an interviewer asks next
- *With lagged differences?* Regress \(\Delta Y_t\) and \(Y_{t-1}\) on the lagged \(\Delta Y\)s (and the constant) first;
  the residuals replace \(R_0, R_1\). The rest is unchanged.
- *Trace or max-eigenvalue statistic?* \(-T\log(1-\lambda_{r+1})\) tests rank \(r\) against \(r+1\); the trace tests
  against full rank. They usually agree.
- *What does \(\alpha\) tell you?* Which leg does the correcting. If only \(y\) responds, \(x\) leads and \(y\) follows,
  which matters for which leg you trade passively.
