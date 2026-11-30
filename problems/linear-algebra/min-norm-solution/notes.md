### The idea
All least-squares solutions produce the same fitted values. They differ from one another by vectors \(z\) with
\(Xz = 0\), which change nothing in \(Xb\) and only add length. Every \(b\) splits into a part in the row space of
\(X\) and a part in its null space, and the two are perpendicular. So the shortest solution is the one with no
null-space part at all, and there is exactly one.

### Derivation
**The family.** \(b\) minimises \(\lVert y - Xb \rVert\) iff \(X^\top X b = X^\top y\). If \(b_0\) is one solution,
the others are \(b_0 + z\) with \(Xz = 0\).

**The shortest member.** The row space \(R(X^\top)\) is the orthogonal complement of the null space \(N(X)\).
Write \(b_0 = p + z\) with \(p \in R(X^\top)\), \(z \in N(X)\). Then \(p\) is also a solution, and
\(\lVert b_0 \rVert^2 = \lVert p \rVert^2 + \lVert z \rVert^2 \ge \lVert p \rVert^2\). The answer is the solution of
the form \(b = X^\top a\).

**Three ways to compute it.**

1. *Eigenvectors.* With \(X^\top X = \sum_k \lambda_k v_k v_k^\top\), the normal equations decouple into
   \(\lambda_k c_k = v_k^\top X^\top y\). Where \(\lambda_k > 0\), divide. Where \(\lambda_k = 0\), \(v_k\) is a null
   direction, both sides are zero, and the shortest choice is \(c_k = 0\):
   $$b^+ = \sum_{\lambda_k > 0} \frac{v_k^\top X^\top y}{\lambda_k}\,v_k .$$
   That is the pseudo-inverse in plain words: invert what can be inverted and send the rest to zero.
2. *Row space.* Put \(b = X^\top a\). If the rows are independent (typically more features than observations)
   the fit is exact and \(XX^\top a = y\), so \(b^+ = X^\top (XX^\top)^{-1} y\).
3. *Rank factorisation.* Row-reduce to find \(X = CF\), with \(C\) the pivot columns and \(F\) the non-zero
   rows of the reduced form. Then \(b^+ = F^\top (FF^\top)^{-1} (C^\top C)^{-1} C^\top y\).

**Ridge.** \(b_\lambda = \sum_k \frac{v_k^\top X^\top y}{\lambda_k + \lambda}\,v_k\). In a null direction the
numerator is zero (\(X^\top y\) lies in the row space), so ridge never puts anything there either, and

$$b_\lambda - b^+ = -\sum_{\lambda_k > 0} \frac{\lambda}{\lambda_k(\lambda_k + \lambda)}\,(v_k^\top X^\top y)\,v_k
\ \longrightarrow\ 0 \quad \text{linearly in } \lambda .$$

**Gradient descent.** Starting from \(b = 0\), each step adds \(\eta X^\top(y - Xb)\), a vector in the row space.
The iterates never leave it, so when they converge they converge to \(b^+\). Start anywhere else and the
null-space part of the starting point stays for ever.

### Sanity checks
- A feature copied \(d\) times: \(e_j - e_k\) is a null vector for any two copies, and \(b^+\) is perpendicular
  to it, so the copies get equal coefficients, \(\beta/d\) each. For two copies and \(\beta = 2\): \((2, 0)\),
  \((5, -3)\) and \((1, 1)\) all fit, with lengths 2, 5.83 and 1.41.
- One equation \(a \cdot b = c\): the shortest solution is \(c\,a/\lVert a \rVert^2\), the projection formula.
- Independent columns: the null space is \(\{0\}\) and this is ordinary least squares.
- Dummy-variable trap: the null vector is \((1, 1, -1)\), and \((0, 2, 2)\) is perpendicular to it.

### Usual mistakes
- Solving the normal equations anyway. A pivot of \(10^{-16}\) gives coefficients of size \(10^{15}\) that still
  "fit".
- Dropping the redundant columns and regressing on the rest. That is a least-squares solution, but which one
  depends on the column you dropped, and it is not the shortest.
- Using ridge with a tiny penalty as a stand-in. The bias shrinks like \(\lambda\) while the rounding error
  grows like \(1/\lambda\) (the condition number is \(\lambda_{\max}/\lambda\)); you cannot have both.
- Reading meaning into the individual coefficients. Only combinations in the row space are identified by the
  data; the split between collinear features is a convention.

### Follow-ups an interviewer asks next
- The pseudo-inverse from the SVD \(X = U S V^\top\)? (\(X^+ = V S^+ U^\top\): invert the non-zero singular
  values, leave the zeros.)
- Are the fitted values unique when \(b\) is not? (Yes: they are the projection of \(y\) onto the column
  space.)
- More features than observations and a perfect fit: is that useless? (In-sample error says nothing, but the
  minimum-norm interpolator is what gradient descent finds, and it can still predict; judge it out of sample.)
- Ridge coefficients of two identical features? (Equal for every \(\lambda > 0\), by symmetry and uniqueness.
  The lasso, by contrast, does not care how the total is split.)
