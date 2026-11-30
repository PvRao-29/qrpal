### The idea
Linear costs scale with AUM like the alpha does, so they only lower the edge. Square-root impact grows faster, as
\(A^{3/2}\), so the dollar P&L is a concave hump: rising, then falling, then negative. Capacity is where the hump
peaks (or, for a firm that charges for capital, where the marginal dollar stops paying its cost).

### Derivation
- Impact: per rebalance \(\sum_i Q_iY\sigma_i\sqrt{Q_i/V_i} = A^{3/2}\,Y\sum_i\sigma_i\theta_i^{3/2}/\sqrt{V_i}\); times
  \(m\) a year gives \(K\).
- \(\mathrm{net}'(A) = (\alpha - c) - \tfrac32KA^{1/2} = 0\): \(A^* = \big(\tfrac{2(\alpha - c)}{3K}\big)^2\).
  \(\mathrm{net}(A^*) = A^*\big((\alpha - c) - \tfrac23(\alpha - c)\big) = (\alpha - c)A^*/3\). Zero again at
  \(A_0 = ((\alpha - c)/K)^2 = \tfrac94A^*\).
- Allocation: Lagrangian \(\sum(a_ix_i - k_ix_i^{3/2}) - \mu(\sum x_i - A)\): funded strategies have equal marginal net
  alpha \(a_i - \tfrac32k_i\sqrt{x_i} = \mu\), unfunded ones \(a_i \le \mu\). So \(x_i = \big((a_i - \mu)^+/(1.5k_i)\big)^2\).
  The funded set is always the strategies with the largest \(a_i\); on it the budget is a quadratic in \(\mu\).
  Solving for \(t = a_{\max} - \mu\) instead of \(\mu\) avoids cancelling \(a_i - \mu\) for the best strategy.

### Sanity checks
- At \(A^*\) the strategy keeps a third of its gross edge in dollars: \(\mathrm{net}(A^*)/A^* = (\alpha - c)/3\), while
  impact costs \(\tfrac23(\alpha - c)\) per dollar.
- \(K \propto \sqrt{\text{turnover}^3/V}\): doubling volume raises \(A^*\) by 2 (as \(1/K^2\)); doubling turnover cuts it
  by 8.
- Two identical strategies split capital evenly; a small book goes entirely to the best strategy.

### Usual mistakes
- Maximising return on capital instead of dollar P&L (that is maximised at \(A \to 0\)).
- Treating impact as linear in size (then there is no interior optimum, only a break-even).
- Allocating in proportion to alphas, or to capacities: the KKT condition equalises marginal net alpha, not
  average.
- Writing \(x_i = c_i(a_i - \mu)^2\) with \(\mu\) close to \(a_i\): the difference loses digits.

### Follow-ups an interviewer asks next
- *Where does \(Y\) come from?* Fitting impact against participation rate on your own fills (see "How Fast to Trade"
  in Market Making); typical values are of order 0.5 to 1.
- *Does trading slower raise capacity?* Lower turnover lowers impact but lets alpha decay (see "Alpha Decay and the
  Holding Period"); the two are optimised together.
- *Crowding?* Other funds trading the same signal add to your impact, lowering everyone's capacity.
