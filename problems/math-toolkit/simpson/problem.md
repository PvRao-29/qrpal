---
title: Trapezoid and Simpson
difficulty: Medium
order: 8
minutes: 20
tags: integration, numerical methods
refs: Zhou, ch. 3.2 (Integration)
---
When an integral has no closed form (the normal CDF is the standard example) you estimate the area from function
values on a grid. Implement the two classic rules and see how much a smarter weighting buys.

Split \([a, b]\) into \(n\) equal panels of width \(h = (b - a)/n\), with grid points \(x_i = a + i\,h\) for
\(i = 0, \dots, n\), and write \(f_i = f(x_i)\).

**Trapezoid rule.** Join neighbouring points with straight lines and add up the trapezoids:

$$T = h\left[\tfrac12 f_0 + f_1 + f_2 + \dots + f_{n-1} + \tfrac12 f_n\right].$$

**Simpson's rule.** Take the panels two at a time and fit a parabola through each group of three points. This
needs \(n\) even, and gives the weights \(1, 4, 2, 4, 2, \dots, 2, 4, 1\):

$$S = \frac{h}{3}\left[f_0 + 4\,(f_1 + f_3 + \dots + f_{n-1}) + 2\,(f_2 + f_4 + \dots + f_{n-2}) + f_n\right].$$

The integrand is a polynomial given by its coefficients, **highest degree first** (`[3, 0, 1]` is \(3x^2 + 1\)).

```
trapezoid(coeffs: list, a: float, b: float, n: int) -> float
simpson(coeffs: list, a: float, b: float, n: int) -> float      # None if n is odd or n < 2
```

### Example
\(\int_0^1 x^2\,dx = \tfrac13\) and \(\int_0^1 x^4\,dx = \tfrac15\).

```
trapezoid([1, 0, 0], 0.0, 1.0, 1)        -> 0.5
trapezoid([1, 0, 0], 0.0, 1.0, 2)        -> 0.375
simpson([1, 0, 0], 0.0, 1.0, 2)          -> 0.3333333333...
simpson([1, 0, 0, 0, 0], 0.0, 1.0, 2)    -> 0.2083333333...
simpson([1, 0, 0, 0, 0], 0.0, 1.0, 4)    -> 0.2005208333...
simpson([1, 0, 0], 0.0, 1.0, 3)          -> None
```

### Follow-up: a normal probability
Use Simpson's rule with \(n\) panels to estimate \(P(a \le Z \le b)\) for a standard normal \(Z\), whose density
is \(\varphi(x) = \dfrac{1}{\sqrt{2\pi}}\,e^{-x^2/2}\). Return `None` if \(n\) is odd or \(n < 2\).

```
normal_prob(a: float, b: float, n: int) -> float
```

```
normal_prob(0.0, 1.0, 2)      -> 0.3415290519...     # the true value is 0.3413447460...
normal_prob(-1.0, 1.0, 1000)  -> 0.6826894921...
```

The tests check **the rule's own output for the given \(n\)**, so returning the exact probability from `math.erf`
fails when \(n\) is small.

### Constraints
- Degree at most 8, coefficients at most 20 in absolute value, \(-10 \le a < b \le 10\), \(1 \le n \le 2000\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (and an absolute tolerance of \(10^{-12}\), for
  integrals that are exactly zero).

### What the interviewer is probing
- Can you turn the two pictures (straight lines, parabolas) into the right weights at the interior points?
- Do you know how the error of each rule shrinks when you double \(n\), and which polynomials each integrates
  exactly?
- Would you know how to get a normal probability without a library?
