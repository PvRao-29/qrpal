---
title: Richardson Extrapolation
difficulty: Medium
order: 7
minutes: 20
tags: extrapolation, finite differences, truncation error
---
Many numerical estimates depend on a step \(h\) and get better as \(h \to 0\): a difference quotient, a
trapezoid rule, a binomial-tree option price with \(1/h\) steps, a Monte Carlo discretisation. You cannot take
\(h \to 0\) (it costs too much, or rounding takes over), but if you know **how** the error depends on \(h\), a
few estimates at different steps can be combined to cancel the leading error terms.

Suppose that for some unknown constants \(c_1, c_2, \dots\)

$$A(h) = A + c_1 h^{p} + c_2 h^{p+q} + c_3 h^{p+2q} + \cdots$$

and you are given \(A(h), A(h/r), A(h/r^2), \dots, A(h/r^{n-1})\). Return the extrapolated estimate of \(A\) that
uses all \(n\) of them and removes the first \(n - 1\) error terms.

```
richardson(estimates: list, ratio: float, p: int, q: int) -> float     # None for an empty list
```

### Example
\(A(h) = 1 + h^2\) at \(h = 1\) and \(h = \tfrac12\) gives the estimates 2 and 1.25. The \(h^2\) term is removed by
\((4 \times 1.25 - 2)/3 = 1\).

```
richardson([2.0, 1.25], 2.0, 2, 2)      -> 1.0
richardson([3.0], 2.0, 2, 2)            -> 3.0
richardson([n * math.sin(math.pi / n) for n in (6, 12, 24, 48)], 2.0, 2, 2)
                                        -> 3.14159265357...   # pi; the 48-gon alone gives 3.1393
```

### Part 2: an accurate derivative from coarse steps
The central difference \(D(h) = \dfrac{f(x+h) - f(x-h)}{2h}\) has an error with only even powers of \(h\). Compute
\(D(h), D(h/2), \dots, D(h/2^{\text{levels} - 1})\) for \(f\) = `math.<name>` exactly by that formula, and return
their Richardson extrapolation.

```
extrapolated_derivative(name: str, x: float, h: float, levels: int) -> float
```

```
extrapolated_derivative("exp", 0.0, 0.5, 1)    -> 1.0421906109874948     # D(0.5) = sinh(0.5) / 0.5
extrapolated_derivative("exp", 0.0, 0.5, 5)    -> 1.0 (to 12 digits)
```

### Constraints
- `richardson`: \(1 \le n \le 8\), \(1.5 \le r \le 4\), \(1 \le p, q \le 4\) integers. Checked to a relative
  \(10^{-12}\) (absolute \(10^{-15}\)).
- `extrapolated_derivative`: `name` is a function of `math` of one argument (`exp`, `log`, `sqrt`, `sin`, `atan`,
  `cosh`, ...), \(1 \le \text{levels} \le 8\), and \(x \pm h\) stays inside its domain. Checked to a relative
  \(10^{-10}\) against the extrapolation of these exact central differences, so a different derivative scheme
  fails even if it is accurate.

### What the interviewer is probing
- Can you derive the one-step combination that kills \(c_1 h^p\), and see that repeating it builds a tableau?
- Do you know why the central difference gains two orders per level (\(p = q = 2\)) and a forward difference only
  one?
- Do you see why extrapolating from **large** steps beats taking one tiny step: the rounding error stays at the
  level of the largest steps used?
