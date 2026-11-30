### The idea
In the singular-vector basis ridge is \(r\) separate one-dimensional problems. Along direction \(u_j\) the
least-squares fit is kept in the proportion \(d_j^2/(d_j^2 + \lambda)\): strong directions (large \(d_j\)) are
barely touched, weak ones are almost removed. The degrees of freedom just add up those proportions, which is
why they make sense as "how many directions the fit really uses".

### Derivation
With \(X = U \operatorname{diag}(d) V^\top\),
\(X^\top X + \lambda I = V \operatorname{diag}(d^2 + \lambda) V^\top\) (on the row space; the null space gets
\(\lambda\) and is killed by \(X\)), so

$$H_\lambda = U \operatorname{diag}\Big(\frac{d_j^2}{d_j^2 + \lambda}\Big) U^\top, \qquad \mathrm{df}(\lambda) = \sum_{j:\,d_j > 0} \frac{d_j^2}{d_j^2 + \lambda}.$$

**Inverse.** \(\mathrm{df}'(\lambda) = -\sum d_j^2/(d_j^2 + \lambda)^2 < 0\) and
\(\mathrm{df}''(\lambda) = 2\sum d_j^2/(d_j^2+\lambda)^3 > 0\): strictly decreasing and convex, from \(r\) at
0 to 0 at infinity. So each target in \((0, r)\) has one root. Newton from \(\lambda_0 = 0\): the tangent of a
convex decreasing function lies below the curve, so each Newton step lands at or before the root and the
iterates rise monotonically to it. When the root is huge (tiny target) the early steps roughly double
\(\lambda\), so it takes a few dozen steps; bisection on \(\log\lambda\) is a safe alternative.

**From \(X\).** \(X^\top X v = d^2 v\) implies \(XX^\top (Xv) = d^2 (Xv)\), and \(Xv \ne 0\) when \(d > 0\): the
two Gram matrices share their non-zero eigenvalues. Use the smaller one, \(O(\min(n,p)^3)\) per Jacobi sweep.

### Sanity checks
- \(\lambda = d^2\) for every direction: each keeps half, \(\mathrm{df} = r/2\).
- Large \(\lambda\): \(\mathrm{df} \approx \sum d_j^2/\lambda = \lVert X\rVert_F^2/\lambda\), so a tiny target
  \(t\) needs \(\lambda \approx \lVert X\rVert_F^2/t\).
- \(p > n\): \(\mathrm{df} \le n\) for every \(\lambda > 0\), and \(\mathrm{df}(0^+) = \operatorname{rank} X\).
- Duplicating a column does not add a degree of freedom: it adds a zero singular value.

### Usual mistakes
- Summing \(d_j/(d_j + \lambda)\) (singular values instead of their squares).
- Counting zero singular values as \(0/0 = 1\) at \(\lambda = 0\), so \(\mathrm{df}(0) = k\) instead of the rank.
- Returning a root for a target above the rank, or a large finite \(\lambda\) for target 0.
- Stopping Newton after a fixed handful of steps: for a target of \(10^{-6}\) the iterates are still doubling.
- Building \(X^\top X\) when \(p = 8 > n = 3\) and then treating its 5 zero eigenvalues (computed as
  \(\pm 10^{-15}\)) as directions.

### Follow-ups an interviewer asks next
- *What is df for the lasso?* The expected number of non-zero coefficients (Zou, Hastie and Tibshirani): for a
  given fit, the size of the active set is an unbiased estimate.
- *How does df enter model selection?* Through \(C_p\) or AIC, \(\mathrm{RSS} + 2\sigma^2\mathrm{df}\), and GCV,
  \(\mathrm{RSS}/(1 - \mathrm{df}/n)^2\).
- *Why is \(\operatorname{trace} H\) a degrees-of-freedom count at all?* For linear smoothers,
  \(\sum_i \mathrm{Cov}(\hat y_i, y_i)/\sigma^2 = \operatorname{trace} H\), which is the parameter count for
  least squares.
- *What should you standardise first?* The columns, because the penalty is not scale invariant: a column measured
  in cents instead of dollars has 100 times the singular value and is shrunk much less.
