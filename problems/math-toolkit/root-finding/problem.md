---
title: Newton and Bisection
difficulty: Medium
order: 7
minutes: 25
tags: root finding, newton's method, numerical methods
refs: Zhou, ch. 3.4 (Newton's method)
---
Most equations you meet in practice (an implied volatility, a yield, a quantile, a maximum-likelihood estimate)
have no closed-form solution. You solve \(f(x) = 0\) numerically, and the two methods to know are Newton's method
(fast, can fail) and bisection (slow, cannot fail).

Here \(f\) is a polynomial given by its coefficients, **highest degree first**: `[1, 0, -2]` means \(x^2 - 2\).

**Newton.** Start at `x0` and take exactly `steps` Newton steps. Return where you end up. If you are about to
take a step from a point where the derivative \(f'\) is exactly 0, return `None`.

```
newton_steps(coeffs: list, x0: float, steps: int) -> float
```

**Bisection.** You are given `lo < hi` where \(f(\text{lo})\) and \(f(\text{hi})\) are both non-zero. If they have
the same sign, return `None`. Otherwise repeat while \(\text{hi} - \text{lo} > \text{tol}\): evaluate \(f\) at the
midpoint; if it is exactly 0 return the midpoint; otherwise replace whichever end has the same sign as the
midpoint. When the bracket is no wider than `tol`, return its midpoint.

```
bisect(coeffs: list, lo: float, hi: float, tol: float) -> float
```

### Example
```
newton_steps([1, 0, -2], 1.0, 0)     -> 1.0
newton_steps([1, 0, -2], 1.0, 1)     -> 1.5
newton_steps([1, 0, -2], 1.0, 2)     -> 1.4166666666...     # 17/12; sqrt(2) = 1.41421356...
newton_steps([1, 0, -2], 0.0, 1)     -> None                # flat tangent at 0
newton_steps([2, -6], 100.0, 1)      -> 3.0                 # a line is solved in one step
bisect([1, 0, -2], 0.0, 2.0, 0.5)    -> 1.25                # [0,2] -> [1,2] -> [1,1.5], width 0.5: stop
bisect([1, 0, -2], 0.0, 2.0, 1e-6)   -> 1.41421...
bisect([1, 0, 1], -1.0, 1.0, 1e-6)   -> None                # x^2 + 1 is positive at both ends
```

### Follow-up: square roots
Apply Newton's method to \(f(x) = x^2 - a\), starting from \(x_0 = a\), and return the iterate after exactly
`steps` steps. Simplify the update first: it should not need a general polynomial routine.

```
newton_sqrt(a: float, steps: int) -> float
```

```
newton_sqrt(2, 1) -> 1.5
newton_sqrt(2, 3) -> 1.41421568627...     # 577/408, already correct to 5 decimals
```

### Constraints
- Degree between 1 and 6, coefficients at most 1000 and `x0` at most 100 in absolute value,
  \(0 \le \text{steps} \le 60\).
- `bisect`: \(10^{-10} \le \text{tol} \le 1\), and there is exactly one root between `lo` and `hi` whenever the
  signs differ.
- `newton_sqrt`: \(10^{-6} \le a \le 10^{12}\).
- `newton_steps` and `newton_sqrt` are checked to a relative tolerance of \(10^{-9}\). No test steers Newton
  close to a flat spot except the ones that hit a derivative of exactly 0, so rounding cannot change the outcome.
- `bisect` is accepted if it is within `tol` of the reference answer, so either end of the final bracket, or a
  more accurate root, passes as well.

### What the interviewer is probing
- Can you derive the Newton update from the tangent line, and evaluate a polynomial and its derivative cleanly?
- Do you know why bisection always works, how many steps it needs, and why Newton needs far fewer?
- Can you say when Newton fails: a flat tangent, a poor starting point, a repeated root?
