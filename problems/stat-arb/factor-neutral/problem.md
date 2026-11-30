---
title: Neutralising Against Factors
difficulty: Medium
order: 11
minutes: 20
tags: factor neutrality, least squares, lagrange multipliers
---
A raw alpha (one expected return per stock) usually carries factor bets you did not mean to take: high-beta stocks
score high on the same days, one sector dominates. You remove them by making the portfolio **neutral** to a set of
exposures: with \(B\) the \(N \times K\) matrix of exposures (`exposures[i]` is stock \(i\)'s row: its beta, a 0/1
dummy per sector, a size score...), a portfolio \(h\) is neutral when \(B^\top h = 0\).

**Part 1.** Return the neutral vector **closest to the alpha** in ordinary Euclidean distance:

$$h = \arg\min_{B^\top h = 0} \lVert h - \alpha\rVert^2 .$$

```
neutralise(alpha: list, exposures: list) -> list
```

The columns are used exactly as given (there is no intercept unless a column of ones is included). Return `None` if
the exposure columns are linearly dependent (for example a dummy for every sector plus a column of ones). If the
rows are empty (\(K = 0\)), return the alpha unchanged.

### Example
```
alpha = [0.03, 0.01, -0.02, 0.04, -0.01]
B = [[1.2, 1], [0.8, 0], [1.0, 1], [1.5, 0], [0.5, 0]]      # beta, tech dummy
neutralise(alpha, B)
    -> [0.022848101265822783, -0.007215189873417722, -0.022848101265822787, 0.0077215189873417744, -0.020759493670886076]
neutralise([1, 2, 6], [[1], [1], [1]])  -> [-2.0, -1.0, 3.0]
```

### Follow-up: the neutral portfolio you would actually hold
With a diagonal idiosyncratic risk model \(D = \mathrm{diag}(d_1, \dots, d_N)\) (`idio_var[i]` \(= d_i > 0\)), the
mean-variance portfolio subject to neutrality is

$$h^* = \arg\max_{B^\top h = 0}\; h^\top\alpha - \tfrac12 h^\top D h .$$

```
neutral_mv_portfolio(alpha: list, exposures: list, idio_var: list) -> list

neutral_mv_portfolio(alpha, B, [0.04, 0.01, 0.09, 0.04, 0.02])
    -> [0.36002312472900716, -0.27879751409163167, -0.36002312472900705, 0.40056366526954773, -0.8996242231536349]
```

`None` in the same collinear cases. Is \(h^*\) your Part 1 answer divided by \(d_i\)?

### Constraints
- \(N \le 200\), \(K \le 10\). Alphas, exposures and variances have at most 5 decimals.
- Collinear tests are exactly collinear (integer dummies and ones); the others are well conditioned. A relative
  pivot tolerance of \(10^{-12}\) is safe.
- Checked to a relative tolerance of \(10^{-8}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Do you recognise "closest neutral vector" as the residual of a regression of the alpha on the exposures (a
  projection), with no intercept unless you put one in?
- Can you solve the constrained mean-variance problem with a Lagrange multiplier, and see that it neutralises with
  a **weighted** regression?
- Do you spot collinear exposures and know the usual fix (drop one dummy or the intercept)?
