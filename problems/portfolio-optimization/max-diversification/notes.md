### The idea
The ratio is scale-invariant, so fix the numerator instead of the budget. Writing each position in units of
risk, \(y_i = \sigma_iw_i/\sigma^\top w\), turns the numerator into \(\mathbf 1^\top y = 1\) and the squared
denominator into \(y^\top Cy\) with \(C\) the correlation matrix. So the most diversified portfolio is the
long-only minimum-variance portfolio of a world in which every asset has volatility one, converted back to
capital weights by dividing by the volatilities.

### Derivation
For \(w \ge 0\), \(w \ne 0\): \(\text{DR}(w)^{-2} = w^\top\Sigma w/(\sigma^\top w)^2 = y^\top Cy\) because
\(\Sigma = DCD\) with \(D = \operatorname{diag}(\sigma)\) and \(Dw = (\sigma^\top w)\,y\). Minimise \(y^\top Cy\)
over the simplex (active set, as in the long-only mean–variance problem with \(\mu = 0\)), then
\(w_i \propto y_i/\sigma_i\).

KKT for that problem: \((Cy)_i = y^\top Cy\) for held assets and \((Cy)_i \ge y^\top Cy\) for the others. Since
\(\rho(R_i, R_p) = (Cy)_i/\sqrt{y^\top Cy}\),

$$\rho(R_i, R_p) = \frac{1}{\text{DR}^*} \ \text{ for every held asset}, \qquad \rho(R_i, R_p) \ge \frac{1}{\text{DR}^*} \ \text{ for every asset left out}.$$

Without the sign constraints the answer would be \(w \propto \Sigma^{-1}\sigma\), the tangency portfolio for
expected returns proportional to volatility.

### Sanity checks
- Two assets, any \(\rho < 1\): \(y = (\tfrac12, \tfrac12)\), so \(w \propto 1/\sigma\) (and \(\text{DR} = \sqrt{2/(1+\rho)}\)).
- Uncorrelated or constant-correlation assets: inverse volatility, the same as risk parity.
- \(\text{DR}^2\) is the "effective number of independent bets" in this portfolio; it cannot exceed \(n\) for
  long-only weights when correlations are non-negative.
- Scaling one asset's volatility by \(f\) divides its weight by \(f\) (before renormalising) and changes
  nothing else.

### Usual mistakes
- Maximising the ratio directly with a generic optimiser on the budget simplex and stopping at a non-stationary
  point: the ratio is not concave in \(w\).
- Forgetting to convert back from \(y\) to \(w\) (or multiplying by \(\sigma\) instead of dividing).
- Expecting every asset to be held: an asset that is highly correlated with a combination of the others adds
  no diversification and is dropped.
- Applying the ratio to long-short portfolios, where it is no longer bounded by the long-only arguments and its
  interpretation breaks.

### Follow-ups an interviewer asks next
- *When is the most-diversified portfolio the max-Sharpe portfolio?* When expected excess returns are proportional
  to volatility (every asset has the same Sharpe ratio), without constraints.
- *How does it compare with risk parity and minimum variance?* With a constant correlation, maximum
  diversification and risk parity both give inverse volatility, while minimum variance tilts even harder towards
  the low-volatility assets (\(w_i \propto (1/\sigma_i)(1/\sigma_i - k)\) for a constant \(k \ge 0\)). In general,
  minimum variance chases low volatility, maximum diversification chases low correlation, and risk parity holds
  every asset.
- *Is it stable with an estimated covariance?* It depends on the correlation matrix only (plus volatilities as a
  final rescaling), so cleaning or shrinking the correlation matrix helps directly.
