---
title: Natural Cubic Splines
difficulty: Medium
order: 8
minutes: 25
tags: interpolation, splines, tridiagonal
---
You have yields at a handful of maturities, implied volatilities at a few strikes, or a function you can only
afford to evaluate at a few points, and you need values in between. Fitting one polynomial through all the points
oscillates wildly near the ends (Runge's phenomenon). A **cubic spline** uses a separate cubic on each interval,
glued so that the curve and its first two derivatives are continuous.

Given knots \(x_0 < x_1 < \dots < x_{n-1}\) with values \(y_i\), the **natural** cubic spline \(S\) is the function
that

- is a cubic polynomial on each \([x_i, x_{i+1}]\),
- passes through every \((x_i, y_i)\),
- has continuous \(S'\) and \(S''\) at the interior knots,
- has \(S''(x_0) = S''(x_{n-1}) = 0\).

Return \(S\) at each query point, or `None` for a query outside \([x_0, x_{n-1}]\).

```
natural_spline(xs: list, ys: list, queries: list) -> list
```

### Example
```
natural_spline([0.0, 1.0], [1.0, 3.0], [0.25, 1.0])               -> [1.5, 3.0]       # two knots: a line
natural_spline([0.0, 1.0, 2.0], [0.0, 1.0, 0.0], [0.5, 1.0, 1.5]) -> [0.6875, 1.0, 0.6875]
natural_spline([0.0, 1.0, 2.0], [0.0, 1.0, 0.0], [-0.5])          -> [None]
```

### Follow-up: the area under the spline
Return \(\int_{x_0}^{x_{n-1}} S(t)\,dt\).

```
spline_integral(xs: list, ys: list) -> float
```

```
spline_integral([0.0, 1.0, 2.0], [0.0, 1.0, 0.0])    -> 1.25     # the trapezoid rule would say 1
```

### Constraints
- \(2 \le n \le 200\), knots strictly increasing (not necessarily evenly spaced), up to 300 queries.
- Values are checked to a relative \(10^{-9}\) (absolute \(10^{-12}\)).
- There is no `numpy`. Your solve should be \(O(n)\); a dense \(n \times n\) elimination is not needed.

### What the interviewer is probing
- Can you choose good unknowns (the second derivatives at the knots) so that the conditions become one small
  equation per knot?
- Do you recognise the resulting system as tridiagonal and diagonally dominant, and solve it in \(O(n)\) without
  pivoting?
- Do you know what "natural" costs (a natural spline does not reproduce a parabola) and what the alternatives are
  (clamped ends, not-a-knot)?
