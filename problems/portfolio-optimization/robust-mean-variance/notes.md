### The idea
The adversary picks the mean inside an ellipsoid, and the worst case for a linear function over an ellipsoid is
found by Cauchy–Schwarz: it costs \(\kappa\) times the \(\Omega\)-norm of the portfolio. So robustness is a
penalty \(\kappa\sqrt{w^\top\Omega w}\), a norm (not a square), which is smooth away from zero and has a kink at
\(w = 0\). Freezing the norm at a value \(s\) makes the optimality conditions linear again; the only unknown left
is that one number.

### Derivation
**Inner problem.** Write \(\mu = \hat\mu + \Omega^{1/2}v\), \(\lVert v\rVert \le \kappa\). Then
\(\mu^\top w = \hat\mu^\top w + v^\top\Omega^{1/2}w \ge \hat\mu^\top w - \kappa\lVert\Omega^{1/2}w\rVert\), with equality at
\(\mu^* = \hat\mu - \kappa\,\Omega w/\sqrt{w^\top\Omega w}\).

**Robust problem with a budget.** Stationarity of \(\hat\mu^\top w - \kappa s(w) - \tfrac\gamma2 w^\top\Sigma w - \lambda(\mathbf 1^\top w - 1)\):

$$\hat\mu - \frac{\kappa}{s}\Omega w - \gamma\Sigma w - \lambda\mathbf 1 = 0 \quad\Longrightarrow\quad w(s) = A(s)^{-1}(\hat\mu - \lambda\mathbf 1),\ \ A(s) = \gamma\Sigma + \tfrac{\kappa}{s}\Omega,$$

with \(\lambda\) set by the budget. Solve \(\phi(s) = \sqrt{w(s)^\top\Omega w(s)} - s = 0\). At \(s \to 0^+\),
\(w(s)\) is the minimum-\(\Omega\) portfolio and \(\phi > 0\); at \(s \to \infty\), \(w(s)\) is plain mean–variance and
\(\phi < 0\). Every root yields a KKT point of a strictly concave problem, so there is exactly one: bracket it and
bisect.

**With \(\Omega = \Sigma\).** \(w = w_{\text{gmv}} + t\,z\) with \(z = \Sigma^{-1}(\hat\mu - \tfrac ba\mathbf 1)\) and
\(t = 1/(\gamma + \kappa/s)\), \(s^2 = 1/a + t^2 z^\top\Sigma z\): the robust portfolio is a frontier portfolio with
a smaller tilt, as if risk aversion had risen from \(\gamma\) to \(\gamma + \kappa/s\).

**Without a budget.** \(0\) is optimal iff \(\hat\mu\) lies in \(\kappa\Omega^{1/2}\)(unit ball), i.e.
\(\hat\mu^\top\Omega^{-1}\hat\mu \le \kappa^2\). Otherwise \(w(s) = A(s)^{-1}\hat\mu\) and the same root search.
For \(\Omega = \Sigma\): \(w = \tfrac1\gamma\big(1 - \kappa/\theta\big)^+\Sigma^{-1}\hat\mu\), \(\theta = \sqrt{\hat\mu^\top\Sigma^{-1}\hat\mu}\).

### Sanity checks
- \(\kappa = 0\): mean–variance. \(\kappa \to \infty\) with a budget: the minimum-\(\Omega\) portfolio, which no
  longer depends on \(\hat\mu\).
- Without a budget and \(\Omega = \Sigma\), the position is the mean–variance one scaled by \((1 - \kappa/\theta)^+\):
  a positive-part James–Stein-type shrinkage of the Sharpe ratio.
- The worst-case mean of a portfolio is concave in \(w\), so the robust problem stays convex.

### Usual mistakes
- Minimising over a box \(|\mu_i - \hat\mu_i| \le \delta_i\) instead (that gives an L1 penalty \(\delta^\top|w|\), a
  different problem).
- Writing the penalty as \(\kappa\,w^\top\Omega w\) (squared): that is just a different covariance, with no
  threshold at zero and no fixed point.
- Searching for \(\lambda\) and \(s\) jointly with a 2-D Newton method without a bracket; the scalar structure gives
  a safe bracket for free.
- Dividing by \(s\) at \(w = 0\) in the unbudgeted case instead of testing the subgradient condition first.

### Follow-ups an interviewer asks next
- *How do you pick \(\kappa\)?* For \(\hat\mu\) from \(T\) observations, \(\Omega = \Sigma/T\) and
  \(\kappa^2 = \chi^2_{n}\) quantile gives a confidence ellipsoid.
- *Is this the same as Bayesian shrinkage?* Not quite: Black–Litterman shrinks the mean; robust optimisation
  penalises the norm of the position. With \(\Omega = \Sigma\) both scale the tangency direction down.
- *What solver would you use in production?* A second-order cone programme (interior point), which also handles
  long-only and other constraints.
- *Uncertainty in \(\Sigma\) too?* Then the worst case over a set of covariances adds another norm-type penalty;
  for a spectral-norm ball around \(\hat\Sigma\) it is \(\rho\lVert w\rVert^2\), i.e. ridge.
