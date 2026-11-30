### The idea
\(\hat\beta - \beta = (A^\top A)^{-1} A^\top \varepsilon\) is a weighted sum of the errors. Its variance depends on
how the errors actually vary and co-vary, not on how you wish they did. The classical formula hard-codes
"equal variance, no correlation"; the sandwich keeps the same bread and estimates the meat from the residuals.

### Derivation
$$\mathrm{Var}(\hat\beta) = (A^\top A)^{-1} A^\top \Omega A\, (A^\top A)^{-1}, \qquad
A^\top \Omega A = \sum_{s,t} \Omega_{st}\, a_s a_t^\top .$$

- \(\Omega = \sigma^2 I\): the meat is \(\sigma^2 A^\top A\) and everything collapses to \(\sigma^2 (A^\top A)^{-1}\).
- \(\Omega\) diagonal: the meat is \(\sum_t \sigma_t^2 a_t a_t^\top\). Each \(\sigma_t^2\) cannot be estimated, but
  the **sum** can: replace \(\sigma_t^2\) by \(e_t^2\) (White). With one regressor,
  \(\widehat{\mathrm{Var}}(\hat b) = \sum (x_t - \bar x)^2 e_t^2 / S_{xx}^2\).
- \(\Omega\) with correlation between nearby times: add \(e_t e_{t-l}\,(a_t a_{t-l}^\top + a_{t-l} a_t^\top)\) for
  \(l \le L\). The Bartlett weights \(1 - l/(L+1)\) make the estimate a sum of squares of windowed sums of
  \(e_t a_t\), so it can never go negative.

### Sanity checks
- Five points: the slope's robust variance is \(3.44/100\), se 0.185 against the classical 0.283. Robust is
  **smaller** here because the big residual sits at \(\bar x\), where it cannot tilt the line. Robust is larger
  when the noise grows away from \(\bar x\).
- All \(e_t^2\) equal (the \(2 \times 2\) design): HC0 = classical \(\times \sqrt{(n - p)/n}\).
- Simulation, \(n = 100\), error sd proportional to \(|x|\): the classical se averages 0.59 of the true sampling
  sd and a true null is rejected 25% of the time at the 5% level; HC0 averages 0.95 and rejects 7%.
- AR(1) errors **and** AR(1) regressor, both with \(\phi = 0.7\), \(n = 200\): classical and HC0 give 0.57 and
  0.56 of the truth, Newey-West 0.80 with 4 lags and 0.85 with 12.

### Why overlapping returns and duplicated rows inflate t-stats
The variance of the slope is inflated by roughly \(\sum_l \rho_x(l)\,\rho_\varepsilon(l)\): it takes persistence in
**both** the regressor and the error. Daily samples of \(h\)-day returns have error autocorrelation
\(1 - l/h\); against a slow signal (\(\rho_x \approx 1\)) the sum is \(h\), so the naive t-stat is too big by
about \(\sqrt h\) (2.2 for weekly, 4.6 for monthly overlap). Stacking \(m\) copies is the extreme case,
correlation 1 within each group: too big by \(\sqrt m\). HC0 does **not** help there (it also shrinks by
exactly \(\sqrt m\)), because it only repairs the diagonal of \(\Omega\).

### What "robust" does not fix
- The coefficients. Omitted variables, measurement error and look-ahead bias pass straight through.
- Small samples. Both estimators are biased downwards; HC3 divides each \(e_t\) by \(1 - h_{tt}\) to compensate.
- Correlation you did not model: across assets on the same day (cluster by date), or beyond \(L\) lags.
- Efficiency. OLS is no longer the best linear estimator; weighting by inverse variance is.

### Usual mistakes
- "Heteroskedasticity biases the slope." It does not; only the standard errors are wrong.
- Believing robust standard errors are always larger.
- Weights \(1 - l/L\), dropping the transposed term, or using too few lags for the overlap (\(L \ge h - 1\) is
  the bare minimum, and Bartlett still under-weights).

### Follow-ups an interviewer asks next
- If you know \(\mathrm{Var}(\varepsilon_t) \propto v_t\)? (Weighted least squares with weights \(1/v_t\): efficient,
  and the classical formula is valid again.)
- How do you detect the problem? (Residuals against fitted values, Breusch-Pagan or White test; residual
  autocorrelation or Durbin-Watson.)
- A panel of 500 stocks on 250 days? (Errors are correlated across stocks within a day: cluster by day, or run
  Fama-MacBeth.)
- How many lags? (Grow with \(n\); a common rule is about \(4\,(n/100)^{2/9}\), and at least the overlap.)
