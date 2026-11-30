### The idea
Two interior points split the bracket into three parts; comparing \(f\) at them rules out one outer part for a
unimodal \(f\). Placing them at the golden ratio makes the surviving interior point land exactly where the next
step needs one of its two points, so each step costs **one** evaluation and shrinks the bracket by
\(g = 0.618\).

### Derivation
**The golden ratio.** With interior points at fractions \(1 - g\) and \(g\) of the bracket, keeping \([a, d]\)
gives a bracket of length \(g\) whose old point \(c\) sits at fraction \((1 - g)/g\) of it. For that to be the new
\(d\) we need \((1 - g)/g = g\), i.e. \(g^2 + g - 1 = 0\), \(g = (\sqrt5 - 1)/2\).

**Iterations.** After \(n\) steps the width is \(g^n (b - a)\), so \(n = \lceil \ln(\text{tol}/\text{width}) /
\ln g \rceil\): \(\ln(1/g) = 0.481\), about 4.8 steps per decimal digit (bisection on a root needs 3.3 per digit
but uses a sign, which a minimum does not have). Guard the ceiling against rounding with a check at \(n - 1\) and
\(n\).

**The \(\sqrt u\) limit.** Near the minimum \(f(x) \approx f(x^\*) + \tfrac12 f''(x^\*)(x - x^\*)^2\). The two
values are equal in floating point once \(\tfrac12 f''\,(x - x^\*)^2 < u\,|f(x^\*)|\), i.e. for

$$|x - x^\*| < \sqrt{\frac{2u\,|f(x^\*)|}{f''(x^\*)}}.$$

For \((x - 0.7)^2 + 3\) that is \(\sqrt{2 \times 1.1 \times 10^{-16} \times 3 / 2} \approx 1.8 \times 10^{-8}\).
Inside that window comparisons are coin flips, and **any** method that compares values of \(f\) (golden section,
Brent's minimiser, Nelder–Mead) stops there. \(f'\) instead is linear near \(x^\*\): solve \(f'(x) = 0\) with a
bracket and you get \(x^\*\) to the last bit. For a polynomial the derivative's coefficients are \(c_i \times
(\text{degree} - i)\).

### Sanity checks
- 29 steps to shrink a unit bracket to \(10^{-6}\); 39 for \(10^{-8}\), after which the \(\sqrt u\) limit
  makes more steps pointless.
- After one step on \([0, 2]\) the bracket has width \(2g = 1.236\).
- The minimum **value** is accurate to \(u|f|\) long before the minimiser is: you get \(f(x^\*)\) to 16 digits
  and \(x^\*\) to 8.

### Usual mistakes
- Interior points at thirds (ternary search): correct but two evaluations per step for a factor of \(2/3\),
  i.e. \(0.816\) per evaluation against \(0.618\).
- Keeping the wrong side on a tie, or `<=` vs `<` mixed up between the comparison and the update.
- A stopping rule of \(|f(c) - f(d)| < 10^{-12}\): it fires long before the bracket is small, or never.
- Asking golden section for more than about 8 digits of the minimiser.

### Follow-ups an interviewer asks next
- Faster without derivatives? (Brent's minimiser: parabolic interpolation through three points, with golden
  steps as the fall-back, the same safeguard idea as Brent's root-finder.)
- Not unimodal? (Golden section finds *a* local minimum inside the bracket; to be sure of the global one, grid
  search first, then refine.)
- Where does this appear in optimisation? (As an exact line search: minimise \(\varphi(t) = f(x + t\,p)\) along a
  search direction \(p\); in practice an inexact Armijo or Wolfe search is cheaper.)
