---
title: Black–Litterman Posterior Returns
difficulty: Medium
order: 7
minutes: 25
tags: black-litterman, bayesian, posterior
---
Plugging raw forecasts into a mean–variance optimiser gives extreme portfolios. Black and Litterman start from
the returns the market already implies, and move them only as far as your views justify.

**Prior.** With covariance \(\Sigma\) (`cov`), market weights \(w_{\text{mkt}}\) and risk aversion \(\delta\)
(`delta`), the **implied returns** are the \(\pi\) for which \(w_{\text{mkt}}\) is the unconstrained
mean–variance optimum, i.e. \(w_{\text{mkt}} = (\delta\Sigma)^{-1}\pi\). The unknown mean return vector is
\(\mu \sim N(\pi, \tau\Sigma)\), with a small scalar \(\tau > 0\) (`tau`).

**Views.** \(k\) linear views \(P\mu = Q + \varepsilon\), \(\varepsilon \sim N(0, \Omega)\): \(P\) is \(k \times n\)
(each row a view portfolio), \(Q\) has \(k\) entries, and \(\Omega\) (`omega`, \(k \times k\), symmetric positive
semidefinite) is the uncertainty of the views. \(\Omega = 0\) means the views are certain.

Return the posterior mean of \(\mu\) given the views.

```
implied_returns(cov: list, w_mkt: list, delta: float) -> list
bl_posterior(cov: list, w_mkt: list, delta: float, tau: float, P: list, Q: list, omega: list) -> list
```

Conventions:
- \(k = 0\) is allowed (`P = []`, `Q = []`, `omega = []`): no views.
- Return `None` when the views cannot be combined: when the \(k \times k\) matrix \(P\tau\Sigma P^\top + \Omega\)
  fails the Cholesky test (a number you are about to take the square root of is at or below \(10^{-10}\) times
  its largest diagonal entry). That happens, for example, with two certain views that say the same thing.
- \(\Omega\) may be zero, so don't invert it.

### Example
```
implied_returns([[0.04]], [1.0], 2.5)                                  -> [0.1]
bl_posterior([[0.04]], [1.0], 2.5, 0.05, [[1]], [0.15], [[0.002]])     -> [0.125]
cov = [[0.04, 0.012, 0.006], [0.012, 0.0225, 0.009], [0.006, 0.009, 0.0625]]
implied_returns(cov, [0.5, 0.3, 0.2], 3)                               -> [0.0744, 0.04365, 0.0546]
bl_posterior(cov, [0.5, 0.3, 0.2], 3, 0.05, [[1, -1, 0]], [0.02], [[0.0005]])
                                                                       -> [0.068194, 0.045977, 0.055265]
```
In the second line the prior (0.1, variance \(\tau\sigma^2 = 0.002\)) and the view (0.15, variance 0.002) are
equally certain, so the posterior is halfway. In the last line the market implies that asset 1 beats asset 2 by
3.075%; the view says 2%, and the posterior spread is 2.22%. Asset 3 is not in the view but moves too, through
its correlations.

### Follow-up: how certain, and what to hold
**Posterior covariance** of \(\mu\) (an \(n \times n\) matrix), and the **tilts**: show that the unconstrained
optimum against the posterior mean, \(w^* = (\delta\Sigma)^{-1}\mu_{\text{BL}}\), always has the form
\(w_{\text{mkt}} + P^\top\Lambda\), the market plus one position in each view portfolio. Return the \(k\) numbers
\(\Lambda\). Both return `None` under the same rule as above.

```
bl_posterior_cov(cov: list, tau: float, P: list, omega: list) -> list
view_tilts(cov: list, w_mkt: list, delta: float, tau: float, P: list, Q: list, omega: list) -> list
```
```
bl_posterior_cov([[0.04]], 0.05, [[1]], [[0.002]])                     -> [[0.001]]
view_tilts(cov, [0.5, 0.3, 0.2], 3, 0.05, [[1, -1, 0]], [0.02], [[0.0005]])  -> [-0.073883]
```

### Constraints
- \(1 \le n \le 8\), \(0 \le k \le 4\); `cov` is positive definite; the rows of \(P\) are linearly independent
  except in the tests that expect `None`.
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you derive the posterior of a normal prior with a linear-Gaussian observation, in the form that does not
  need \(\Omega^{-1}\)?
- Do you know where \(\pi\) comes from (reverse optimisation) and why it is a better anchor than historical means?
- Can you show the "market plus view portfolios" structure of the optimal weights, and say what \(\tau\) and
  \(\Omega\) do to the size of the tilts?
