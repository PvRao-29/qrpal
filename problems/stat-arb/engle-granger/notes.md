### The idea
If \(y\) and \(x\) are cointegrated, the right combination is stationary and its changes are pulled back toward zero:
regress \(\Delta e_t\) on \(e_{t-1}\) and the slope \(\gamma\) is negative. If not, \(e\) is a random walk and
\(\gamma = 0\). The lagged changes soak up short-run autocorrelation in \(\Delta e\), so that \(\gamma\) measures only
the pull toward the mean.

### Derivation
- Step 1 is plain OLS. The residuals sum to zero and are uncorrelated with \(x\) in the sample, which is why the ADF
  regression on them needs no constant.
- Step 2: build \(X\) with columns \(e_{t-1}, \Delta e_{t-1}, \dots, \Delta e_{t-p}\) over \(t = p+1..n-1\), solve the
  normal equations, and use \(\mathrm{Var}(\hat\gamma) = s^2[(X^\top X)^{-1}]_{11}\). By Frisch-Waugh-Lovell the same
  number comes from residualising \(e_{t-1}\) and \(\Delta e_t\) on the lag columns and running a one-variable
  regression: \(\hat\gamma = \langle q, r\rangle/\langle q, q\rangle\), \(\mathrm{se}^2 = s^2/\langle q, q\rangle\).
- Hand example: \(\Delta e = (-2, 3, -2)\) on \(e_{t-1} = (1, -1, 2)\): \(\hat\gamma = -9/6\), residuals
  \((-0.5, 1.5, 1)\), RSS 3.5 over 2 degrees of freedom, \(t = -1.5\sqrt{6/1.75} = -2.78\).

### Sanity checks
- Two independent random walks (250 points): 90% of statistics fall between \(-3.3\) and \(-0.6\); a cointegrated pair with a spread
  half-life of a few days: below \(-5\) with a few hundred points.
- The statistic is unit-free: rescaling either leg or the spread leaves it unchanged.
- A level series that reverts around 100 looks like a unit root (statistic near 0) under the no-constant
  regression: the constant matters when the mean is not zero.

### Usual mistakes
- Comparing with \(-1.65\) or \(-1.96\): the distribution under a unit root is skewed left (Dickey-Fuller), and
  step 1 makes it more so. With Dickey-Fuller's \(-2.86\), two independent walks "pass" about 14% of the time (250 points, no lags).
- Off-by-one rows: the first usable row needs \(p\) lagged changes, so it is \(t = p+1\), and the degrees of freedom
  are \(m - k\), not \(n - 1\).
- Running ADF on prices with a constant and on residuals with one too (harmless numerically, but the critical
  values change).
- Testing every pair in a universe at 5% and trading the "significant" ones: with 1,000 pairs, 50 pass by chance.

### Follow-ups an interviewer asks next
- *Which leg goes on the left?* The test is not symmetric in finite samples: the two regressions give different
  residuals and statistics. Johansen is symmetric (see "Johansen for a Pair").
- *How do you choose \(p\)?* By an information criterion, or the largest \(p\) whose last lag is significant; too
  few lags distorts the size, too many cost power.
- *What does a significant result buy you?* Evidence that the spread is stationary in this sample, and a half-life
  (\(\hat\phi = 1 + \hat\gamma\) when \(p = 0\)). Not that it stays so: structural breaks are the main risk.
