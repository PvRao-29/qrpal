### The idea
\(|b|\) has a kink at zero. At a kink the slope is a whole interval, \([-\lambda, \lambda]\), and that interval
can absorb the pull of the data. So zero is the minimiser whenever the pull is at most \(\lambda\). With many
predictors, apply the one-coefficient answer to one coordinate at a time.

### Derivation
Expand \(f(b) = \tfrac12 (x^\top x)\, b^2 - (x^\top y)\, b + \lambda |b| + \text{const}\) and take cases.
- \(b > 0\): \(f'(b) = x^\top x\, b - x^\top y + \lambda = 0\) gives \(b = (x^\top y - \lambda)/x^\top x\), valid only if \(x^\top y > \lambda\).
- \(b < 0\): \(b = (x^\top y + \lambda)/x^\top x\), valid only if \(x^\top y < -\lambda\).
- Otherwise \(b = 0\): the subgradient there is \([-x^\top y - \lambda,\; -x^\top y + \lambda]\), which contains 0
  exactly when \(|x^\top y| \le \lambda\).

$$\hat b = \frac{S(x^\top y, \lambda)}{x^\top x}, \qquad S(z, \lambda) = \operatorname{sign}(z)\,\max(|z| - \lambda,\, 0).$$

**Coordinate descent.** With the other coefficients fixed, the objective in \(b_j\) is the same problem with \(y\)
replaced by the partial residual \(r_j = y - \sum_{k \ne j} x_k b_k\):

$$b_j \leftarrow \frac{S(x_j^\top r_j,\, \lambda)}{x_j^\top x_j}.$$

A fixed point satisfies the optimality (KKT) conditions: \(x_j^\top (y - Xb) = \lambda \operatorname{sign}(b_j)\)
when \(b_j \ne 0\), and \(|x_j^\top (y - Xb)| \le \lambda\) when \(b_j = 0\).

### Sanity checks
- Orthonormal columns: \(b_j = S(x_j^\top y, \lambda)\). Lasso **subtracts** \(\lambda\) from each least-squares
  coefficient and clips at zero (soft threshold); ridge **divides** by \(1 + \lambda\); best-subset keeps or kills
  (hard threshold).
- \(b = 0\) passes the KKT test iff \(\lambda \ge \max_j |x_j^\top y|\). That is \(\lambda_{\max}\), where a
  regularisation path starts. In the example \(X^\top y = (9, 12)\), so everything is zero from \(\lambda = 12\).
- \(\lambda = 0\): least squares, and the sweeps are Gauss-Seidel on the normal equations.

### Usual mistakes
- Thresholding the least-squares slope, \(S(x^\top y / x^\top x, \lambda)\), instead of \(S(x^\top y, \lambda)/x^\top x\).
- Updating every coordinate from the old vector. That is a different iteration and it need not converge.
- Hard thresholding: leaving the survivors unshrunk.
- Mixing conventions. With a \(1/(2n)\) loss the threshold is \(n\lambda\); without the \(\tfrac12\) it is \(\lambda/2\).

### Follow-ups an interviewer asks next
- Why zeros for L1 and not L2, geometrically? (The L1 ball has corners on the axes and the error contours usually
  touch it at a corner; the L2 ball is round. Equivalently, \(\lambda b^2\) has zero slope at 0, so leaving zero is
  always worth it.)
- Is the solution unique? (Yes if \(X\) has full column rank; otherwise the fitted values are, the coefficients
  may not be.)
- Two highly correlated predictors? (Lasso tends to keep one and drop the other; ridge and the elastic net share
  the weight.)
- Degrees of freedom of a lasso fit? (The expected number of non-zero coefficients.)
