### The idea
The determinant is the signed volume of the box spanned by the rows. Shearing the box (adding a multiple of one
row to another) keeps its volume, swapping two rows flips its orientation, and for a triangular matrix the
volume is the product of the diagonal. Gaussian elimination uses exactly those moves.

### Derivation
Reduce \(A\) to an upper-triangular \(U\):

- row \(i\) minus \(f\) times row \(c\): determinant unchanged;
- swap two rows: determinant multiplied by \(-1\).

$$\det A = (-1)^{\#\text{swaps}} \prod_{c=1}^{n} U_{cc} .$$

Partial pivoting (take the entry of largest absolute value in the column) keeps every multiplier
\(|f| \le 1\). If a column offers no pivot, the columns are dependent and \(\det A = 0\). The work is
\(\sum_c (n - c)^2 \approx n^3/3\) multiplications.

**Follow-up.** \(J = \mathbf{1}\mathbf{1}^\top\) satisfies \(J\mathbf{1} = n\mathbf{1}\), and \(Jx = 0\) whenever
the entries of \(x\) sum to zero, so its eigenvalues are \(n, 0, \dots, 0\). Then \(aI + bJ\) has eigenvalues
\(a + nb\) once and \(a\) with multiplicity \(n - 1\), and the determinant is their product:

$$\det(aI + bJ) = a^{\,n-1}(a + nb) .$$

For the equicorrelation matrix this reads \((1 - \rho)^{n-1}\big(1 + (n - 1)\rho\big)\).

### Sanity checks
- \(\det\begin{pmatrix} 1 & 3 \\ 3 & 2 \end{pmatrix} = 2 - 9 = -7\): area 7, orientation reversed.
- \(\det(tA) = t^n \det A\), not \(t \det A\).
- Two-asset equicorrelation: \(1 - \rho^2\). In general the determinant vanishes at \(\rho = 1\) and at
  \(\rho = -1/(n-1)\), the two ends of the range of valid correlations.
- Cofactor expansion has \(n!\) terms: \(20! \approx 2.4 \times 10^{18}\), against about 2,700 multiplications
  for elimination.

### Usual mistakes
- Forgetting the sign change on a row swap, or scaling a row to make the pivot 1 without multiplying the
  determinant back.
- Dividing by a zero pivot when a swap would have fixed it.
- Reading a small determinant as "nearly singular": \(0.1\,I_{50}\) has determinant \(10^{-50}\) and is
  perfectly conditioned. Use the condition number.
- Multiplying pivots for large \(n\) and overflowing; sum their logarithms instead.

### Follow-ups an interviewer asks next
- \(\det(AB)\), \(\det(A^{-1})\), \(\det(A^\top)\)? (\(\det A \det B\), \(1/\det A\), \(\det A\).)
- How do you get \(\log\det\Sigma\) for a Gaussian log-likelihood? (Cholesky: \(2\sum_i \log L_{ii}\).)
- Determinant of \(I + uv^\top\)? (\(1 + v^\top u\), the matrix determinant lemma. The follow-up is the case
  where \(u\) and \(v\) are multiples of \(\mathbf{1}\).)
- What does \(\det A < 0\) mean geometrically? (The map \(x \mapsto Ax\) reverses orientation.)
