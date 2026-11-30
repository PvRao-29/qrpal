### The idea
Use the second derivatives at the knots, \(M_i = S''(x_i)\), as the unknowns. On each interval \(S''\) is linear,
so two integrations and the two interpolation conditions pin the cubic down completely in terms of \(M_i\) and
\(M_{i+1}\). Only continuity of \(S'\) is left to impose, and it couples each knot to its two neighbours: a
tridiagonal system.

### Derivation
On \([x_i, x_{i+1}]\) with \(h_i = x_{i+1} - x_i\), \(a = x_{i+1} - t\) and \(b = t - x_i\):

$$S(t) = \frac{M_i a^3 + M_{i+1} b^3}{6 h_i} + \Big(\frac{y_i}{h_i} - \frac{M_i h_i}{6}\Big) a
+ \Big(\frac{y_{i+1}}{h_i} - \frac{M_{i+1} h_i}{6}\Big) b.$$

It has \(S'' = (M_i a + M_{i+1} b)/h_i\) and passes through both end values. Equating the one-sided slopes at
each interior knot \(x_i\):

$$h_{i-1} M_{i-1} + 2(h_{i-1} + h_i) M_i + h_i M_{i+1} = 6\left(\frac{y_{i+1} - y_i}{h_i} - \frac{y_i - y_{i-1}}{h_{i-1}}\right),$$

with \(M_0 = M_{n-1} = 0\). Each diagonal entry is at least twice the sum of the off-diagonals in its row, so
Gaussian elimination without pivoting (the Thomas algorithm) is stable: \(O(n)\).

**Integral.** \(\int_{x_i}^{x_{i+1}} S = h_i \frac{y_i + y_{i+1}}{2} - h_i^3 \frac{M_i + M_{i+1}}{24}\): the
trapezoid rule plus a curvature correction.

### Sanity checks
- Two knots: a straight line. Collinear data: \(M = 0\) and the spline is that line.
- The tent \((0,0), (1,1), (2,0)\): \(M_1 = -3\), \(S(0.5) = 0.6875\) (above the chord's 0.5), area 1.25.
- Data from \(y = x^2\) on 0..3: the spline is **not** \(x^2\), because \(x^2\) has \(S'' = 2\), not 0, at the ends.
  The error is largest near the ends and shrinks towards the middle.
- Runge's function \(1/(1 + 25x^2)\) on 11 equispaced knots: the degree-10 polynomial is off by 1.9 near
  \(x = \pm 0.94\); the spline stays within 0.022 everywhere.

### Usual mistakes
- Solving for the four coefficients of every piece as a dense \(4(n-1)\)-unknown system: correct, but \(O(n^3)\).
- An off-by-one in the right-hand side (dividing by the wrong \(h\)), or forgetting the factor 6.
- Evaluating the last knot with an out-of-range interval index; extrapolating instead of returning `None`.
- Assuming equal spacing.

### Follow-ups an interviewer asks next
- Clamped spline? (Prescribe \(S'(x_0)\) and \(S'(x_{n-1})\); the two end equations change, the system stays
  tridiagonal.)
- Why is the natural spline "the smoothest interpolant"? (Among all \(C^2\) interpolants it minimises
  \(\int S''^2\), the bending energy.)
- Would you use it for a yield curve? (Splines on yields can produce oscillating forward rates; practitioners often
  interpolate log discount factors or use monotone or tension splines.)
- Accuracy for smooth data? (Error \(O(h^4)\) in the interior; near natural ends only \(O(h^2)\) unless the true
  second derivative vanishes there.)
