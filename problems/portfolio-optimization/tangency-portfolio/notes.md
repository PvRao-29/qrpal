### The idea
With cash available, the Sharpe ratio does not care how much you hold, only in which direction: it is invariant
to scaling \(w\) by any \(c > 0\). So "maximise the Sharpe ratio" is a question about a direction in weight
space, and Cauchy–Schwarz in the inner product defined by \(\Sigma\) answers it in one line. Normalising the
direction to a budget is a separate, cosmetic step, and it is where the sign trap lives.

### Derivation
Write \(e^\top w = (\Sigma^{-1}e)^\top\Sigma w = \langle \Sigma^{-1}e, w\rangle_\Sigma\). Cauchy–Schwarz gives

$$e^\top w \le \sqrt{e^\top\Sigma^{-1}e}\,\sqrt{w^\top\Sigma w},$$

with equality iff \(w = c\,\Sigma^{-1}e\), \(c > 0\). Hence \(\text{SR}_{\max} = \sqrt{H}\), \(H = e^\top\Sigma^{-1}e\).
The tangency portfolio is \(w_T = \Sigma^{-1}e / (\mathbf 1^\top\Sigma^{-1}e)\); its Sharpe ratio is
\(\operatorname{sign}(\mathbf 1^\top\Sigma^{-1}e)\sqrt H\).

For the capital market line, the first-order condition of \(r_f + e^\top w - \tfrac\gamma2 w^\top\Sigma w\) is
\(e = \gamma\Sigma w\), so \(w = \Sigma^{-1}e/\gamma\): mean \(r_f + H/\gamma\), volatility \(\sqrt H/\gamma\).
Every investor sits on the line \(\text{mean} = r_f + \sqrt H\cdot\text{vol}\).

### Sanity checks
- Uncorrelated assets: \(H = \sum_i (e_i/\sigma_i)^2\), so Sharpe ratios add in quadrature
  (\(\sqrt{0.3^2 + 0.267^2} = 0.401\) in the example). Weights are \(e_i/\sigma_i^2\), not \(e_i/\sigma_i\).
- One asset: the tangency portfolio is the asset, \(\text{SR} = |e|/\sigma\) with the sign of \(e\).
- In terms of the frontier constants \(a = \mathbf 1^\top\Sigma^{-1}\mathbf 1\), \(b = \mathbf 1^\top\Sigma^{-1}\mu\),
  \(c = \mu^\top\Sigma^{-1}\mu\): \(H = c - 2br_f + ar_f^2\), and the tangency portfolio is on the upper branch iff
  \(r_f < b/a\), the mean of the global minimum-variance portfolio.

### Usual mistakes
- Maximising \(e^\top w\) subject to \(\mathbf 1^\top w = 1\) and a variance target, and getting lost in two
  multipliers, instead of using scale invariance.
- Reporting \(\Sigma^{-1}e\) normalised to sum to one as "the max-Sharpe portfolio" without checking the sign of
  the sum. When \(r_f\) is above \(b/a\), that portfolio has the most negative Sharpe ratio on the frontier.
- Forgetting the risk-free rate (using \(\mu\) where \(e\) belongs), which tilts the portfolio towards
  high-mean, high-risk assets.
- Dividing by a sum that is almost zero: the tangency weights blow up as \(r_f \to b/a\) even though the optimal
  *position* \(\Sigma^{-1}e/\gamma\) stays perfectly finite.

### Follow-ups an interviewer asks next
- *Two assets, same Sharpe, correlation \(\rho\): what is the combined Sharpe?* \(\text{SR}\sqrt{2/(1+\rho)}\).
- *Why do the tangency weights look so extreme in practice?* \(\Sigma^{-1}\) amplifies small mean differences
  along low-variance directions; estimation error in \(\mu\) is the main culprit.
- *What if borrowing costs more than lending?* The line has a kink: two tangency portfolios (one per rate) and a
  stretch of the risky frontier between them.
- *How does the answer relate to regression?* The tangency weights are proportional to the coefficients of
  regressing a constant on the excess returns without an intercept (Britten-Jones), which gives standard errors
  for the weights.
