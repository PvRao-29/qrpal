## Why this matters
Every later topic assumes a handful of skills are automatic: counting outcomes, summing a series, approximating a
function near a point, solving an equation that has no formula, and optimising under a constraint. A compounded
backtest return is a product, so you study its logarithm. A maximum-likelihood fit or an implied volatility is a
root-finding problem. A portfolio is a constrained optimisation. If these tools are shaky, so is everything
built on them. This topic makes them reflexes, along with the mental arithmetic to sanity-check a number.

## From zero

**Counting.** If a task has two stages with \(a\) and then \(b\) choices, it has \(ab\) outcomes (the product
rule). So \(n\) distinct things can be ordered in \(n!\) ways. To choose \(k\) of \(n\) when order does not
matter, count the ordered picks, \(n(n-1)\cdots(n-k+1)\), then divide by the \(k!\) orders of the same set:

$$\binom{n}{k} = \frac{n!}{k!\,(n-k)!}.$$

"Divide by what you overcounted" also handles repeated letters: LEVEL has \(5!/(2!\,2!) = 30\) orderings, because
swapping the two Ls or the two Es changes nothing. To split identical items among boxes, draw the items as stars
and separate the boxes with bars: 4 items into 3 boxes is a row of 4 stars and 2 bars, \(\binom{6}{2} = 15\) ways.
For "at least one of several events", add the singles, subtract the pairwise overlaps, add back the triples
(inclusion-exclusion): from 1 to 30 there are \(15 + 10 - 5 = 20\) multiples of 2 or 3.

**Geometric series.** Each term is \(r\) times the one before. Let \(S = 1 + r + \dots + r^{n-1}\). Then \(rS\)
is the same list shifted one place, so \(S - rS = 1 - r^n\) and

$$S = \frac{1 - r^n}{1 - r} \quad (r \ne 1).$$

If \(|r| < 1\) the \(r^n\) dies away and the infinite sum is \(1/(1-r)\): \(1 + \tfrac12 + \tfrac14 + \dots = 2\).
Discounted cash flows and "keep trying until it works" waiting times are both this sum.

**Exponentials and logarithms.** Compounding a rate \(r\) in \(m\) steps multiplies by \((1 + r/m)^m\), which
tends to \(e^r\) as \(m\) grows; that limit defines \(e\). The logarithm undoes it, and \(\ln(ab) = \ln a + \ln b\)
turns products into sums. Returns compound by multiplying, so the log return \(\ln(1 + R)\) is the quantity that
adds over time. Keep these in your head: \(\ln 2 \approx 0.693\), \(\ln 3 \approx 1.10\), \(\ln 10 \approx 2.30\).

**Derivatives and Taylor's idea.** The derivative is the local slope: \(f(x + h) \approx f(x) + f'(x)\,h\) for
small \(h\). Taylor's formula continues the pattern with higher derivatives:

$$f(x) \approx f(0) + f'(0)\,x + \frac{f''(0)}{2!}\,x^2 + \frac{f'''(0)}{3!}\,x^3 + \dots$$

To first order \(e^x \approx 1 + x\), \(\ln(1+x) \approx x\) and \((1+x)^a \approx 1 + ax\). These three do most
mental estimates: \(1.03^5 \approx 1.15\), \(\sqrt{1.04} \approx 1.02\). Each further term is smaller by another
factor of \(x\), so the first term you drop tells you the size of the error.

**Integrals.** \(\int_a^b f(x)\,dx\) is the area under \(f\), and integration reverses differentiation:
\(\int_0^1 x^2\,dx = \tfrac13\). For a random variable with density \(f\), \(E[g(X)] = \int g(x) f(x)\,dx\), so a
uniform \(U\) on \((0,1)\) has \(E[U^2] = \tfrac13\). When no antiderivative exists, you add up thin trapezoids.

**Solving \(f(x) = 0\).** *Bisection*: if \(f\) changes sign on an interval, a root is inside. Test the
midpoint, keep the half that still has the sign change, repeat. One binary digit per step, guaranteed.
*Newton's method*: follow the tangent line to where it crosses zero, \(x_{\text{new}} = x - f(x)/f'(x)\). For
\(x^3 = 10\) starting from 2: \(2 - (8 - 10)/12 = 2.167\) (the root is 2.154). Far faster near the root, but it
needs a derivative and a sensible start.

**Optimising under a constraint.** To maximise \(f\) subject to \(g = c\), introduce a multiplier \(\lambda\)
and solve \(\nabla f = \lambda \nabla g\) together with the constraint. Example: maximise \(xy\) subject to
\(x + y = 10\). The conditions are \(y = \lambda\) and \(x = \lambda\), so \(x = y = 5\). The intuition: at the
optimum a small shift along the constraint must not help, so the gain per unit of constraint is the same
everywhere, and \(\lambda\) is that common value.

**Backward induction.** When a process ends in known states, solve it from the end. Two players alternately take
1 or 2 coins from a pile, and whoever takes the last coin wins. A pile of 1 or 2 is a win for the player to move.
A pile of 3 is a loss: either move leaves a winning pile. So 4 and 5 are wins (move to 3), 6 is a loss, and so
on. The same end-first reasoning prices optimal-stopping games.

## The moves
1. **Count ordered, then divide by the overcount.** Or count the complement, or draw stars and bars.
2. **For a sum, find the ratio**: multiply by \(r\) and subtract. If there is an extra factor of \(k\),
   differentiate the geometric series with respect to \(r\).
3. **For a product or a growth rate, take logs.**
4. **For "roughly how big", expand to first order** and use the next term as the error.
5. **For an equation with no formula, bracket the root**, then bisect or take Newton steps.
6. **For a constrained optimum, set the gradients proportional**, and read the multiplier as the price of the
   constraint.
7. **For a game or a stopping problem, label the end states** and work backwards.
8. **Check every answer against a case you know**: \(n = 1\), \(r = 0\), \(x \to 0\).

## Worked example
*How many years does money take to triple at 7% a year, compounded annually? No calculator.*

We need \(1.07^t = 3\). Take logs: \(t = \ln 3 / \ln 1.07\). The numerator is 1.10. For the denominator, build the
Taylor series of \(\ln(1+x)\): its first three derivatives at 0 are \(1, -1, 2\), so

$$\ln(1 + x) \approx x - \frac{x^2}{2} + \frac{x^3}{3}.$$

With \(x = 0.07\): \(0.07 - 0.00245 + 0.00011 = 0.0677\). So \(t \approx 1.0986 / 0.0677 \approx 16.2\) years.
(The exact answer is 16.24.)

Check it by a different route. The rule of 72 gives a doubling time of \(72/7 \approx 10.3\) years, and tripling
takes \(\ln 3/\ln 2 \approx 1.58\) times as long: 16.3 years. The two routes agree. The first-order term alone,
\(\ln 1.07 \approx 0.07\), would have given 15.7, half a year out: the second-order term mattered.

## Common traps
- **Counting.** Decide whether order matters before you count. Stars and bars counts ordered splits with zeros
  allowed; other variants need a shift first.
- **Series.** Using \(1/(1-r)\) when \(|r| \ge 1\), or forgetting that \(n\) terms end at \(r^{n-1}\).
- **Returns.** Simple returns do not add across time: up 10% then down 10% is not flat.
- **First-order approximations** need a small exponent as well as a small \(x\): \(1.1^{10}\) is 2.59, not 2.
- **Newton's method** with a flat tangent or a distant starting point.
- **Lagrange.** A stationary point is not automatically a maximum, and it may violate a bound such as \(x \ge 0\).
- **Floating point.** Subtracting nearly equal numbers (\(1 - 0.9999999\ldots\)) leaves few correct digits.

## Reading plan
1. Zhou, ch. 3.1 (Limits and Derivatives) and ch. 3.2 (Integration): Basics of derivatives, Maximum and minimum,
   Basics of integration, Expected value using integration.
2. Zhou, ch. 3.4 (Important Calculus Methods): Taylor's series, Newton's method, Lagrange multipliers.
3. Zhou, ch. 4.2 (Combinatorial Analysis): the introduction, then Poker hands, Hopping rabbit, Application letters.
4. Conroy, Appendix B (Handy Series Formulas), and Bester, Appendix C (Crib sheet).
5. Bester, Appendix A (Tricks): A.1 "Start with simplest case" and A.3 "Recursion"; then question 39 (work
   backwards) and answer 23 (a binomial coefficient without three factorials).
6. Zhou, ch. 2.2 (Trailing zeros) and ch. 2.5 (Series Summation).
7. Max Dama, §3.4 (Mental Math), and the "up x% then down x%" question in §3.1.
8. Mosteller, problems 45 and 46 (matches), and MIT Quant Bible, §7.7 (the poisoned wine question).

Then work the problems in order, and run the drills until the mental-arithmetic cards take seconds.
