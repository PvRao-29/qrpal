### The idea
For \(\lambda > 0\) the objective is a strictly convex quadratic in \(b\), so the minimiser is where the gradient
vanishes. The penalty adds \(\lambda\) to every eigenvalue of \(X^\top X\): that is why the system is always
solvable, and why the directions the data barely pin down are shrunk the most.

### Derivation
$$\nabla_b = -2X^\top (y - Xb) + 2\lambda b = 0 \quad\Longrightarrow\quad (X^\top X + \lambda I)\,\hat b = X^\top y .$$

For any \(v \ne 0\), \(v^\top (X^\top X + \lambda I) v = \lVert Xv \rVert^2 + \lambda \lVert v \rVert^2 > 0\): the
matrix is positive definite, hence invertible, whatever the rank of \(X\).

Write the SVD \(X = U D V^\top\) with singular values \(d_j\). Then

$$\hat b = \sum_j v_j\, \frac{d_j}{d_j^2 + \lambda}\, u_j^\top y, \qquad
\hat y = \sum_j u_j\, \frac{d_j^2}{d_j^2 + \lambda}\, u_j^\top y .$$

Along the \(j\)-th principal direction the least-squares fit is multiplied by \(d_j^2 / (d_j^2 + \lambda)\), so

$$\mathrm{df}(\lambda) = \operatorname{trace}(H_\lambda) = \sum_j \frac{d_j^2}{d_j^2 + \lambda}
= p - \lambda \operatorname{trace}\big[(X^\top X + \lambda I)^{-1}\big].$$

No SVD is needed in code: \(\operatorname{trace}(H_\lambda) = \operatorname{trace}\big[(X^\top X + \lambda I)^{-1} X^\top X\big]\).

**Bayesian reading.** With \(y \mid b \sim N(Xb, \sigma^2 I)\) and prior \(b \sim N(0, \tau^2 I)\), the posterior
mean (and mode) is the ridge estimate with \(\lambda = \sigma^2 / \tau^2\).

### Sanity checks
- Orthonormal columns: \(\hat b = X^\top y / (1 + \lambda)\) and \(\mathrm{df} = p / (1 + \lambda)\).
- \(\lambda \to 0\): OLS, \(\mathrm{df} = \operatorname{rank}(X)\). \(\lambda \to \infty\): \(\hat b \approx X^\top y / \lambda \to 0\), \(\mathrm{df} \to 0\).
- Duplicated column \(x\): each copy gets \(x^\top y / (2 x^\top x + \lambda)\). OLS cannot choose; ridge splits evenly.
- One row, \(p > n\): \(\hat b = x\, y / (x^\top x + \lambda)\), the dual form \(X^\top (X X^\top + \lambda I)^{-1} y\).

### Usual mistakes
- Using \(p/(1+\lambda)\) for the degrees of freedom of a general design. It only holds for orthonormal columns.
- Forgetting that ridge is not scale-invariant. Rescale a column and the answer changes, which is why in practice
  columns are standardised and the intercept is left unpenalised.
- Comparing \(\lambda\) across conventions (sum vs mean loss, a factor of \(1/2\)).
- Saying ridge selects variables. Coefficients shrink but never hit exactly zero.

### Follow-ups an interviewer asks next
- Why does ridge help with collinearity? (The variance of \(\hat b\) along \(v_j\) is \(\sigma^2 d_j^2/(d_j^2+\lambda)^2\)
  instead of \(\sigma^2/d_j^2\), which no longer explodes as \(d_j \to 0\).)
- How does it differ from principal components regression? (PCR keeps the top directions at weight 1 and drops
  the rest; ridge down-weights every direction smoothly.)
- How do you choose \(\lambda\)? (Cross-validation; leave-one-out is free because the held-out residual is
  \(e_i / (1 - H_{ii})\).)
- What if \(p \gg n\)? (Solve the \(n \times n\) dual system instead; this is kernel ridge with a linear kernel.)
