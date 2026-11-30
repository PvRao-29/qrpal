### The idea
Write the trade as \(d = w - w^0\). The objective is a smooth concave quadratic in \(d\) minus \(\lambda\lVert d\rVert_1\):
a lasso in which each coefficient is a trade. In one dimension the answer is the soft threshold: compute the
frictionless target, then move from where you are towards it, but stop \(\lambda/(\gamma\sigma^2)\) short, and
don't move at all if it is closer than that. With correlations, each coordinate's frictionless target depends on
the others, which is exactly what coordinate descent handles.

### Derivation
One coordinate, others fixed: maximise \(c_iw_i - \tfrac{a_i}{2}w_i^2 - \lambda|w_i - w^0_i|\) with
\(a_i = \gamma\Sigma_{ii}\) and \(c_i = \mu_i - \gamma\sum_{j\ne i}\Sigma_{ij}w_j\). With \(t_i = c_i/a_i\):

$$w_i = w^0_i + \operatorname{soft}\!\Big(t_i - w^0_i,\ \frac{\lambda}{a_i}\Big), \qquad \operatorname{soft}(z, \alpha) = \operatorname{sign}(z)\max(|z| - \alpha, 0).$$

Diagonal \(\Sigma\): \(c_i = \mu_i\) and one pass is the answer. In general, the optimality conditions are
\(\mu_i - \gamma(\Sigma w)_i = \lambda\operatorname{sign}(w_i - w^0_i)\) for traded assets and
\(|\mu_i - \gamma(\Sigma w)_i| \le \lambda\) for the others. At \(w = w^0\) these say

$$\lambda \ge \lambda_{\max} = \max_i\,|\mu_i - \gamma(\Sigma w^0)_i| = \lVert\nabla_w U(w^0)\rVert_\infty .$$

Coordinate descent converges because the non-smooth term is separable (Tseng's theorem); each update is exact,
and the objective never gets worse.

### Sanity checks
- \(\lambda = 0\): the frictionless optimum \(\Sigma^{-1}\mu/\gamma\).
- \(\lambda \ge \lambda_{\max}\): no trade. Just below it, only the asset with the largest gradient trades.
- One asset: identical to the no-trade band with equal buying and selling costs and no impact.
- The traded assets do **not** end at their frictionless targets: they end where the marginal utility equals
  the cost, \(\pm\lambda\).

### Usual mistakes
- Thresholding the frictionless *solution* \(\Sigma^{-1}\mu/\gamma\) coordinate by coordinate. With correlations
  that is not the optimum; you must re-solve as assets drop out (the lasso is not "OLS then threshold").
- Shrinking towards zero instead of towards the current holdings (penalising positions, not trades).
- Stopping the descent after a fixed small number of sweeps. With high correlations it converges slowly; test the
  change per sweep, or polish on the final pattern of traded assets.

### Follow-ups an interviewer asks next
- *Why L1 and not L2 for costs?* Proportional costs (spread, commission) are L1 and create a no-trade region; impact
  is closer to quadratic or 3/2-power and creates partial trading. Real models use both.
- *What changes with a budget constraint \(\mathbf 1^\top w = 1\)?* A multiplier enters every coordinate's target;
  coordinate descent on one coordinate breaks the budget, so you update pairs (as in SMO) or use ADMM.
- *How does the solution path in \(\lambda\) look?* Piecewise linear, like the lasso path (LARS): assets stop
  trading one at a time as \(\lambda\) grows.
- *Multi-period?* Penalise trades in every period and the optimal policy trades partially towards an aim
  portfolio that averages current and future targets (Gârleanu and Pedersen for quadratic costs).
