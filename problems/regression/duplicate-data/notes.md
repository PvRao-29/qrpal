### The idea
Stacking \(m\) copies multiplies every sum over rows by \(m\). Anything that is a ratio of such sums cannot
move. The only place the row count enters on its own is the degrees of freedom, and the software now thinks it
has \(mn\) independent observations.

### Derivation
For the stacked data \(X_m^\top X_m = m\,X^\top X\) and \(X_m^\top y_m = m\,X^\top y\), so

$$\hat\beta_m = (m X^\top X)^{-1}(m X^\top y) = \hat\beta.$$

The residuals are the old residuals repeated: \(\mathrm{RSS}_m = m\,\mathrm{RSS}\), \(\mathrm{TSS}_m = m\,\mathrm{TSS}\),
so \(R^2\) is unchanged. The variance estimate is

$$\widehat{\mathrm{Var}}_m = \frac{m\,\mathrm{RSS}}{mn - p}\,(m X^\top X)^{-1} = \frac{\mathrm{RSS}}{mn - p}\,(X^\top X)^{-1}
\quad\text{against}\quad \frac{\mathrm{RSS}}{n - p}\,(X^\top X)^{-1}.$$

$$\mathrm{se}_m = \mathrm{se}\,\sqrt{\frac{n - p}{mn - p}}, \qquad t_m = t\,\sqrt{\frac{mn - p}{n - p}}.$$

Adjusted \(R^2 = 1 - (1 - R^2)\frac{mn - 1}{mn - p}\) rises towards \(R^2\).

### Sanity checks
- \(m = 1\): factor 1. Large \(n\): factor \(1/\sqrt m\), so four copies halve the standard error.
- Small \(n\) is worse than \(\sqrt m\): with \(n = 3\), \(p = 2\), doubling takes the degrees of freedom from 1
  to 4 and halves the standard error.
- The t-distribution also gets thinner tails (\(mn - p\) degrees of freedom), so the p-value falls twice over.

### Why it is the same disease as overlapping returns
The formula \(\sigma^2 (X^\top X)^{-1}\) assumes the \(n\) errors are uncorrelated. Copies are errors with
correlation 1. Overlapping \(h\)-day returns sampled daily share \(h - 1\) days with their neighbour, and
positively autocorrelated residuals do the same thing more mildly. In each case the effective sample size is
smaller than the row count, \(\hat\beta\) is still fine, and the naive t-statistic is too big.

### Usual mistakes
- "Nothing changes" (true for \(\hat\beta\) and \(R^2\) only) or "more data, better estimate".
- Quoting \(\sqrt m\) as exact, or forgetting that the reference t-distribution changes too.
- Thinking \(R^2\) improves.

### Follow-ups an interviewer asks next
- Duplicate just one row? (Weighted least squares with weight 2 on that row: the fit moves towards it.)
- How do you get honest standard errors back? (Drop the duplicates, or cluster by original observation; for
  overlapping returns use non-overlapping samples or Newey-West with at least \(h - 1\) lags.)
- Naive t-stat inflation with overlapping \(h\)-day returns and a persistent signal? (Up to about \(\sqrt h\).)
- How would you notice? (Look for exact duplicate rows; for overlapping returns, autocorrelated residuals and a
  Durbin-Watson statistic far below 2.)
