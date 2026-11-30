### The idea
Replace the integrand on each small piece by something you can integrate by hand: a straight line (trapezoid) or
a parabola (Simpson). The rule is then just a weighted sum of function values, and the only question is how the
error behaves as the grid gets finer.

### Derivation
**Trapezoid.** One panel \([x_i, x_{i+1}]\) has area \(\tfrac{h}{2}(f_i + f_{i+1})\). Add the panels: every
interior point belongs to two panels and is counted twice, giving weights \(\tfrac12, 1, 1, \dots, 1, \tfrac12\)
times \(h\).

**Simpson.** Over two panels \([-h, h]\) fit \(p(x) = \alpha x^2 + \beta x + \gamma\) through the three points.
\(\int_{-h}^{h} p = \tfrac23\alpha h^3 + 2\gamma h\), and from the three values \(\gamma = f_1\),
\(\alpha h^2 = \tfrac12(f_0 + f_2) - f_1\). Substituting,

$$\int_{-h}^{h} p(x)\,dx = \frac{h}{3}\,(f_0 + 4 f_1 + f_2).$$

Add the pairs of panels. A point shared by two pairs (an even interior index) gets weight \(1 + 1 = 2\); the
middle point of each pair (an odd index) gets 4.

**Errors.** For a smooth integrand,

$$T - \int_a^b f \approx \frac{(b-a)\,h^2}{12}\,\overline{f''}, \qquad
S - \int_a^b f \approx \frac{(b-a)\,h^4}{180}\,\overline{f''''}.$$

Doubling \(n\) halves \(h\): the trapezoid error falls by a factor of 4, Simpson's by 16. The trapezoid rule is
exact for straight lines (\(f'' = 0\)); Simpson's rule is exact for cubics (\(f'''' = 0\)), one degree more than
the parabola it is built from, because the error of \(x^3\) on a pair of panels is odd about the middle and
cancels.

**A link worth knowing.** \(S_{2n} = \dfrac{4\,T_{2n} - T_n}{3}\): Simpson is the trapezoid rule with its leading
error term cancelled (Richardson extrapolation).

### Sanity checks
- \(x^2\) on \([0,1]\): \(T_1 = 0.5\), \(T_2 = 0.375\), \(T_4 = 0.34375\). Errors \(\tfrac16, \tfrac1{24}, \tfrac1{96}\): a factor of 4 each time.
- \(x^4\) on \([0,1]\): \(S_2 = \tfrac{5}{24}\), \(S_4 = \tfrac{77}{384}\). Errors \(\tfrac{1}{120}\) and \(\tfrac{1}{1920}\): a factor of 16.
- Normal density on \([0,1]\) with only two panels: 0.34153 against the true 0.34134. Three function values
  already give three correct digits.

### Usual mistakes
- Treating \(n\) as the number of points instead of the number of panels (\(n + 1\) points).
- Swapping the 4s and 2s, or giving the end points weight 2.
- Accepting an odd \(n\) for Simpson.
- Accumulating `x += h` over thousands of steps instead of computing \(a + i\,h\): rounding drift.
- Expecting the convergence rates when the integrand has a kink or a singularity inside the interval. Split the
  interval at the kink.

### Follow-ups an interviewer asks next
- How many panels for a given accuracy? (Trapezoid error \(\propto 1/n^2\), Simpson \(\propto 1/n^4\): one more
  digit costs \(\sqrt{10}\times\) or \(10^{1/4}\times\) more panels.)
- No formula for the error? (Compute with \(n\) and \(2n\); the difference estimates the error of the coarser one.)
- When is plain Monte Carlo better? (High dimension: its error is \(\propto 1/\sqrt{N}\) whatever the dimension,
  while a grid with \(m\) points per axis needs \(m^d\) evaluations.)
- The upper tail \(P(Z > 6)\)? (Do not integrate to infinity on a grid, and do not compute \(1 - \Phi(6)\). Use
  `erfc`, or integrate the tail after a change of variable.)
