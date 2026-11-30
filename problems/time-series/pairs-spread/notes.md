### The idea
Two prices can each wander like random walks and still be tied together: if some combination
\(y_t - a - b\,x_t\) is stationary, the pair is **cointegrated**, and that combination (the spread) is what you
trade. The hedge ratio is the regression slope, the spread is the residual, and its persistence comes from the
AR(1) fit you already have. The only new difficulty is time: every number behind a trade must be dated before it.

### Derivation
**Hedge ratio.** The \(b\) that minimises \(\mathrm{Var}(y - b x)\) solves
\(-2\,\mathrm{Cov}(x, y) + 2b\,\mathrm{Var}(x) = 0\): \(b = \mathrm{Cov}(x,y)/\mathrm{Var}(x) = \rho\,\sigma_y/\sigma_x\),
which is the OLS slope \(S_{xy}/S_{xx}\). The intercept \(a = \bar y - b\bar x\) makes the spread average zero.

**Half-life.** Regress \(s_t\) on \(s_{t-1}\) as in "Fitting an AR(1)" and convert \(\hat\phi\) with
\(\ln 2/(-\ln\hat\phi)\). Worked example: spread \((-1,-1,0,2,1,1,0,-2)\), \(\hat\phi = 0.5\), half-life 1.

**Rolling signal.** At each \(t\) the hedge ratio, intercept and residual scale come from the window ending at
\(t\), and the position is held over \((t, t+1]\), earning \(p_t[(y_{t+1} - y_t) - b_t(x_{t+1} - x_t)]\). Today's point
sits in its own fit, which caps \(|z_t|\) at \((w-1)/\sqrt{w}\) (1.5 for \(w = 4\), 4.25 for \(w = 20\)).

### Sanity checks
- **The full-sample hedge ratio is look-ahead.** OLS picks the \(b\) that makes the in-sample spread as small as
  possible and exactly uncorrelated with \(x\), using all future prices. Every past trade in a backtest built on it
  knew the future, and the spread looks more mean-reverting than any live version will be.
- **Spurious regression.** Regress one random walk on an independent one (250 points): \(|t| > 1.96\) in about 85%
  of samples, and the residual's fitted \(\hat\phi \approx 0.97\) implies a "half-life" near 20 periods in almost
  every sample. Neither means anything.
- Testing the residual for a unit root needs Engle-Granger critical values (about \(-3.34\) at 5% for two series),
  not Dickey-Fuller's \(-2.86\): the regression already picked the most stationary-looking combination, and with
  \(-2.86\) two independent walks "pass" about 15% of the time.

### Usual mistakes
- Fitting on the whole sample and trading in the past.
- Regressing prices with no intercept, or on returns: the level relationship is the point.
- Treating a short-sample half-life as real without a cointegration test.

### Follow-ups an interviewer asks next
- Is the regression of \(x\) on \(y\) the same pair? (No: its slope is \(\rho\sigma_x/\sigma_y\), not \(1/b\). Total
  least squares is symmetric.)
- Prices or log prices? (Log prices give a hedge in value terms that is stable when levels move a lot.)
- How do you pick the window? (A few half-lives: long enough to estimate \(b\), short enough to follow drift.
  "A Dynamic Hedge Ratio" lets \(b_t\) drift explicitly.)
- What kills pairs trades? (A structural break: a merger or a new business line. The spread turns into a random
  walk, and the signal keeps averaging down.)
