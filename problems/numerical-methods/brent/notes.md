### The idea
Keep the invariant of bisection (a bracket \([b, c]\) with \(f(b) f(c) < 0\)) but choose the next point by
interpolation whenever that is safe. The interpolation step is accepted only if it lands inside the bracket and
the steps keep shrinking geometrically; otherwise bisect. The result can never be much slower than bisection,
and near a simple root it converges superlinearly.

### Derivation
**Inverse quadratic interpolation.** Fitting \(y\) as a quadratic in \(x\) would mean solving a quadratic for the
crossing (two roots, or none). Fitting \(x\) as a quadratic in \(y\) and setting \(y = 0\) gives one value directly.
By Lagrange's formula,

$$x = \frac{a\,f_b f_c}{(f_a - f_b)(f_a - f_c)} + \frac{b\,f_a f_c}{(f_b - f_a)(f_b - f_c)} + \frac{c\,f_a f_b}{(f_c - f_a)(f_c - f_b)}.$$

It needs three distinct \(f\) values; with only two distinct points, use the secant step instead.

**Brent's loop** (with \(b\) the best point, \(c\) the other end of the bracket, \(a\) the previous \(b\)):
1. If \(f(b)\) and \(f(c)\) have the same sign, reset \(c = a\) (the bracket is \([a, b]\)).
2. If \(|f(c)| < |f(b)|\), swap so that \(b\) is the better point.
3. Stop if half the bracket \(|c - b|/2\) is below the tolerance.
4. Try IQI (or secant). Accept the step \(d\) only if it stays inside the bracket (well short of \(c\)) and
   \(|d|\) is less than half the step taken two iterations ago; otherwise take the midpoint.
5. Never step by less than the tolerance, so the bracket keeps shrinking.

The "half the step before last" rule bounds the number of evaluations by a small multiple of bisection's, and near
a simple root the IQI steps converge with order about 1.84.

**IRR.** Put \(x = 1/(1 + r)\): \(\text{NPV} = \sum_t c_t x^t\), a polynomial. Descartes' rule of signs says one
sign change in the coefficients gives exactly one positive root. \(f(0) = c_0\) (after dropping leading zero
flows) and \(f(x)\) takes the sign of the last flow for large \(x\), so doubling \(x\) from 1 finds a bracket.

### Sanity checks
- \(\sqrt2\) on \([0, 2]\) to full precision: 10 evaluations; bisection needs 52.
- An IRR of a bond bought at par equals its coupon rate: `irr([-100, 10, 10, 110])` is 0.1.
- A loss of 99% over ten periods: \(r = 0.01^{1/10} - 1 = -0.369\).

### Usual mistakes
- Plain secant or Newton from the bracket ends: on \((x - 0.5)(x - 4)(x + 2)\) with bracket \([0.1, 3.9]\) the
  secant iterates converge to 4, outside the bracket.
- Forgetting the safeguards: without step 4, interpolation steps can creep towards the root one tiny step at a
  time on functions that are flat on one side of it (\(x^{10} = 10^{-6}\) on \([0, 1]\)).
- A convergence test on \(|f(x)|\) alone: for a flat function a large interval has tiny \(|f|\).
- For the IRR, solving in \(r\) with Newton from 10%: for a big loss the first step lands below \(-1\), where the
  discount factors are meaningless.

### Follow-ups an interviewer asks next
- Why not always Newton? (It needs the derivative, can leave the bracket, and is only locally convergent; Brent
  needs neither a derivative nor a good starting point.)
- Implied volatility with Brent? (Bracket \([10^{-4}, 5]\): the Black–Scholes price is increasing in volatility, so
  the bracket is valid whenever the price is within the no-arbitrage bounds.)
- Several sign changes in the cash flows? (Several IRRs can exist; report NPV at the cost of capital instead.)
- What is Dekker's method? (Brent's predecessor: secant with bisection fall-back, without the step-size rule,
  which can be very slow in bad cases.)
