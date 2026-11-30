## Why this matters
A quant researcher's forecasts only make money once they become positions. Portfolio optimisation is that last
step: given expected returns, a risk model, constraints and costs, choose the weights. It is also where most of
the damage from a noisy forecast or a bad covariance matrix happens, so the job is as much about knowing what an
optimiser amplifies as about solving it.

## From zero

**Weights, return and risk.** A portfolio is a vector \(w\) of positions as fractions of capital. Its expected
return is \(w^\top\mu\) and its variance \(w^\top\Sigma w\), where \(\Sigma\) is the covariance matrix of asset
returns. Two conventions keep coming back, and every statement must say which one applies: a **budget**
\(\mathbf 1^\top w = 1\) (fully invested), or **cash** that absorbs \(1 - \mathbf 1^\top w\) and earns the
risk-free rate. Example: weights \((0.5, 0.5)\), volatilities 20% and 30%, correlation 0.5: the variance is
\(0.25 \cdot 0.04 + 0.25 \cdot 0.09 + 2 \cdot 0.25 \cdot 0.03 = 0.0475\), a volatility of 21.8%, well below the
average of 25%.

**Mean–variance utility.** The workhorse objective is \(U(w) = w^\top\mu - \tfrac{\gamma}{2}w^\top\Sigma w\) with
risk aversion \(\gamma\). It is a concave quadratic, so the optimum (without constraints) is where the gradient
\(\mu - \gamma\Sigma w\) vanishes: a linear system. Solve it with a factorisation (Cholesky), never by forming
\(\Sigma^{-1}\).

**Constraints and multipliers.** An equality constraint enters through a Lagrange multiplier, and the
multiplier is a price: how much the objective improves per unit of relaxation. Inequalities (no shorting, caps)
use the KKT conditions: stationarity with a multiplier for every constraint, multipliers of binding
inequalities of the right sign, and **complementary slackness** (a multiplier is zero unless its constraint
binds). For a concave objective these conditions are not only necessary but sufficient, so checking them
proves optimality.

**Ratios are scale-free.** The Sharpe ratio, the information ratio and the diversification ratio do not change
when every weight is multiplied by \(c > 0\). Maximising such a ratio is really choosing a direction; you may
fix any convenient normalisation (the numerator, the variance) and impose the budget afterwards. Watch the sign
when you rescale by a sum that can be negative.

**Homogeneity and risk decomposition.** A function with \(f(cw) = cf(w)\) for \(c > 0\) satisfies Euler's
theorem: \(f(w) = \sum_i w_i\,\partial f/\partial w_i\). Volatility, VaR and expected shortfall are all of this kind,
which is what lets a risk report split a total risk across positions with nothing left over.

**Costs.** Proportional trading costs add \(c\,|w - w_0|\) to the objective: a kink at "do not trade". At a kink
the optimality condition is a subgradient inclusion (zero must lie between the left and right derivatives), and
the result is a region of starting points where trading is not worth it. Quadratic (impact) costs instead make
you trade part of the way.

**Estimation error.** \(\mu\) and \(\Sigma\) are estimated, and the optimiser loves the directions where the
estimates look best, which are disproportionately the directions where they are most wrong. Errors in means are
far worse than errors in covariances: a mean is estimated to about \(\sigma/\sqrt T\), so one year of data says
almost nothing about it. The remedies are all forms of regularisation: constraints (long-only), shrinkage,
Bayesian priors centred on something sensible (Black–Litterman uses the market's implied returns), robust
uncertainty sets, and heuristics that ignore means altogether (risk parity, hierarchical risk parity, 1/N).

**Tail risk.** Variance treats gains and losses alike. The conditional value at risk (expected shortfall) at
level \(\beta\) is the average loss in the worst \(1 - \beta\) of outcomes. On a finite set of scenarios it is
convex and piecewise linear in \(w\), and a maximum of the form \(\max(x, 0)\) can be written with an auxiliary
variable \(u \ge x\), \(u \ge 0\), which is how such objectives become linear programmes.

## The moves
1. **Write the Lagrangian, then interpret the multipliers.** Most closed forms in this topic come from a first-order
   condition plus one or two constraints, reduced to a \(2 \times 2\) system in scalars such as
   \(\mathbf 1^\top\Sigma^{-1}\mathbf 1\) and \(\mathbf 1^\top\Sigma^{-1}\mu\).
2. **Use scale invariance** to drop a constraint, solve, and normalise at the end.
3. **Guess the active set, verify with KKT.** With bounds, guess which constraints bind, solve the equality
   problem, and check signs of weights and multipliers; change one guess at a time.
4. **Turn equations into a convex problem.** A system like "every asset contributes the same" can be the
   stationarity condition of a strictly convex function, which gives existence, uniqueness and Newton's method.
5. **Freeze the hard scalar.** If the conditions are linear once one number (a norm, a multiplier) is fixed, solve
   for that number by a one-dimensional bracketed root search.
6. **Change variables to a problem you know.** Measuring positions in units of risk, or eliminating a variable
   through the budget, often turns an unfamiliar objective into a familiar quadratic or LP.
7. **Linearise with auxiliary variables.** \(\max\), \(|\cdot|\) and "average of the worst" become linear constraints.
8. **Compute expectations of quadratic forms** with \(E[x^\top Ax] = m^\top Am + \operatorname{tr}(A\,\mathrm{Var}\,x)\)
   to price estimation error exactly.

## Worked example
Two assets with volatilities 20% and 30% and covariance 0.05 (correlation 0.83). Find the minimum-variance fully
invested portfolio, then the same with no shorting.

*Budget only.* Minimise \(w^\top\Sigma w\) subject to \(w_1 + w_2 = 1\). Stationarity: \(2\Sigma w = \lambda'\mathbf 1\),
so \((\Sigma w)_1 = (\Sigma w)_2\): both assets have the same covariance with the portfolio. With \(w_2 = 1 - w_1\):
\(0.04w_1 + 0.05(1 - w_1) = 0.05w_1 + 0.09(1 - w_1)\), so \(0.03w_1 = 0.04\) and \(w = (4/3, -1/3)\). The riskier asset
is shorted because it is so correlated with the safer one that it works as a hedge. The common value
\((\Sigma w)_i = 0.0367\) is also the portfolio variance, since \(w^\top\Sigma w = \sum_i w_i(\Sigma w)_i\).

*No shorting.* The answer above violates \(w_2 \ge 0\), so guess that this constraint binds: \(w = (1, 0)\). KKT for
"minimise \(w^\top\Sigma w\) subject to the budget and \(w \ge 0\)" requires \((\Sigma w)_i = \lambda\) for held assets and
\((\Sigma w)_i \ge \lambda\) for assets at zero. Here \(\Sigma w = (0.04, 0.05)\): \(\lambda = 0.04\), and asset 2 has
\(0.05 \ge 0.04\), so adding a little of it would raise the variance. The guess is optimal: variance 0.04. The gap
0.01 is the multiplier of the bound, the marginal cost of being forced to hold asset 2.

## Common traps
- Mixing conventions: budget versus cash, excess versus total returns, per-period versus annualised numbers.
- Inverting matrices, or trusting a covariance that is singular or nearly so: test positive definiteness and use
  factorisations.
- Clipping an unconstrained solution to meet a constraint, instead of re-solving.
- Rescaling by a sum that can be negative or near zero, and silently flipping a portfolio to the wrong side.
- Ignoring that the in-sample optimum looks better than it will be: the optimiser selects estimation noise.
- Computing a small difference of large numbers (\(ac - b^2\), \(1 - \rho\) near one) where an algebraically equal
  form avoids the cancellation.
- Stopping an iterative solver because the objective stopped changing, when the weights are still moving.

## Reading plan
1. Max Dama on Automated Trading, §6.2 (Multiple Strategies), including the two-strategy mean–variance example,
   and §6.3 (Portfolio Allocation Summary).
2. Max Dama, §6.5 (Kelly ≈ Markowitz), for why growth-optimal sizing is a mean–variance problem.
3. Zhou, *A Practical Guide to Quantitative Finance Interviews*, ch. 6.4 (portfolio optimization).
4. Kolter and Do, *Linear Algebra Review and Reference*, §4.3 (gradients of quadratic forms) and §4.6 (a
   constrained problem solved with a Lagrangian: eigenvalues as optimisation).
5. The papers in this topic's references, one per idea: Merton (the frontier), Black and Litterman, Maillard,
   Roncalli and Teïletche (risk parity), Rockafellar and Uryasev (CVaR), DeMiguel, Garlappi and Uppal (1/N).

Then work the problems in order, and come back to the level-3 drills after the Hard ones.
