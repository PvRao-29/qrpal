---
title: Gauss–Legendre and Gauss–Hermite
difficulty: Medium
order: 11
minutes: 30
tags: quadrature, orthogonal polynomials, normal distribution
---
Simpson's rule with \(n\) points integrates cubics exactly. A **Gauss rule** with \(n\) points, nodes \(x_i\) and
weights \(w_i\) chosen freely, integrates every polynomial of degree up to \(2n - 1\) exactly. For smooth
integrands that is a dramatic gain: ten well-placed points can beat a thousand evenly spaced ones. Gauss–Hermite
rules are how expectations of smooth functions of a normal variable are computed in practice: option prices under
a lognormal model, a normal-mixture likelihood, the expected utility of a normal P&L.

### Part 1: Gauss–Legendre
Return the nodes (increasing) and weights of the \(n\)-point rule for \(\int_{-1}^{1} f(x)\,dx \approx \sum_i w_i
f(x_i)\).

```
gauss_legendre(n: int) -> list      # [nodes, weights]
```

### Part 2: Gauss–Hermite for a normal expectation
Return the nodes (increasing) and weights of the \(n\)-point rule for \(E\,f(Z) \approx \sum_i w_i f(x_i)\), where
\(Z\) is a **standard normal**. (This is the "probabilists'" rule, for the weight \(e^{-x^2/2}/\sqrt{2\pi}\); its
weights sum to 1. The tables you may remember are usually for \(e^{-x^2}\).)

```
gauss_hermite(n: int) -> list       # [nodes, weights]
```

For odd \(n\) the middle node of both rules is exactly 0: return `0.0` there (symmetrise your rule).

### Example
```
gauss_legendre(2)  -> [[-0.5773502691896258, 0.5773502691896258], [1.0, 1.0]]        # +-1/sqrt 3
gauss_legendre(3)  -> [[-0.7745966692414834, 0.0, 0.7745966692414834], [0.5555555555555556, 0.8888888888888888, 0.5555555555555556]]
gauss_hermite(2)   -> [[-1.0, 1.0], [0.5, 0.5]]
gauss_hermite(3)   -> [[-1.7320508075688772, 0.0, 1.7320508075688772], [0.16666666666666666, 0.6666666666666666, 0.16666666666666666]]
```

### Follow-up: a normal expectation
Return the \(n\)-point Gauss–Hermite estimate of \(E\,f(X)\) for \(X \sim N(\mu, \sigma^2)\), where \(f\) is one of

- `"exp"`: \(f(x) = e^{a x}\);
- `"call"`: \(f(x) = \max(e^{x} - a, 0)\) (a call on a lognormal price with strike \(a\));
- `"logistic"`: \(f(x) = 1/(1 + e^{-a x})\).

```
normal_expectation(kind: str, a: float, mu: float, sigma: float, n: int) -> float
```

```
normal_expectation("exp", 1.0, 0.0, 1.0, 2)     -> 1.5430806348152437     # cosh(1); the true value is e^0.5
normal_expectation("exp", 1.0, 0.0, 1.0, 20)    -> 1.6487212707001282     # e^0.5 to 15 digits
```

The tests check **the rule's output for the given \(n\)**, so a closed-form price fails where \(n\) is small.

### Constraints
- \(1 \le n \le 30\) for both rules.
- Nodes and weights are checked to a relative \(10^{-11}\) with no meaningful absolute tolerance: the outer
  Gauss–Hermite weights for \(n = 30\) are about \(10^{-21}\) and must be right in their own leading digits.
- `normal_expectation`: \(|a| \le 3\), \(|\mu| \le 1\), \(0 < \sigma \le 2\); checked to a relative \(10^{-10}\).
- Standard library only. Expanding the polynomials into monomial coefficients and solving for their roots, or
  solving the moment equations for the weights, loses too many digits in double precision by \(n = 20\).

### What the interviewer is probing
- Why do \(n\) points buy degree \(2n - 1\), and why must the nodes be the roots of the orthogonal polynomial?
- Can you evaluate an orthogonal polynomial stably (by its three-term recurrence, not its coefficients), and find
  its roots with good starting guesses or as the eigenvalues of a tridiagonal matrix?
- Do you know when Gauss rules shine (smooth integrands) and when they do not (a kinked payoff like a call)?
