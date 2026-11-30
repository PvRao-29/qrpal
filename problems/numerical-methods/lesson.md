## Why this matters
Every number a researcher produces comes out of floating-point arithmetic: a Sharpe ratio, a regression
coefficient, an implied volatility, a tail probability. Most of the time the arithmetic is invisible. When it is
not, the failure is silent: a p-value of exactly 0, a hedge ratio with three correct digits, a simulation that
needed a thousand times more paths than it should have. This topic is the toolkit for noticing and preventing
that, plus the standard algorithms (root-finders, quadrature, ODE solvers, quasi-Newton, FFT) that sit under
every model.

## From zero

**Floating point.** A double stores a sign, an 11-bit exponent and a 53-bit significand, so it holds about 16
significant decimal digits at every scale. Between 1 and 2 the doubles are \(2^{-52} \approx 2.2 \times 10^{-16}\)
apart (machine epsilon); between 1024 and 2048 they are 1024 times further apart. Each arithmetic operation
returns the exact result rounded to the nearest double, so its relative error is at most the **unit roundoff**
\(u = 2^{-53} \approx 1.1 \times 10^{-16}\). Example: `0.1 + 0.2` is one double above `0.3`, because none of the three
decimals is exactly representable.

**Cancellation.** Rounding errors are tiny relative to the numbers they sit in. Subtracting two nearly equal
numbers removes their common leading digits and leaves the errors behind, now large relative to the small
difference. Example: \((1 + 10^{-10}) - 1\) in doubles is \(1.000000082 \times 10^{-10}\): the addition had already rounded away digits of \(10^{-10}\), and the subtraction
exposed the damage. The cure is algebra: rewrite the formula so that the small quantity is computed directly.

**Overflow and underflow.** Doubles reach about \(1.8 \times 10^{308}\) and, gradually, down to \(5 \times 10^{-324}\).
\(e^{710}\) overflows and \(e^{-746}\) is 0. Products of many probabilities underflow; sums of exponentials
overflow. Work with logarithms, and factor out the largest term before you exponentiate.

**Conditioning versus stability.** A *problem* is ill-conditioned if small changes in the data cause large changes
in the answer; the **condition number** \(\kappa\) is the amplification factor, and you should expect to lose about
\(\log_{10}\kappa\) digits whatever you do. An *algorithm* is unstable if it loses more than the conditioning
forces. Example: the roots of \(x^2 - 2x + (1 - 10^{-12})\) are ill-conditioned (they move by \(\sqrt{\text{change}}\));
the small root of \(x^2 + 10^8 x + 1\) is perfectly conditioned, and only the textbook formula ruins it.

**Discretisation error.** Replacing a derivative by a difference quotient, an integral by a sum or an ODE by
steps makes a **truncation error** that shrinks like \(h^p\), where \(p\) is the method's order. Rounding error
grows as \(h\) shrinks (you divide by \(h\), or take more steps). The best \(h\) balances the two. Example: the
forward difference of \(e^x\) at 0 with \(h = 10^{-15}\) returns 1.11, with \(h = 10^{-8}\) returns 1.00000000 to
eight digits.

**Iterations that cannot fail.** A bracket \([a, b]\) with a sign change always contains a root; bisection keeps
it and gains one bit per step. Fast methods (Newton, secant, interpolation) are made safe by keeping such a
bracket and falling back to bisection. The same idea for minima uses three points and a unimodal function.

**Monte Carlo.** The standard error of a mean of \(n\) independent draws is \(\sigma/\sqrt n\). You cannot change
the \(\sqrt n\), but you can reduce \(\sigma\): correlate draws cleverly, subtract a quantity with known mean,
sample where the integrand matters, or replace random points with evenly spread ones.

## The moves
1. **Find the subtraction.** For any formula, ask where two nearly equal numbers meet, and rewrite that step
   (conjugates, `log1p`, `expm1`, identities like \(1 - \cos x = 2\sin^2(x/2)\)).
2. **Factor out the scale.** Divide by the largest term before squaring, exponentiating or multiplying many
   factors; put it back in logs at the end.
3. **Count digits.** Estimate the condition number before blaming the algorithm; never form \(A^\top A\) when
   you can work with \(A\).
4. **Balance two errors.** Write truncation plus rounding as a function of the step and minimise it.
5. **Use the error expansion.** If the error is \(c h^p + \dots\), combine two steps to cancel it, or check that
   halving \(h\) divides the error by \(2^p\).
6. **Keep a bracket.** Bisection for safety, interpolation for speed, and a rule that decides between them.
7. **Know the attainable accuracy.** Near a minimum, \(f\) changes only quadratically, so comparing values of
   \(f\) cannot locate the minimiser better than about \(\sqrt u\) relative. Ask what limits each answer.
8. **Exploit structure.** Tridiagonal, symmetric, positive definite, periodic, low rank: each turns \(O(n^3)\) into
   something far cheaper, and often more accurate.
9. **Check with an invariant.** Parseval, a known moment, a symmetry, the residual of a solve.

## Worked example
*Compute \(f(x) = \sqrt{x^2 + 1} - x\) for \(x\) from 0 to \(10^{200}\), to full relative precision.*

**Find the subtraction.** For large \(x\), \(\sqrt{x^2 + 1} \approx x + \tfrac{1}{2x}\), so the true value is about
\(\tfrac{1}{2x}\). At \(x = 10^8\), \(x^2 + 1 = 10^{16} + 1\) rounds to \(10^{16}\) and the formula returns exactly
0 instead of \(5 \times 10^{-9}\). Every digit is lost once \(x > 10^8\), and many are lost well before.

**Rewrite.** Multiply and divide by the conjugate:
\(f(x) = \dfrac{(x^2 + 1) - x^2}{\sqrt{x^2 + 1} + x} = \dfrac{1}{\sqrt{x^2 + 1} + x}\). The denominator adds two
positive numbers: no cancellation.

**Factor out the scale.** For \(x = 10^{200}\), \(x^2\) overflows. Write \(\sqrt{x^2 + 1} = x\sqrt{1 + 1/x^2}\) for
\(x > 1\), so \(f(x) = \dfrac{1}{x\,(1 + \sqrt{1 + x^{-2}})}\); for \(x \le 1\) use the plain conjugate form.

**Check.** \(f(0) = 1\). For huge \(x\), \(f(x) \to 1/(2x)\): at \(x = 10^{200}\) the result is
\(5 \times 10^{-201}\), as it should be. The rewritten formula is accurate to a few ulps everywhere: the problem
was never ill-conditioned, only the formula was.

## Common traps
- Testing `if x == 0` but not `if 1 + x == 1`.
- Computing a tail probability as `1 - cdf(x)`, or a variance as \(E[X^2] - E[X]^2\) when the mean is large.
- Taking \(h\) "as small as possible" in a difference quotient.
- Stopping an iteration on a tolerance tighter than the arithmetic allows, so it never stops, or on \(|f(x)|\)
  alone, so it stops too early.
- Trusting a solver's output without a residual check when \(\kappa\) is large.
- Comparing methods per sample instead of per function evaluation (antithetic pairs cost two).
- Blaming randomness for an error that a deterministic test (a known integral, a symmetric case) would expose.

## Reading plan
1. Goldberg, *What Every Computer Scientist Should Know About Floating-Point Arithmetic*: the sections
   "Rounding Error" and "Cancellation" (the quadratic formula and the \(\ln(1 + x)\) trick appear there).
2. The Python `math` module documentation for `log1p`, `expm1`, `fsum`, `ulp`, `nextafter` and `erfc`: know what
   the library already does accurately.
3. Higham, *Computing the nearest correlation matrix: a problem from finance* (2002), for the hard problem on
   alternating projections.
4. Then work the problems in order: the Easy ones are each one idea from "From zero"; the Medium ones are the
   standard algorithms; the Hard ones combine structure with stability.
