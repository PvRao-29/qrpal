### The idea
If you know the *form* of the error, two estimates at different steps are two equations in two unknowns (the
answer and the leading error coefficient). Solve them and the leading error term is gone. Each additional estimate
removes one more term.

### Derivation
With \(A(h) = A + c_1 h^p + O(h^{p+q})\) and \(h' = h/r\):

$$r^p A(h/r) - A(h) = (r^p - 1)A + O(h^{p+q}) \quad\Rightarrow\quad A \approx A(h/r) + \frac{A(h/r) - A(h)}{r^p - 1}.$$

The combined sequence has the expansion \(A + c_2' h^{p+q} + \dots\), so the same step with exponent \(p + q\)
removes the next term. Writing \(R_{i,0} = A(h/r^i)\):

$$R_{i,j} = R_{i,j-1} + \frac{R_{i,j-1} - R_{i-1,j-1}}{r^{\,p + (j-1)q} - 1}, \qquad \text{answer } R_{n-1,n-1}.$$

Equivalently, \(R_{n-1,n-1}\) is the \(A\) that makes the model with \(n - 1\) error terms fit all \(n\) estimates
exactly: a polynomial fit in \(h^q\) evaluated at \(h = 0\).

**Central differences.** \(f(x \pm h) = f \pm h f' + \tfrac{h^2}{2} f'' \pm \tfrac{h^3}{6} f''' + \dots\), so
\(D(h) = f' + \tfrac{h^2}{6} f''' + \tfrac{h^4}{120} f^{(5)} + \dots\): only even powers, \(p = q = 2\). Each
level gains two orders.

### Sanity checks
- One level is the estimate itself. A model that is exactly a polynomial with \(n\) terms is recovered exactly.
- The first step with \(r = 2\), \(p = 2\) is \((4A(h/2) - A(h))/3\): applied to the trapezoid rule this **is**
  Simpson's rule; the full tableau is Romberg integration.
- \(e^x\) at 0 from \(h = 0.5\): \(D(0.5)\) is 4% high; five levels give 1 to 15 digits while the smallest step is
  still \(0.03\). A plain central difference at its best step gives only about 11 digits.

### Usual mistakes
- Assuming the wrong exponents: using \(p = q = 1\) on central differences removes terms that are not there and
  leaves the real ones, which can be worse than not extrapolating.
- Dividing by \(r^p\) instead of \(r^p - 1\), or using the same exponent at every level.
- Extrapolating from steps that are already so small that rounding dominates: the combination amplifies noise
  (its weights sum to 1 but alternate in sign).
- Extrapolating a quantity whose error is not smooth in \(h\) (a binomial tree price oscillates with the parity of
  the number of steps; extrapolate even and odd step counts separately).

### Follow-ups an interviewer asks next
- You don't know \(p\)? (Estimate it from three estimates: \(p \approx \log_r \frac{A(h) - A(h/r)}{A(h/r) - A(h/r^2)}\).)
- What is Romberg integration? (Trapezoid rules at \(n, 2n, 4n, \dots\) panels extrapolated with \(p = q = 2\);
  for a smooth integrand it converges faster than any fixed-order rule.)
- How would you use this on a Monte Carlo price with time-step bias? (Run the scheme at \(\Delta t\) and
  \(\Delta t/2\) with common random numbers and combine as \(2V_{\Delta t/2} - V_{\Delta t}\) for a first-order
  bias; the variance rises, so check the trade-off.)
