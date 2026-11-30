### The idea
Newton steps with \(-[\nabla^2 f]^{-1}\nabla f\). BFGS replaces the inverse Hessian by a matrix \(H\) that is
corrected after every step so that it reproduces the curvature just observed along that step. Each correction is
rank two and costs \(O(n^2)\); after enough steps \(H\) acts like the true inverse Hessian on the directions that
matter, and the steps become Newton-like.

### Derivation
**Secant condition.** For a quadratic, \(y = \nabla^2 f\,s\) exactly, so the inverse Hessian maps \(y\) to \(s\).
Ask the same of \(H_{k+1}\). Among symmetric matrices satisfying \(H y = s\), BFGS is the one closest to \(H_k\) in
a weighted Frobenius norm:

$$H_{k+1} = (I - \rho\,s y^\top) H_k (I - \rho\,y s^\top) + \rho\,s s^\top, \qquad \rho = 1/(y^\top s).$$

Check: \((I - \rho\,y s^\top)\,y = y - y = 0\), so \(H_{k+1} y = \rho\,s\,(s^\top y) = s\). Expanded with
\(h = H_k y\): \(H_{k+1} = H_k - \rho(s h^\top + h s^\top) + (\rho^2\, y^\top h + \rho)\,s s^\top\).

**Positive definiteness.** For any \(v\), \(v^\top H_{k+1} v = u^\top H_k u + \rho (s^\top v)^2\) with
\(u = (I - \rho\,y s^\top)v\). Both terms are \(\ge 0\) when \(\rho > 0\), and they cannot both vanish. So
\(y^\top s > 0\) (guaranteed by a Wolfe line search; checked and skipped with Armijo only) keeps every \(p\) a
descent direction.

**Line search.** Try \(t = 1\) first: near the minimum the quasi-Newton step is the right length, and accepting it
gives superlinear convergence. Before the first update, scale \(H_0 = I\) by \(y^\top s / y^\top y\) so the early
steps are the right size.

**The \(\sqrt u\) stall.** Near \(x^\*\), \(f(x) - f(x^\*) \approx \tfrac12 \lambda \lVert x - x^\*\rVert^2\),
which falls below \(u|f|\) once \(\lVert x - x^\*\rVert \lesssim \sqrt{u|f|/\lambda}\). There the Armijo test is
noise and backtracking fails; the gradient is still informative. Stop on the gradient, and accept steps that
leave \(f\) unchanged to rounding but shrink the gradient.

**Stable logistic terms.** \(\ln(1 + e^z) = z + \text{log1p}(e^{-z})\) for \(z > 0\) and \(\text{log1p}(e^z)\)
otherwise; \(\sigma(z) = 1/(1 + e^{-z})\) for \(z \ge 0\) and \(e^z/(1 + e^z)\) otherwise.

### Sanity checks
- On a quadratic with exact line searches BFGS terminates in at most \(n\) steps; with backtracking it takes a
  few more.
- Rosenbrock from \((-1.2, 1)\): about 40 iterations here; steepest descent needs thousands.
- Condition number \(10^5\): gradient descent's error shrinks by about \(1 - 2/\kappa\) per step, so millions of
  steps for eight digits; BFGS is unaffected after its first \(n\) or so steps.

### Usual mistakes
- Updating the Hessian approximation and then solving with it each step (correct, but \(O(n^3)\)); or mixing up
  the \(B\) (Hessian) and \(H\) (inverse) formulas.
- Updating when \(y^\top s \le 0\): \(H\) becomes indefinite and \(p\) may point uphill.
- Starting the line search at a tiny step, which throws away the quasi-Newton scaling.
- `math.log(1 + math.exp(z))` in the logistic loss: overflow at \(z > 709\).

### Follow-ups an interviewer asks next
- Memory for \(n = 10^6\)? (L-BFGS: keep the last \(m \approx 10\) pairs \((s, y)\) and apply \(H\) by the two-loop
  recursion in \(O(mn)\).)
- Constraints such as \(w \ge 0\)? (L-BFGS-B, projected quasi-Newton, or a change of variable.)
- Why not Newton for logistic regression? (For small \(n\) Newton (IRLS) is excellent; BFGS wins when the Hessian
  is expensive to form or solve.)
