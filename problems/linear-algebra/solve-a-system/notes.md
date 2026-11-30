### The idea
Adding a multiple of one equation to another, or swapping two equations, does not change the solutions. Use
those moves to make the system triangular, and a triangular system solves itself from the last equation up.

### Derivation
**Forward elimination.** For each column \(c\): choose the pivot row (largest \(|A_{ic}|\) with \(i \ge c\)), swap
it into row \(c\), then for every row \(i\) below subtract \(f_i = A_{ic}/A_{cc}\) times the pivot row, applying
the same operation to \(b\). After \(n\) columns the system reads \(Ux = c\) with \(U\) upper triangular.

**Back substitution.**

$$x_i = \frac{1}{U_{ii}}\Big(c_i - \sum_{j > i} U_{ij}\,x_j\Big), \qquad i = n, n-1, \dots, 1 .$$

**Singular.** If a column has no usable pivot, that column is a combination of the earlier ones. Then \(A\) has
rank below \(n\) and \(Ax = b\) has either no solution or infinitely many, never exactly one.

**Many right-hand sides.** The multipliers \(f_i\) depend on \(A\) only. Carry every right-hand side along as an
extra column (or store the multipliers: that is the factorisation \(PA = LU\)). The elimination costs about
\(n^3/3\) multiplications once; each right-hand side then costs \(n^2\). The inverse is the special case
\(B = I\), since column \(j\) of \(A^{-1}\) solves \(Ax = e_j\).

### Sanity checks
- \(\begin{pmatrix} 4 & -5 \\ -2 & 3 \end{pmatrix}x = \begin{pmatrix} -13 \\ 9 \end{pmatrix}\): add half the
  first row to the second to get \(0.5\,x_2 = 2.5\), so \(x_2 = 5\) and \(x_1 = 3\).
- \(2 \times 2\) inverse: \(\frac{1}{ad - bc}\begin{pmatrix} d & -b \\ -c & a \end{pmatrix}\).
- Check any answer by multiplying back: \(Ax\) must reproduce \(b\).

### Usual mistakes
- No pivoting. \(\begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}\) is perfectly invertible, and dividing by its
  first entry is a division by zero. A pivot of \(10^{-12}\) is as bad: the multipliers are huge and rounding
  error swamps the answer.
- Testing a float pivot with `== 0`. The matrix with rows \((0.1, 0.2, 0.3)\), \((0.4, 0.5, 0.6)\),
  \((0.7, 0.8, 0.9)\) is singular, but its last pivot comes out as \(1.1 \times 10^{-16}\).
- Returning a solution when there are infinitely many. "Consistent" is not "unique".
- Computing \(A^{-1}\) and then \(A^{-1}b\). It takes about three times the work of one solve
  (\(n^3\) against \(n^3/3\)), and loses accuracy when \(A\) is badly conditioned.

### Follow-ups an interviewer asks next
- Why never invert to solve? (Cost and accuracy as above; and the inverse of a sparse or banded matrix is
  dense. Factor once, then solve.)
- What is the determinant in terms of this elimination? (\(\pm\) the product of the pivots, with a sign flip
  per row swap.)
- What if \(A\) is symmetric positive definite? (Cholesky, \(A = LL^\top\): half the work, and no pivoting
  needed.)
- How do you measure how much the answer can be trusted? (The condition number \(\kappa(A)\): a relative
  error \(\varepsilon\) in \(b\) can become \(\kappa\,\varepsilon\) in \(x\).)
