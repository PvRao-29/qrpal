---
title: Two Funds Span the Frontier
difficulty: Easy
order: 3
minutes: 15
tags: efficient frontier, two-fund theorem, mean-variance
---
\(n\) risky assets have expected returns \(\mu\) (`mu`) and covariance \(\Sigma\) (`cov`). The **frontier
portfolio** of mean \(m\) is the fully invested portfolio (\(\mathbf 1^\top w = 1\), shorting allowed) with
expected return \(\mu^\top w = m\) and the smallest variance. Everything about the frontier is a function of four
numbers:

$$a = \mathbf 1^\top\Sigma^{-1}\mathbf 1,\quad b = \mathbf 1^\top\Sigma^{-1}\mu,\quad c = \mu^\top\Sigma^{-1}\mu,\quad d = ac - b^2.$$

Derive the frontier from them.

```
frontier_constants(mu: list, cov: list) -> list            # [a, b, c, d]
frontier_line(mu: list, cov: list) -> dict                 # {"g": [...], "h": [...]}: frontier portfolio of mean m = g + h m
frontier_variance(mu: list, cov: list, target: float) -> float   # variance of the frontier portfolio of mean target
```

The weights of the frontier portfolio are an affine function of \(m\): find the two vectors. That is the
**two-fund theorem**: any two different frontier portfolios span all the others.

Conventions:
- All functions return `None` when `cov` is not positive definite: factor it by Cholesky; if a number you are
  about to take the square root of is at or below \(10^{-10}\) times the largest diagonal entry, it is not. In
  the tests it is either comfortably positive definite or exactly singular.
- All functions except `frontier_constants` also return `None` when `mu` is constant
  (\(\max\mu - \min\mu < 10^{-12}\)): the return constraint is then redundant or impossible.
- Some tests have means that differ only in the fifth or sixth significant digit. Then \(ac\) and \(b^2\)
  agree to many digits and \(ac - b^2\) computed literally keeps few of them: find a way to compute \(d\)
  (and everything that divides by it) without that cancellation.

### Example
```
frontier_constants([0.08, 0.10], [[0.04, 0], [0, 0.09]])   -> [36.111111, 3.111111, 0.271111, 0.111111]
frontier_line([0.08, 0.10], [[0.04, 0], [0, 0.09]])        -> {"g": [5.0, -4.0], "h": [-50.0, 50.0]}
frontier_variance([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.09)   -> 0.0325
```
With two assets the constraints alone pin the weights: mean 0.09 needs \(w = (0.5, 0.5)\), and
\(0.25 \cdot 0.04 + 0.25 \cdot 0.09 = 0.0325\). Indeed \(g + 0.09h = (0.5, 0.5)\).

### Follow-up: covariances along the frontier
Return the covariance between the returns of the frontier portfolios with means \(m_1\) and \(m_2\), and the
mean \(m_z\) of the **zero-beta** frontier portfolio: the one whose return is uncorrelated with that of the
frontier portfolio of mean \(m\). Return `None` for `zero_beta_mean` when no such portfolio exists, which is when
\(|m - b/a| \le 10^{-9}(|m| + |b/a|)\) (the tests either have \(m = b/a\) up to rounding or stay well away).

```
frontier_covariance(mu: list, cov: list, m1: float, m2: float) -> float
zero_beta_mean(mu: list, cov: list, m: float) -> float
```
```
frontier_covariance([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.08, 0.10)   -> 0.0
zero_beta_mean([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.10)              -> 0.08
```
(The frontier portfolios of means 0.08 and 0.10 are the two uncorrelated assets themselves.)

### Constraints
- \(1 \le n \le 10\); `cov` is exactly symmetric.
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)), element by element; in the
  test of `frontier_constants` with nearly equal means, \(d\) is tiny and is checked to the relative tolerance only.

### What the interviewer is probing
- Can you solve a quadratic programme with two equality constraints by reducing it to a \(2 \times 2\) system
  in \(a, b, c\), and read off that the solution is linear in the target?
- Do you know the shape of the frontier (a hyperbola in mean–standard deviation space, a parabola in
  mean–variance space), its vertex and its asymptotes?
- Can you derive the covariance of two frontier portfolios and explain what a zero-beta portfolio is for
  (Black's version of the CAPM without a risk-free asset)?
