---
title: How Small Should h Be?
difficulty: Medium
order: 6
minutes: 20
tags: finite differences, rounding error, truncation error
---
A Greek, a gradient for an optimiser, the sensitivity of a model price to a parameter: when there is no formula you
bump the input and difference. Make the bump \(h\) too large and the difference quotient is a poor approximation of
the slope (**truncation error**); make it too small and \(f(x + h)\) and \(f(x)\) agree in most of their digits,
so their difference is mostly rounding noise (**rounding error**). The best \(h\) balances the two, and it is
nowhere near "as small as possible".

### Part 1: the optimal step
Use this error model. Each evaluation of \(f\) near \(x\) is wrong by up to \(\varepsilon F\), where \(F = |f(x)|\)
and \(\varepsilon\) is the relative accuracy of \(f\).

- **Forward** difference \(\dfrac{f(x+h) - f(x)}{h}\): truncation error \(\tfrac{h}{2} M\) with \(M = |f''(x)|\),
  rounding error \(\dfrac{2\varepsilon F}{h}\).
- **Central** difference \(\dfrac{f(x+h) - f(x-h)}{2h}\): truncation error \(\tfrac{h^2}{6} M\) with
  \(M = |f'''(x)|\), rounding error \(\dfrac{\varepsilon F}{h}\).

The total error \(E(h)\) is the sum of the two. Return the \(h > 0\) that minimises \(E(h)\) and the minimal error
\(E(h^\*)\).

```
fd_step(method: str, f_abs: float, deriv_abs: float, eps: float) -> list    # [h*, E(h*)]
```

`method` is `"forward"` or `"central"`; `deriv_abs` is \(M\) for that method.

```
fd_step("forward", 1.0, 1.0, 1e-16)    -> [2e-08, 2e-08]
fd_step("central", 1.0, 3.0, 1e-15)    -> [1e-05, 1.5e-10]
```

### Part 2: the derivative itself
Return \(f'(x)\) for one of the functions `"exp"`, `"log"`, `"sqrt"`, `"sin"`, `"atan"`, with a **relative**
error below \(10^{-9}\), using a central difference of `math`'s own function. You are told \(|f'''(x)|\) (`d3`),
as you would be by a rough estimate in practice. Take \(\varepsilon = 2^{-53}\), the unit roundoff of a double.

```
central_derivative(name: str, x: float, d3: float) -> float
```

```
central_derivative("exp", 0.0, 1.0)      -> 1.0 (to 9 digits)
central_derivative("log", 0.001, 2e9)    -> 1000.0 (to 9 digits)
```

The tests only check the result, so you could type in the derivative formulas. Don't: the point is to learn what
step size makes a difference quotient this accurate. (Neither the forward difference nor a central one with
\(h = 10^{-8}\) is.)

### Constraints
- Part 1: \(F\), \(M\) and \(\varepsilon\) are positive, \(10^{-300} \le F, M \le 10^{300}\), \(10^{-20} \le
  \varepsilon \le 10^{-3}\). Both numbers are checked to a relative \(10^{-12}\).
- Part 2: \(-30 \le x \le 20\) for `exp`, \(10^{-6} \le x \le 10^{6}\) for `log` and `sqrt`, \(|x| \le 1000\) for
  `sin` and `atan`. Test points avoid places where \(f\), \(f'\) or \(f'''\) vanish. Checked to a relative
  \(10^{-9}\).

### What the interviewer is probing
- Can you write down the two error terms, minimise their sum, and explain why the optimal \(h\) scales like
  \(\sqrt{\varepsilon}\) for forward differences and \(\varepsilon^{1/3}\) for central ones?
- Do you know how many digits each scheme can deliver at best (about 8 and about 11 for doubles)?
- Do you notice that the step depends on the scale of the function's derivatives, not just on \(x\), and that the
  step you meant to take (\(h\)) is not quite the step the computer took (\((x + h) - x\))?
