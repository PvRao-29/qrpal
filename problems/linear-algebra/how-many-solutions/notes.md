### The idea
\(Ax\) is a combination of the columns of \(A\), with the entries of \(x\) as weights. So "is there a solution?"
asks whether \(b\) lies in the column space, and "how many?" asks how many different weight vectors give the
same combination, which is a question about the null space.

### Derivation
Let \(r = \operatorname{rank}(A)\) and let \([A \mid b]\) be the augmented matrix.

- **Existence.** \(b\) is in the column space iff appending it adds no new direction:
  \(\operatorname{rank}([A \mid b]) = r\). In elimination terms, no row reduces to \(0 = c\) with \(c \ne 0\).
- **Uniqueness.** If \(x_0\) is one solution, every solution is \(x_0 + z\) with \(Az = 0\). The null space has
  dimension \(n - r\) (rank-nullity: each pivot column pins down one unknown, the other \(n - r\) are free).

$$\text{none if } \operatorname{rank}([A \mid b]) > r, \qquad \text{one if it equals } r = n, \qquad
\text{infinite if it equals } r < n.$$

Elimination finds \(r\) as the number of pivots. Row operations preserve the row space, and row rank equals
column rank, so counting pivots answers a question about columns.

### Sanity checks
- Square and invertible: \(r = n\), always "one". In the worked example \(x = (3, 5)\).
- Wide (\(m < n\)): \(r \le m < n\), so never "one". "None" is still possible: \(x_1 + 2x_2 + 3x_3 = 1\)
  and \(2x_1 + 4x_2 + 6x_3 = 3\).
- Tall (\(m > n\)): a generic \(b\) gives "none", because the column space is at most an \(n\)-dimensional
  slice of \(\mathbb{R}^m\). That is the least-squares setting.
- Zero matrix: \(r = 0\); "infinite" if \(b = 0\), otherwise "none".

### Usual mistakes
- Testing \(\det A = 0\). It needs a square matrix and cannot separate "none" from "infinite".
- "More unknowns than equations, so infinitely many solutions": forgets inconsistency.
- Taking nullity to be \(m - r\). The null space lives in \(\mathbb{R}^n\); \(m - r\) is the dimension of the
  left null space.
- Comparing floats with exactly zero after elimination.

### Follow-ups an interviewer asks next
- Why does row rank equal column rank? (Write \(A = CR\) with \(C\) holding \(r\) independent columns. Every
  row of \(A\) is a combination of the \(r\) rows of \(R\), so row rank \(\le\) column rank; apply the same to
  \(A^\top\).)
- What does \(\operatorname{rank}(X) < p\) mean for a regression with \(p\) regressors? (Collinear columns:
  \(X^\top X\) is singular and the coefficients are not identified, although the fitted values still are.)
- Rank of \(A^\top A\)? (The same as \(A\): \(A^\top A x = 0\) implies \(\lVert Ax \rVert^2 = 0\), so the null
  spaces coincide.)
- Rank of a sample covariance matrix from \(T\) observations of \(n\) assets? (At most \(\min(n, T - 1)\).)
