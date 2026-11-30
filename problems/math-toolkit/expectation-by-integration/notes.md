### The idea
\(E[g(X)]\) is the integral of \(g\) against the density. When \(g\) is a max, a min or an absolute value it is
made of simple pieces, so cut the range where the pieces meet and integrate each one. For non-negative variables
there is a shortcut: the mean is the area under the survival curve.

### Derivation
**\(E[\max(U, c)]\).** For \(0 < c < 1\), the value is \(c\) when \(U < c\) and \(U\) otherwise:

$$\int_0^c c\,du + \int_c^1 u\,du = c^2 + \frac{1 - c^2}{2} = \frac{1 + c^2}{2}.$$

For \(c \le 0\) the max is always \(U\): \(\tfrac12\). For \(c \ge 1\) it is always \(c\).

**\(E|U - c|\).** For \(0 < c < 1\), two triangles:

$$\int_0^c (c - u)\,du + \int_c^1 (u - c)\,du = \frac{c^2}{2} + \frac{(1-c)^2}{2} = c^2 - c + \frac12.$$

Outside \((0,1)\) the sign of \(U - c\) never changes, so the answer is \(\left|\tfrac12 - c\right|\).

**\(E[\min(X, t)]\).** Directly: \(\int_0^t x\,\lambda e^{-\lambda x}dx + t\,e^{-\lambda t}\), which needs an
integration by parts. With the tail formula it is one line, because \(P(\min(X,t) > x) = e^{-\lambda x}\) for
\(x < t\) and 0 afterwards:

$$E[\min(X,t)] = \int_0^t e^{-\lambda x}\,dx = \frac{1 - e^{-\lambda t}}{\lambda}.$$

**Tail formula.** For \(X \ge 0\), write \(X = \int_0^\infty \mathbf 1\{X > x\}\,dx\) and take expectations:

$$E[X] = \int_0^\infty P(X > x)\,dx.$$

For a staircase the integral is a sum of rectangles, \(\sum_{i=0}^{m-1} s_i\,(t_{i+1} - t_i)\). The same number
comes from the point masses \(P(X = t_i) = s_{i-1} - s_i\): summation by parts turns one sum into the other.

### Sanity checks
- All three pieces join continuously at \(c = 0\) and \(c = 1\) (\(\tfrac12\) and 1 for the max).
- \(E[\max(U,c)] \ge \max(\tfrac12, c)\): the max is convex, so the expectation is at least the max of the
  expectations (Jensen). At \(c = \tfrac12\): 0.625 against 0.5.
- \(E|U - c|\) is smallest at \(c = \tfrac12\), the median, where it equals \(\tfrac14\).
- \(E[\min(X,t)] \to t\) as \(t \to 0\) and \(\to 1/\lambda\) as \(t \to \infty\).

### Usual mistakes
- Plugging in the mean: \(\max(\tfrac12, c)\), \(|\tfrac12 - c|\), \(\min(1/\lambda, t)\). An expectation does not
  pass through a non-linear function.
- Using the inside formula for \(c\) outside \((0,1)\): \((1 + c^2)/2\) at \(c = 2\) gives 2.5, not 2.
- Forgetting the lump of probability at the cap: \(\min(X,t) = t\) with probability \(e^{-\lambda t}\).
- In the staircase, multiplying each level by the wrong width (the step *before* it instead of after).

### Follow-ups an interviewer asks next
- \(E[X - t \mid X > t]\) for an exponential? (\(1/\lambda\), whatever \(t\) is: the exponential is memoryless.)
- \(E[(X - t)^+]\)? (\(\int_t^\infty e^{-\lambda x}dx = e^{-\lambda t}/\lambda\); with \(E[\min(X,t)]\) it adds up to \(1/\lambda\).)
- Expected maximum of \(n\) independent uniforms? (\(\int_0^1 (1 - x^n)\,dx = \dfrac{n}{n+1}\), by the tail formula.)
- Which \(c\) minimises \(E|X - c|\), and which minimises \(E(X - c)^2\)? (The median; the mean.)
