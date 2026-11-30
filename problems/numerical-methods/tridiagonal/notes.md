### The idea
Elimination on a tridiagonal matrix touches only one row below each pivot, and that row has only two entries in
play, so the whole factorisation is a pair of \(O(n)\) recurrences. Whether pivots can shrink (and multipliers
blow up) is decided by diagonal dominance. A wrap-around coupling is a rank-one change of a tridiagonal matrix,
which Sherman–Morrison handles with two extra \(O(n)\) solves.

### Derivation
**Thomas.** Eliminate \(\text{sub}[i-1]\) with the multiplier \(w_i = \text{sub}[i-1]/d'_{i-1}\):

$$d'_i = \text{diag}[i] - w_i\,\text{sup}[i-1], \qquad r'_i = \text{rhs}[i] - w_i\,r'_{i-1},$$

then \(x_{n-1} = r'_{n-1}/d'_{n-1}\) and \(x_i = (r'_i - \text{sup}[i]\,x_{i+1})/d'_i\). About \(8n\) flops.

**Why dominance suffices.** Suppose \(|\text{diag}[i]| \ge |\text{sub}[i-1]| + |\text{sup}[i]|\). By induction
\(|d'_{i-1}| \ge |\text{sup}[i-1]|\), so \(|w_i\,\text{sup}[i-1]| \le |\text{sub}[i-1]|\) and
\(|d'_i| \ge |\text{diag}[i]| - |\text{sub}[i-1]| \ge |\text{sup}[i]|\). The pivots never get small compared with
the row, nothing grows, and the algorithm is backward stable. The same holds for symmetric positive definite
matrices (the pivots are ratios of leading principal minors, all positive).

**Pivoting.** In column \(i\) only rows \(i\) and \(i + 1\) are nonzero, so partial pivoting compares two numbers.
After a swap, the old row \(i + 1\)'s super-diagonal sits two places right of the diagonal: \(U\) gets one extra
band (LAPACK's `gttrf` stores it as `du2`). Still \(O(n)\).

**Cyclic.** Let \(\alpha = \text{sup}[n-1]\) (bottom-left) and \(\beta = \text{sub}[0]\) (top-right). With
\(\gamma = -\text{diag}[0]\),

$$A = T + u v^\top, \quad u = (\gamma, 0, \dots, 0, \alpha)^\top, \quad v = (1, 0, \dots, 0, \beta/\gamma)^\top,$$

where \(T\) is tridiagonal with \(T_{00} = \text{diag}[0] - \gamma\) and \(T_{n-1,n-1} = \text{diag}[n-1] -
\alpha\beta/\gamma\). Solve \(Ty = \text{rhs}\) and \(Tz = u\); then

$$x = y - \frac{v^\top y}{1 + v^\top z}\,z.$$

### Sanity checks
- The matrix \((-1, 2, -1)\) with right-hand side \((1, 0, \dots, 0, 1)\): \(x = (1, \dots, 1)\).
- The \(1 \times 1\) case and \(n = 2\) must work; so must an exact zero leading entry with pivoting.
- With \(10^{-20}\) as the first pivot, Thomas computes \(d'_1 = 1 - 10^{20}\), rounding away the 1; the
  answer's first component is then pure rounding error.

### Usual mistakes
- Off-by-one between `sub[i-1]` and `sub[i]`, especially when converting between conventions (LAPACK's `dl`,
  Numerical Recipes' `a` of length \(n\) with \(a_0\) unused).
- Pivoting by rows of the full matrix (\(O(n^2)\) memory) instead of keeping three bands.
- Thomas on a non-dominant matrix because "it is tridiagonal". It is fine for Crank–Nicolson pricing grids (they
  are dominant); it is not fine in general.
- In the cyclic case, choosing \(\gamma\) so that \(T_{00}\) or \(T_{n-1,n-1}\) is near zero.

### Follow-ups an interviewer asks next
- Many right-hand sides with the same matrix? (Factorise once, store \(d'\) and the multipliers, then each solve
  is two \(O(n)\) sweeps.)
- Block tridiagonal (a 2-D PDE, a multi-asset spline)? (Block Thomas with small dense blocks; or ADI splitting
  into tridiagonal solves along each axis.)
- Parallel? (Cyclic reduction: eliminate every other unknown, recurse; \(O(\log n)\) depth.)
