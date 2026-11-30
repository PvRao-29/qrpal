---
title: Quadratic Roots That Keep Their Digits
difficulty: Easy
order: 5
minutes: 15
tags: floating point, cancellation, overflow
refs: Goldberg, What Every Computer Scientist Should Know About Floating-Point Arithmetic (1991), section "Cancellation" (the quadratic formula)
---
Every derivation that ends in a quadratic (a break-even rate, a Kelly fraction with two outcomes, the step of a
line search, the yield of a two-period bond) ends with the formula everyone learns at school:

$$x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}.$$

In floating point it has two problems. When \(b^2 \gg |4ac|\), one of the two signs subtracts two nearly equal
numbers and the small root loses most of its digits: for \(x^2 + 10^8 x + 1\) the formula returns \(-7.45 \times
10^{-9}\) for a root that is \(-1.0 \times 10^{-8}\). And \(b^2\) overflows for \(|b| > 1.3 \times 10^{154}\) even
when both roots are perfectly ordinary numbers.

Return the real roots of \(a x^2 + b x + c = 0\), each with a **relative** error below \(10^{-12}\).

```
quadratic_roots(a: float, b: float, c: float) -> list    # or None
```

- Two real roots: both, in increasing order. A double root (zero discriminant): listed twice.
- No real roots (negative discriminant): `[]`.
- \(a = 0\), \(b \ne 0\): the one root of the linear equation, `[-c / b]`. \(a = b = 0\): `None`.

### Example
```
quadratic_roots(1.0, -3.0, 2.0)     -> [1.0, 2.0]
quadratic_roots(1.0, -6.0, 9.0)     -> [3.0, 3.0]
quadratic_roots(1.0, 0.0, 1.0)      -> []
quadratic_roots(0.0, 2.0, -4.0)     -> [2.0]
quadratic_roots(1.0, 1e8, 1.0)      -> [-1e+08, -1e-08]          # to 12 digits; the textbook formula gives -7.45e-09
quadratic_roots(1.0, 1e200, 1.0)    -> [-1e+200, -1e-200]
```

### Constraints
- Each of \(a\) and \(c\) is 0 or between \(10^{-150}\) and \(10^{150}\) in absolute value; \(b\) is 0 or between
  \(10^{-300}\) and \(10^{300}\). The tests have no near-double roots except exact ones (a discriminant within a
  few ulps of zero is ill-conditioned for any method).
- Roots are checked with a relative tolerance of \(10^{-12}\) and **no** absolute tolerance, so a root of
  \(10^{-200}\) must be right in its own leading digits.
- The hidden tests include \(b^2/|ac|\) from 1 to \(10^{900}\), coefficients whose squares or products overflow,
  and both signs of every coefficient.

### What the interviewer is probing
- Can you see which of the two roots is computed by cancellation, and get it from the other one instead?
- Do you know Vieta's formulas well enough to use them as an algorithm, not just a check?
- Can you rescale the discriminant so that nothing overflows, without losing the accuracy you just won?
