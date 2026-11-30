### The idea
Bisection uses only the **sign** of \(f\): trap the root in an interval and halve it. Newton uses the **slope**:
pretend \(f\) is its tangent line and jump to where the line crosses zero. Bisection gains one binary digit per
step. Newton, once close, doubles the number of correct digits per step.

### Derivation
**Newton.** The tangent at \(x_k\) is \(f(x_k) + f'(x_k)(x - x_k)\). Setting it to zero:

$$x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)}.$$

**Horner's rule** evaluates \(f\) and \(f'\) together. Run through the coefficients \(c\) from the highest degree:
`d = d * x + f`, then `f = f * x + c`. At the end `f` is \(f(x)\) and `d` is \(f'(x)\) (the product rule applied
to the same recurrence).

**Why it is fast.** Let \(e_k = x_k - r\) be the error. Expanding \(f\) about the root \(r\) gives

$$e_{k+1} \approx \frac{f''(r)}{2 f'(r)}\,e_k^2 :$$

the error is squared at each step (quadratic convergence), provided \(f'(r) \ne 0\) and you start close enough.

**Bisection.** If \(f\) is continuous and changes sign on \([\text{lo}, \text{hi}]\), a root lies inside (the
intermediate value theorem). Whichever half still shows a sign change contains a root. After \(k\) halvings the
bracket has width \((\text{hi} - \text{lo})/2^k\), so reaching width `tol` takes

$$k = \left\lceil \log_2 \frac{\text{hi} - \text{lo}}{\text{tol}} \right\rceil \text{ steps}:$$

about 3.3 steps per decimal digit, regardless of \(f\).

**Square root.** For \(f(x) = x^2 - a\): \(x - \dfrac{x^2 - a}{2x} = \dfrac12\left(x + \dfrac{a}{x}\right)\), the
average of a guess and \(a\) divided by the guess. One is too big, the other too small.

### Sanity checks
- \(\sqrt2\) from 1: 1.5, 1.41667, 1.4142157, 1.41421356237. Correct digits: 1, 3, 6, 12.
- From a far start the square-root rule only halves: \(x = 10^6\) for \(a = 10^6\) gives 500000, 250000, … It
  takes about \(\log_2\sqrt a\) steps to get near the root; only then does the squaring start.
- Bisection from a bracket of width 2 to \(10^{-6}\) takes 21 steps. Newton takes about 5.

### Usual mistakes
- Reading the coefficients in the wrong order (lowest degree first).
- Checking the derivative only at the start. It can vanish at a later iterate.
- In bisection, comparing the midpoint's sign with the wrong end, or testing \(f(\text{lo}) \cdot f(\text{mid}) < 0\)
  with values so small that the product underflows to 0.
- Believing Newton always converges. It fails at a flat tangent, can cycle (\(x^3 - 2x + 2\) from 0 bounces
  between 0 and 1), and can jump to a different root from the one you wanted.
- At a repeated root \(f'(r) = 0\), convergence drops to linear: the error only halves at a double root.
- Thinking the starting point of the square-root iteration matters much. From \(x_0 = a\) and from \(x_0 = 1\)
  the first step lands on the same value, \((a+1)/2\), so the two runs agree from then on.

### Follow-ups an interviewer asks next
- How would you make Newton safe? (Keep a bracket; if a Newton step leaves it, take a bisection step instead.)
- No derivative available? (Secant method: use the slope through the last two points. Order \(\approx 1.618\).)
- Newton for a maximum of \(g\)? (Solve \(g' = 0\): \(x - g'(x)/g''(x)\). In many dimensions, \(x - H^{-1}\nabla g\).)
- Why is an implied volatility solved this way? (The option price is increasing in volatility, so a bracket is
  easy to find, and the derivative, vega, is available in closed form.)
