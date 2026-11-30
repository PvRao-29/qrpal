---
title: Golden-Section Search
difficulty: Medium
order: 10
minutes: 20
tags: optimisation, golden section, rounding error
---
To minimise a function of one variable without derivatives (a backtest's Sharpe ratio against a lookback, a
likelihood against one parameter, the step length in a line search), bracket the minimum and shrink the bracket.
Golden-section search is the bisection of minimisation: if \(f\) is **unimodal** on \([a, b]\) (decreasing, then
increasing), comparing it at two interior points tells you which end to drop.

The polynomial \(f\) is given by its coefficients, highest degree first. Let \(g = (\sqrt5 - 1)/2 \approx 0.618\).
One step on \([a, b]\) is:

- \(c = b - g\,(b - a)\) and \(d = a + g\,(b - a)\);
- if \(f(c) < f(d)\), the new bracket is \([a, d]\); otherwise (including a tie) it is \([c, b]\).

Return the bracket after exactly `n` steps. You may reuse the surviving interior point instead of recomputing it
(that is the point of the golden ratio); the tests are chosen so that either way agrees to nine digits.

```
golden_bracket(coeffs: list, a: float, b: float, n: int) -> list      # [a, b]
golden_iterations(width: float, tol: float) -> int
```

`golden_iterations` is the smallest number of steps \(n \ge 0\) after which a bracket of width `width` is no wider
than `tol`.

### Example
```
golden_bracket([1, 0, 0], -1.0, 1.0, 1)          -> [-0.2360679774997898, 1.0]   # f(c) = f(d): keep [c, b]
golden_bracket([1, -1.4, 3.49], 0.0, 2.0, 1)     -> [0.0, 1.2360679774997898]
golden_iterations(1.0, 1e-6)                     -> 29
golden_iterations(2.0, 2.0)                      -> 0
```

### Follow-up: twelve digits
Return the minimiser of \(f\) on \([a, b]\) within \(10^{-12}\). Run golden-section search on
\((x - 0.7)^2 + 3\) as long as you like: it stalls about \(2 \times 10^{-8}\) away from 0.7. Work out why, and
find another way.

```
precise_minimiser(coeffs: list, a: float, b: float) -> float
```

```
precise_minimiser([1, -1.4, 3.49], 0.0, 2.0)     -> 0.7
precise_minimiser([1, 0, -3, 1], 0.0, 3.0)       -> 1.0       # the local minimum of x^3 - 3x + 1
```

### Constraints
- Degree at most 8, coefficients at most \(10^6\) in absolute value, \(0 \le n \le 30\), \(f\) unimodal on
  \([a, b]\) in the tests of `golden_bracket` (but your code must follow the rule above whatever \(f\) is).
- `golden_bracket` is checked to a relative \(10^{-9}\) (absolute \(10^{-12}\)); `golden_iterations` exactly; the
  tests avoid tolerances within a rounding error of a power of \(g\).
- `precise_minimiser`: \(f\) has a single interior minimum on \([a, b]\), at a simple root of \(f'\) (so
  \(f'' > 0\) there), and \(f'\) changes sign only there. Checked to \(10^{-12}\) absolute.

### What the interviewer is probing
- Why the golden ratio: which choice of interior points lets every step reuse one evaluation, and what is the
  shrink factor per evaluation?
- How many steps does a given accuracy cost, and how does that compare with bisection on a root?
- Do you know the \(\sqrt{u}\) limit for locating a minimum by comparing function values, and the cure?
