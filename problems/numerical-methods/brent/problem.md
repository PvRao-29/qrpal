---
title: Brent's Method
difficulty: Medium
order: 9
minutes: 25
tags: root finding, interpolation, brent's method
---
Bisection cannot fail but gains only one bit per evaluation. Newton and the secant method converge much faster but
can leave the bracket and land on the wrong root, or nowhere. **Brent's method** gets both: it keeps a bracket
\([b, c]\) with a sign change, tries a fast interpolation step each time, and falls back to bisection whenever the
fast step would leave the bracket or is not shrinking it quickly enough. It is what library root-finders (and most
implied-volatility and yield solvers) use.

### Part 1: the interpolation step
Brent's fast step is **inverse quadratic interpolation**: fit \(x\) as a quadratic function of \(y\) through the
three points \((f_a, a), (f_b, b), (f_c, c)\) and evaluate it at \(y = 0\). Return that \(x\), or `None` if two
of the three function values are equal.

```
iqi_step(a: float, fa: float, b: float, fb: float, c: float, fc: float) -> float
```

### Part 2: the method
Return a root of the polynomial with coefficients `coeffs` (highest degree first) in \([\text{lo}, \text{hi}]\),
within `tol` of a true root. Return `lo` (or `hi`) if \(f\) is exactly 0 there, and `None` if \(f(\text{lo})\) and
\(f(\text{hi})\) have the same sign.

```
brent_root(coeffs: list, lo: float, hi: float, tol: float) -> float
```

Only the root is graded, not the path, so bisection alone would pass. Write Brent's method anyway (bracket,
interpolation step, safeguards, fall-back), and count your function evaluations: on these tests a correct Brent needs
about 7 to 22 where bisection needs 30 to 45.

### Example
```
iqi_step(1.0, -1.0, 2.0, 1.0, 3.0, 4.0)       -> 1.5333333333333334     # 23/15
iqi_step(1.0, 2.0, 2.0, 2.0, 3.0, -1.0)       -> None
brent_root([1, 0, -2], 0.0, 2.0, 1e-12)       -> 1.4142135623730951
brent_root([1, -3, 2], 1.0, 1.5, 1e-9)        -> 1.0                    # f(lo) = 0
brent_root([1, 0, 1], -1.0, 1.0, 1e-9)        -> None
brent_root([1.0, -2.5, -7.0, 4.0], 0.1, 3.9, 1e-10) -> 0.5              # the secant method from the ends finds 4
```

### Follow-up: internal rate of return
Cash flows \(c_0, c_1, \dots, c_T\) arrive at \(t = 0, 1, \dots, T\). The internal rate of return is the
\(r > -1\) with \(\sum_t c_t (1 + r)^{-t} = 0\). Every test has exactly one sign change in the sequence of
non-zero flows, which guarantees exactly one such \(r\). Return it within \(10^{-10}\), or `None` if all flows
have the same sign.

```
irr(cashflows: list) -> float
```

```
irr([-100, 10, 10, 110])        -> 0.1
irr([-1, 100])                  -> 99.0
irr([-100] + [0] * 9 + [1])     -> -0.36904265551980675     # Newton from r = 0.1 jumps below -1
```

### Constraints
- `iqi_step`: inputs at most 10 in absolute value; checked to a relative \(10^{-9}\) (absolute \(10^{-12}\)).
- `brent_root`: degree at most 10, \(10^{-12} \le \text{tol} \le 10^{-3}\); accepted within `tol` of the true root
  of the polynomial **as given** (its coefficients are doubles). There is exactly one root in the bracket whenever
  the end values differ in sign.
- `irr`: up to 400 flows, the answer between \(-0.999\) and 100, accepted within \(10^{-10}\).

### What the interviewer is probing
- Why interpolate \(x\) as a function of \(y\), and not the other way round?
- What exactly makes Brent safe: which conditions trigger the bisection fall-back, and why is the bracket never
  lost?
- For the IRR: can you find a bracket yourself, and do you see why a change of variable makes the problem a
  polynomial with a single positive root?
