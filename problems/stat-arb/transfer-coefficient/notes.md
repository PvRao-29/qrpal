### The idea
Change variables to risk units: \(x_i = w_i\sigma_i\) is the risk you take in stock \(i\), \(y_i = a_i/\sigma_i\) is the
alpha per unit of risk. Then expected return is \(x\cdot y\) and risk is \(|x|\), so the IR is \(|y|\cos\theta\): its
best value is \(|y|\), reached when the risk you take points the same way as the risk-adjusted alpha, and the transfer
coefficient is \(\cos\theta\). Constraints tilt \(x\) away from \(y\) and lower the cosine.

### Derivation
- \(\mathrm{IR}(w) = \frac{x\cdot y}{|x|} \le |y|\) (Cauchy-Schwarz), equality for \(x \propto y\), i.e. \(w \propto a/\sigma^2\).
  So \(\mathrm{IR}^* = \sqrt{\sum a_i^2/\sigma_i^2}\) and \(\mathrm{TC} = \frac{x\cdot y}{|x||y|}\).
- With \(a_i = \mathrm{IC}\,\sigma_iz_i\): \(y_i = \mathrm{IC}\,z_i\), \(\mathrm{IR}^* = \mathrm{IC}\sqrt{\sum z_i^2} = \mathrm{IC}\sqrt N\)
  for standardised scores. Hence \(\mathrm{IR} = \mathrm{TC}\cdot\mathrm{IC}\cdot\sqrt N\).
- Long-only: Lagrangian with \(\mu\) for the budget and \(\nu_i \ge 0\) for the bounds:
  \(a_i - \gamma\sigma_i^2w_i - \mu + \nu_i = 0\). Free names: \(w_i = (a_i - \mu)/(\gamma\sigma_i^2)\); bound names:
  \(w_i = -b_i\) with \((a_i - \mu)/(\gamma\sigma_i^2) \le -b_i\). So \(w_i = \max\big((a_i - \mu)/(\gamma\sigma_i^2), -b_i\big)\),
  and \(\sum w_i(\mu)\) is decreasing and piecewise linear: sort the breakpoints \(a_i + \gamma\sigma_i^2b_i\) and solve on
  the right piece.

### Sanity checks
- The unconstrained optimum has TC 1; its negative has TC \(-1\).
- Example 2: \(\mathrm{IR} = 0.05\sqrt4 = 0.1\).
- Long-only: with large benchmark weights nothing binds and the answer is the budget-constrained optimum
  \((a - \bar a)/(\gamma\sigma^2)\) (here \(\bar a\) weighted by \(1/\sigma^2\)). As \(\gamma\) falls (more aggressive), more
  shorts hit their bounds and TC drops.

### Usual mistakes
- Computing TC as the correlation of weights with alphas, without the risk scaling.
- Treating the bound as \(w_i \ge 0\) (that is for total weights, not active ones).
- Solving the bounded QP by clipping the unconstrained solution: clipping breaks the budget, and re-centring
  breaks the bounds; the multiplier \(\mu\) has to move.

### Follow-ups an interviewer asks next
- *Typical TCs?* Unconstrained long-short books are near 1; long-only books with a cap-weighted benchmark are often
  0.3 to 0.6, because most small-cap shorts are impossible.
- *Does breadth really scale like \(\sqrt N\)?* Only for independent bets; correlated forecasts or residuals mean
  the effective breadth is smaller.
- *How do you raise TC?* Relax constraints (130/30), or forecast where you can act (more alphas on large
  benchmark weights).
